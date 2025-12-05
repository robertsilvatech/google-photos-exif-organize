import json
from datetime import datetime
from pathlib import Path

import pandas as pd


def find_media_match(row, df_media: pd.DataFrame) -> list | None:
    """Busca midia onde name_stem comeca com expected_media_name"""
    expected = row['expected_media_name']
    if expected is None:
        return None

    matches = df_media[df_media['name_stem'].str.startswith(expected)]

    if len(matches) > 0:
        return matches['path_name'].tolist()
    return None


def get_expected_new_name(full_path: str) -> str | None:
    """Le JSON e retorna novo nome: YYYY-MM-DD_HH-MM-SS"""
    try:
        with open(full_path, 'r') as f:
            data = json.load(f)
        ts = data.get('photoTakenTime', {}).get('timestamp')
        if ts:
            dt = datetime.fromtimestamp(int(ts))
            return dt.strftime("%Y-%m-%d_%H-%M-%S")
    except:
        pass
    return None


def match_jsons_to_media(df_silver: pd.DataFrame) -> pd.DataFrame:
    """Cruza JSONs com midias e adiciona expected_media_new_name"""
    df_jsons = df_silver[df_silver['file_type'] == 'json'].copy()
    df_media = df_silver[df_silver['file_type'].isin(['image', 'video'])]

    df_jsons['matched_media'] = df_jsons.apply(
        lambda row: find_media_match(row, df_media), axis=1
    )
    df_jsons['expected_media_new_name'] = df_jsons['full_path'].apply(get_expected_new_name)

    return df_jsons
