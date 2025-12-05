# -*- coding: utf-8 -*-
from datetime import datetime
from pathlib import Path

import pandas as pd
import typer
from rich.console import Console
from rich.table import Table

from src.extract import extract_bronze
from src.transform import bronze_to_silver
from src.matcher import match_jsons_to_media
from src.renamer import rename_all_media
from src.exif_writer import write_exif_from_csv

app = typer.Typer(help="Google Photos EXIF Organizer")
console = Console()


@app.command()
def scan(directory: Path = typer.Argument(..., help="Diretorio com fotos do Takeout")):
    """Escaneia diretorio e exibe resumo dos arquivos encontrados."""

    if not directory.exists():
        console.print(f"[red]Erro: Diretorio nao encontrado: {directory}[/red]")
        raise typer.Exit(1)

    if not directory.is_dir():
        console.print(f"[red]Erro: Caminho nao e um diretorio: {directory}[/red]")
        raise typer.Exit(1)

    console.print(f"Escaneando: [cyan]{directory}[/cyan]\n")

    # Pipeline
    df_bronze = extract_bronze(str(directory))
    df_silver = bronze_to_silver(df_bronze)
    df_jsons = match_jsons_to_media(df_silver)

    # Contadores
    df_media = df_silver[df_silver['file_type'].isin(['image', 'video'])]
    total_json = len(df_jsons)
    total_media = len(df_media)
    com_match = df_jsons['matched_media'].notna().sum()
    sem_match = df_jsons['matched_media'].isna().sum()

    # Tabela resumo
    table = Table(title="Resumo do Scan")
    table.add_column("Tipo", style="cyan")
    table.add_column("Quantidade", style="green", justify="right")

    table.add_row("Arquivos JSON", str(total_json))
    table.add_row("Arquivos de midia", str(total_media))
    table.add_row("JSONs com match", str(com_match))
    table.add_row("JSONs sem match", str(sem_match))

    console.print(table)


@app.command()
def rename(
    directory: Path = typer.Argument(..., help="Diretorio com fotos do Takeout"),
    dry_run: bool = typer.Option(True, "--dry-run/--execute", help="Simular sem renomear")
):
    """Renomeia arquivos baseado na data do JSON."""

    if not directory.exists():
        console.print(f"[red]Erro: Diretorio nao encontrado: {directory}[/red]")
        raise typer.Exit(1)

    if dry_run:
        console.print("[yellow]Modo DRY RUN - nenhum arquivo sera renomeado[/yellow]\n")
    else:
        console.print("[red]Modo EXECUTE - arquivos serao renomeados![/red]\n")

    # Pipeline
    df_bronze = extract_bronze(str(directory))
    df_silver = bronze_to_silver(df_bronze)
    df_jsons = match_jsons_to_media(df_silver)
    df_result = rename_all_media(df_jsons, dry_run=dry_run)

    # Filtra quem tem rename
    df_renamed = df_result[df_result['renamed_to'].notna()]

    if df_renamed.empty:
        console.print("[yellow]Nenhum arquivo para renomear.[/yellow]")
        return

    # Salva CSV somente quando executa (nao dry-run)
    if not dry_run:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        csv_path = Path(f"output/rename_{timestamp}.csv")
        csv_path.parent.mkdir(exist_ok=True)

        df_export = df_renamed[['full_path', 'path_name', 'matched_media', 'expected_media_new_name', 'renamed_to']].copy()
        df_export.to_csv(csv_path, index=False)
        console.print(f"[green]CSV salvo em: {csv_path}[/green]\n")

    # Tabela de resultados
    table = Table(title="Arquivos Renomeados" if not dry_run else "Arquivos a Renomear (dry-run)")
    table.add_column("Original", style="cyan")
    table.add_column("Novo nome", style="green")

    for _, row in df_renamed.iterrows():
        original = ", ".join(row['matched_media']) if row['matched_media'] else "-"
        novo = ", ".join(row['renamed_to']) if row['renamed_to'] else "-"
        table.add_row(original, novo)

    console.print(table)
    console.print(f"\nTotal: [green]{len(df_renamed)}[/green] arquivos")


@app.command()
def exif(
    csv_file: Path = typer.Argument(..., help="CSV gerado pelo comando rename"),
    dry_run: bool = typer.Option(True, "--dry-run/--execute", help="Simular sem escrever EXIF")
):
    """Escreve data de criacao no EXIF das midias usando exiftool."""

    if not csv_file.exists():
        console.print(f"[red]Erro: CSV nao encontrado: {csv_file}[/red]")
        raise typer.Exit(1)

    if dry_run:
        console.print("[yellow]Modo DRY RUN - nenhum EXIF sera alterado[/yellow]\n")
    else:
        console.print("[red]Modo EXECUTE - EXIF sera alterado![/red]\n")

    # Le CSV e processa
    df_renamed = pd.read_csv(csv_file)
    df_result = write_exif_from_csv(df_renamed, dry_run=dry_run)

    # Filtra quem teve EXIF escrito
    df_written = df_result[df_result['exif_written'].notna()]

    if df_written.empty:
        console.print("[yellow]Nenhum arquivo para processar.[/yellow]")
        return

    # Tabela de resultados
    table = Table(title="EXIF Atualizado" if not dry_run else "EXIF a Atualizar (dry-run)")
    table.add_column("Arquivo", style="cyan")
    table.add_column("Data", style="green")

    for _, row in df_written.iterrows():
        for item in row['exif_written']:
            if dry_run:
                table.add_row(item.split(" -> ")[0], item.split(" -> ")[1])
            else:
                table.add_row(item, "OK")

    console.print(table)
    console.print(f"\nTotal: [green]{len(df_written)}[/green] arquivos processados")


if __name__ == "__main__":
    app()
