import pandas as pd
from app.data_cleaner import (
    calculate_total_sales,
    clean_text_fields,
    clean_numbers,
    flag_missing_values,
    remove_duplicates,
    standardize_dates,
)


def test_remove_duplicates():
    df = pd.DataFrame({
        "Product": ["Laptop", "Mouse", "Laptop"],
        "Quantity": [2, 5, 2],
    })

    cleaned_df, removed_count = remove_duplicates(df)

    assert len(cleaned_df) == 2
    assert removed_count == 1


def test_clean_text_fields():
    df = pd.DataFrame({
        "Customer": ["  JOHN SMITH ", "mary jones"],
        "Product": [" laptop ", "MOUSE"],
    })

    cleaned_df = clean_text_fields(df)

    assert cleaned_df["Customer"].tolist() == [
        "John Smith",
        "Mary Jones",
    ]

    assert cleaned_df["Product"].tolist() == [
        "Laptop",
        "Mouse",
    ]


def test_clean_text_fields_preserves_missing_values():
    df = pd.DataFrame({
        "Customer": [" JOHN SMITH ", None],
        "Product": [" laptop ", "mouse"],
    })

    cleaned_df = clean_text_fields(df)

    assert cleaned_df["Customer"].iloc[0] == "John Smith"
    assert pd.isna(cleaned_df["Customer"].iloc[1])


def test_standardize_dates():
    df = pd.DataFrame({
        "Date": [
            "2026-03-12",
            "13/03/2026",
            "March 14 2026",
        ]
    })

    cleaned_df = standardize_dates(df)

    expected_dates = pd.to_datetime([
        "2026-03-12",
        "2026-03-13",
        "2026-03-14",
    ])

    assert cleaned_df["Date"].tolist() == expected_dates.tolist()
    assert cleaned_df["Date"].isna().sum() == 0


def test_standardize_dates_handles_invalid_dates():
    df = pd.DataFrame({
        "Date": [
            "2026-03-12",
            "invalid-date",
        ]
    })

    cleaned_df = standardize_dates(df)

    assert pd.notna(cleaned_df["Date"].iloc[0])
    assert pd.isna(cleaned_df["Date"].iloc[1])


def test_flag_missing_values():
    df = pd.DataFrame({
        "Customer": ["John Smith", None, "Mary Jones"],
        "Quantity": [2, 5, None],
    })

    flagged_df, missing_count = flag_missing_values(df)

    assert flagged_df["Has Missing Values"].tolist() == [
        False,
        True,
        True,
    ]

    assert missing_count == 2


def test_calculate_total_sales():
    df = pd.DataFrame({
        "Quantity": [2, 5, None],
        "Unit Price": [1000, 30, 100],
    })

    result = calculate_total_sales(df)

    assert result["Total Sales"].iloc[0] == 2000
    assert result["Total Sales"].iloc[1] == 150
    assert pd.isna(result["Total Sales"].iloc[2])


def test_clean_numbers_handles_commas_in_unit_price():
    df = pd.DataFrame({
        "Quantity": [3],
        "Unit Price": ["2,500"],
    })

    cleaned_df = clean_numbers(df)
    result = calculate_total_sales(cleaned_df)

    assert result["Unit Price"].iloc[0] == 2500
    assert result["Total Sales"].iloc[0] == 7500


def test_clean_numbers_preserves_missing_values():
    df = pd.DataFrame({
        "Quantity": [None, 2],
        "Unit Price": ["2,500", None],
    })

    cleaned_df = clean_numbers(df)

    assert pd.isna(cleaned_df["Quantity"].iloc[0])
    assert cleaned_df["Quantity"].iloc[1] == 2
    assert cleaned_df["Unit Price"].iloc[0] == 2500
    assert pd.isna(cleaned_df["Unit Price"].iloc[1])


def test_standardize_dates_handles_slash_year_month_day():
    df = pd.DataFrame({
        "Date": ["2026/03/01"]
    })

    cleaned_df = standardize_dates(df)

    assert cleaned_df["Date"].iloc[0] == pd.Timestamp("2026-03-01")


def test_standardize_dates_counts_invalid_dates():
    df = pd.DataFrame({
        "Date": [
            "2026-03-01",
            "invalid-date",
            None,
            "2026/03/02",
        ]
    })

    cleaned_df = standardize_dates(df)

    assert cleaned_df.attrs["invalid_date_count"] == 1