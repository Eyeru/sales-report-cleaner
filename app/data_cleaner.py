import pandas as pd


def validate_required_columns(df):
    required_columns = [
        "Date",
        "Customer",
        "Product",
        "Quantity",
        "Unit Price",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )

    return df


def clean_text_fields(df):
    """
    Cleans text fields in the DataFrame:
        1. Remove leading and trailing spaces from Customer.
        2. Standardize customer names using title case.
        3. Remove leading and trailing spaces from Product.
        4. Standardize product names using title case.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.

    Returns:
        pd.DataFrame: The cleaned DataFrame.
    """
    for column in ['Customer', 'Product']:
        if column in df.columns:
            df[column] = df[column].str.strip().str.title()
    return df


def standardize_dates(df):
    """
    Standardizes date fields in the DataFrame by converting them to
      datetime format.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.
    Returns:
        pd.DataFrame: The DataFrame with standardized date fields.
    """
    original_dates = df["Date"].copy()
    dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%B %d %Y",
        "%Y/%m/%d",
              ]
    for fmt in formats:
        parsed = pd.to_datetime(
            df["Date"],
            format=fmt,
            errors="coerce"
        )
        dates = dates.fillna(parsed)

    df["Date"] = dates
    invalid_count = (original_dates.notna() & df["Date"].isna()).sum()
    df.attrs["invalid_date_count"] = int(invalid_count)

    return df


def clean_numbers(df):
    """
    Cleans numeric fields in the DataFrame:
        1. Remove currency symbols and commas.
        2. Convert to numeric type.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.

    Returns:
        pd.DataFrame: The cleaned DataFrame.
    """
    for col in ["Quantity", "Unit Price"]:
        text = df[col].astype("string").str.replace(r"[,$\s]", "", regex=True)
        df[col] = pd.to_numeric(text, errors="coerce")
    return df


def remove_duplicates(df):
    """
    Removes duplicate rows from the DataFrame based on all columns
    while keeping the first occurrence.
    Count how many records were removed.

    Args:
        df (pd.DataFrame): The DataFrame containing the data.
    Returns:
        pd.DataFrame: The DataFrame with duplicate rows removed
        and the number of removed rows.
    """
    initial_count = len(df)
    df = df.drop_duplicates()
    removed_count = initial_count - len(df)
    return df, removed_count


def flag_missing_values(df):
    """
    1. Identify rows containing at least one missing value.
    2. Create a Boolean column called Has Missing Values.
    3. Count the number of affected rows.
    4. Return the updated DataFrame and the count.
    """
    df["Has Missing Values"] = df.isna().any(axis=1)
    missing_count = df["Has Missing Values"].sum()
    return df, missing_count


def calculate_total_sales(df):
    """
    1. Multiply Quantity by Unit Price.
    2. Store the result in a new column called Total Sales.
    3. Preserve missing values.
    4. Return the updated DataFrame
"""
    df["Total Sales"] = df["Quantity"] * df["Unit Price"]
    return df
