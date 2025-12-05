import pandas as pd
from pathlib import Path

def extract_bronze(directory):
    base_path = Path(directory)

    rows = []

    for path in base_path.rglob("*"):
        is_dir = path.is_dir()
        is_file = path.is_file()
        path_name = path.name
        path_type = "folder" if is_dir else "file"
        parent_name = path.parent.name
        extension = path.suffix.lower()
        full_path = path.resolve()
        # Nome sem extensão
        name_stem = path.stem
        df_row = [path_type, parent_name, path_name, name_stem, extension, full_path]
        rows.append(df_row)

    header = ["path_type", "parent_name", "path_name", "name_stem", "extension", "full_path"] 
    df = pd.DataFrame(rows, columns=header)
    if not df.empty:
        return df
    else:
        return pd.DataFrame()

