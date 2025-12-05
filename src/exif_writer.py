import json
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd


def get_exif_datetime(full_path: str) -> str | None:
    """Le JSON e retorna data no formato EXIF: YYYY:MM:DD HH:MM:SS"""
    try:
        with open(full_path, 'r') as f:
            data = json.load(f)
        ts = data.get('photoTakenTime', {}).get('timestamp')
        if ts:
            dt = datetime.fromtimestamp(int(ts))
            return dt.strftime("%Y:%m:%d %H:%M:%S")
    except:
        pass
    return None


def write_exif_to_media(row, dry_run: bool = True) -> list | None:
    """Escreve EXIF na midia usando exiftool"""
    if row['matched_media'] is None:
        return None

    exif_date = get_exif_datetime(row['full_path'])
    if exif_date is None:
        return None

    parent = Path(row['full_path']).parent
    processed = []

    for media_name in row['matched_media']:
        media_path = parent / media_name
        if not media_path.exists():
            continue

        if dry_run:
            processed.append(f"{media_name} -> {exif_date}")
        else:
            # Executa exiftool
            cmd = [
                'exiftool',
                f'-DateTimeOriginal={exif_date}',
                f'-CreateDate={exif_date}',
                f'-ModifyDate={exif_date}',
                '-overwrite_original',
                str(media_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                processed.append(media_name)

    return processed if processed else None


def write_exif_all(df_jsons: pd.DataFrame, dry_run: bool = True) -> pd.DataFrame:
    """Escreve EXIF em todas as midias que tem match"""
    df = df_jsons.copy()

    df['exif_written'] = df.apply(
        lambda row: write_exif_to_media(row, dry_run=dry_run), axis=1
    )

    return df


def write_exif_from_csv(df_renamed: pd.DataFrame, dry_run: bool = True) -> pd.DataFrame:
    """Escreve EXIF baseado no CSV gerado pelo rename"""
    df = df_renamed.copy()

    def process_row(row):
        # Le data do JSON original
        exif_date = get_exif_datetime(row['full_path'])
        if exif_date is None:
            return None

        # Pega os arquivos renomeados
        renamed = row['renamed_to']
        if pd.isna(renamed):
            return None

        # Converte string do CSV pra lista
        if isinstance(renamed, str):
            renamed = eval(renamed)  # ['file1.jpg', 'file2.mp4']

        parent = Path(row['full_path']).parent
        processed = []

        for media_name in renamed:
            media_path = parent / media_name
            if not media_path.exists():
                continue

            if dry_run:
                processed.append(f"{media_name} -> {exif_date}")
            else:
                cmd = [
                    'exiftool',
                    f'-DateTimeOriginal={exif_date}',
                    f'-CreateDate={exif_date}',
                    f'-ModifyDate={exif_date}',
                    '-overwrite_original',
                    str(media_path)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    processed.append(media_name)

        return processed if processed else None

    df['exif_written'] = df.apply(process_row, axis=1)
    return df
