import pandas as pd

from app.file_reader import read_sales_files
import pytest


def test_read_sales_files(tmp_path):
    df1 = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Quantity": [2],
    })

    df2 = pd.DataFrame({
        "Customer": ["Jane"],
        "Product": ["Mouse"],
        "Quantity": [3],
    })

    df1.to_csv(tmp_path / "sales1.csv", index=False)
    df2.to_csv(tmp_path / "sales2.csv", index=False)

    result = read_sales_files(tmp_path)

    assert len(result) == 2
    assert result["Customer"].tolist() == ["John", "Jane"]
    assert result["Product"].tolist() == ["Laptop", "Mouse"]


def test_read_sales_files_with_excel(tmp_path):
    df = pd.DataFrame({
        "Customer": ["Peter", "Mary"],
        "Product": ["Monitor", "Keyboard"],
        "Quantity": [2, 1],
    })

    df.to_excel(tmp_path / "sales.xlsx", index=False)

    result = read_sales_files(tmp_path)

    assert len(result) == 2
    assert result["Customer"].tolist() == ["Peter", "Mary"]
    assert result["Product"].tolist() == ["Monitor", "Keyboard"]


def test_read_sales_files_when_no_files_exist(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_sales_files(tmp_path)


def test_read_sales_files_with_uppercase_csv(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Quantity": [2],
    })

    df.to_csv(tmp_path / "sales.CSV", index=False)

    result = read_sales_files(tmp_path)

    assert len(result) == 1
    assert result["Customer"].iloc[0] == "John"


def test_read_sales_files_with_uppercase_xlsx(tmp_path):
    df = pd.DataFrame({
        "Customer": ["Mary"],
        "Product": ["Monitor"],
        "Quantity": [3],
    })

    df.to_excel(tmp_path / "sales.XLSX", index=False)

    result = read_sales_files(tmp_path)

    assert len(result) == 1
    assert result["Customer"].iloc[0] == "Mary"
