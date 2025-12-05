from pathlib import Path

import pandas as pd


def rename_media(row) -> list | None:
    """Renomeia arquivos de midia baseado na data do JSON"""
    if row['matched_media'] is None or row['expected_media_new_name'] is None:
        return None

    parent = Path(row['full_path']).parent
    new_name = row['expected_media_new_name']

    renamed = []
    for media_name in row['matched_media']:
        old_path = parent / media_name
        if not old_path.exists():
            continue

        ext = Path(media_name).suffix.lower()
        new_path = parent / f"{new_name}{ext}"

        # Se ja existe, adiciona sufixo _002, _003...
        counter = 2
        while new_path.exists():
            new_path = parent / f"{new_name}_{counter:03d}{ext}"
            counter += 1

        old_path.rename(new_path)
        renamed.append(new_path.name)

    return renamed if renamed else None


def rename_all_media(df_jsons: pd.DataFrame, dry_run: bool = False) -> pd.DataFrame:
    """Renomeia todas as midias que tem match"""
    df = df_jsons.copy()

    if dry_run:
        # Simula sem renomear
        def simulate_rename(row):
            if row['matched_media'] is None or row['expected_media_new_name'] is None:
                return None
            new_name = row['expected_media_new_name']
            return [f"{new_name}{Path(m).suffix.lower()}" for m in row['matched_media']]

        df['renamed_to'] = df.apply(simulate_rename, axis=1)
    else:
        df['renamed_to'] = df.apply(rename_media, axis=1)

    return df