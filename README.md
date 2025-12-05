# Google Photos EXIF Organizer

Script Python para corrigir metadados EXIF de fotos exportadas do Google Takeout.

## Problema

O Google Takeout exporta fotos com:
- Metadados EXIF perdidos (datas originais ficam apenas no JSON)
- Arquivos JSON separados para cada mídia
- Nomes inconsistentes (Live Photos, duplicatas, etc.)

## Estrutura do Projeto

```
projeto/
├── main.py                  # CLI com typer (scan, rename, exif)
├── output/                  # CSVs gerados pelo rename
├── src/
│   ├── __init__.py
│   ├── extract.py           # df_bronze - lista arquivos do diretorio
│   ├── transform.py         # df_silver - adiciona file_type e expected_media_name
│   ├── matcher.py           # Associa JSON <-> midia + expected_media_new_name
│   ├── renamer.py           # Renomeia arquivos por data
│   └── exif_writer.py       # Escrita de EXIF via exiftool
```

## Fluxo

```
┌─────────────────────────────────────────────────────────────────┐
│                    PIPELINE DE DADOS                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Input Directory                                               │
│         │                                                       │
│         ▼                                                       │
│   ┌───────────┐                                                 │
│   │  Extract  │ ──► df_bronze (raw: path, name, ext)            │
│   └───────────┘                                                 │
│         │                                                       │
│         ▼                                                       │
│   ┌───────────┐                                                 │
│   │ Transform │ ──► df_silver (+ file_type, expected_media)     │
│   └───────────┘                                                 │
│         │                                                       │
│         ▼                                                       │
│   ┌───────────┐                                                 │
│   │  Matcher  │ ──► df_jsons (+ matched_media, new_name)        │
│   └───────────┘                                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    COMANDO: scan                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   python main.py scan /path/to/takeout                          │
│                                                                 │
│   - Executa pipeline ate matcher                                │
│   - Exibe resumo: JSONs, midias, matches                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   COMANDO: rename                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   python main.py rename /path/to/takeout --dry-run              │
│   python main.py rename /path/to/takeout --execute              │
│                                                                 │
│   - Renomeia midias: YYYY-MM-DD_HH-MM-SS.ext                    │
│   - Duplicatas: _002, _003...                                   │
│   - --execute: salva CSV em output/rename_TIMESTAMP.csv         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    COMANDO: exif                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   python main.py exif output/rename_TIMESTAMP.csv --dry-run     │
│   python main.py exif output/rename_TIMESTAMP.csv --execute     │
│                                                                 │
│   - Le CSV gerado pelo rename                                   │
│   - Escreve EXIF via exiftool:                                  │
│     DateTimeOriginal, CreateDate, ModifyDate                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Uso

```bash
# Escanear diretório e mostrar resumo
python main.py scan /path/to/album

# Processar e corrigir EXIF (futuro)
python main.py process /path/to/album --output /path/to/output
```

## Extensões Suportadas

**Imagens:** `.jpg`, `.jpeg`, `.heic`, `.png`, `.webp`, `.gif`, `.bmp`, `.tiff`

**Vídeos:** `.mp4`, `.mov`, `.mkv`, `.avi`, `.webm`, `.m4v`

## Input Esperado

Estrutura do Google Takeout:

```
Takeout/
└── Google Photos/
    ├── Album1/
    │   ├── IMG_1234.jpg
    │   ├── IMG_1234.jpg.json
    │   ├── IMG_1235.HEIC
    │   ├── IMG_1235.HEIC.json
    │   └── ...
    ├── Album2/
    │   └── ...
    └── ...
```

## Requisitos

- Python 3.10+
- typer
