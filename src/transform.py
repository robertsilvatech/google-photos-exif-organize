# transformer.py

import pandas as pd

def get_file_type(ext: str) -> str:
    if ext in IMAGE_EXTENSIONS:
        return 'image'
    elif ext in VIDEO_EXTENSIONS:
        return 'video'
    elif ext == '.json':
        return 'json'
    return 'other'

def get_expected_media_name(row) -> str | None:
    # Queremos classificar apenas quem não é json
    if row['file_type'] != 'json':
        return None
    
    # Pega só o primeiro segmento antes do primeiro ponto
    # IMG_7501.HEIC.supplemental-metadata.json → IMG_7501
    # IMG_7501.HEIC.json → IMG_7501
    # dji_mimo_20250302_165600.json → dji_mimo_20250302_165600
    return row['name_stem'].split('.')[0]

EXCLUDE_FILES = ['metadados.json']
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".heic", ".png", ".webp", ".gif", ".bmp", ".tiff"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
MEDIA_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
JSON_EXTENSION = ".json"

def bronze_to_silver(df_bronze: pd.DataFrame):
    df_silver = df_bronze.copy()
    df_silver = df_silver[~df_silver['path_name'].isin(EXCLUDE_FILES)]
    df_silver['file_type'] = df_silver['extension'].apply(get_file_type)
    df_silver['expected_media_name'] = df_silver.apply(get_expected_media_name, axis=1)
    if not df_silver.empty:
        return df_silver
    else:
        return pd.DataFrame()