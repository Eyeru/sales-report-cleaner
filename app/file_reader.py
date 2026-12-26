from pathlib import Path
import pandas as pd


def read_sales_files(folder_path):
    """
    Reads all CSV files and Excel files in the specified folder
    and concatenates them into a single DataFrame.

    Args:
        folder_path (str): The path to the folder containing
          the CSV and Excel files.

    Returns:
        pd.DataFrame: A DataFrame containing the concatenated data
        from all CSV and Excel files.
    """
    folder = Path(folder_path)
    dfs = []
    for file in folder.iterdir():
        if file.is_file():
            extension = file.suffix.lower()
            if extension == ".csv":
                df = pd.read_csv(file)
                dfs.append(df)
            elif extension == ".xlsx":
                df = pd.read_excel(file)
                dfs.append(df)
    if not dfs:
        raise FileNotFoundError(
            f"No CSV or Excel files found in folder: {folder}"
            )
    return pd.concat(dfs, ignore_index=True)
