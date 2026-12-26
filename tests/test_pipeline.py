import pandas as pd
from app.main import run_pipeline
import pytest


def test_run_pipeline_raises_error_for_empty_input(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    output_path = output_folder / "report.xlsx"

    with pytest.raises(FileNotFoundError):
        run_pipeline(input_folder, output_path)

    assert not output_path.exists()


def test_run_pipeline_creates_report(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": ["2026-01-10", "2026-01-15"],
        "Customer": [" John Smith ", "Jane Doe"],
        "Product": [" Laptop ", "Mouse"],
        "Quantity": [2, 3],
        "Unit Price": [1000, 100],
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    run_pipeline(input_folder, output_path)

    assert output_path.exists()


def test_run_pipeline_processes_data_correctly(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": ["2026-01-10", "2026-01-15"],
        "Customer": [" John Smith ", "Jane Doe"],
        "Product": [" Laptop ", "Mouse"],
        "Quantity": [2, 3],
        "Unit Price": [1000, 100],
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    run_pipeline(input_folder, output_path)

    result = pd.read_excel(output_path, sheet_name="Clean Data")

    assert result["Customer"].tolist() == [
        "John Smith",
        "Jane Doe",
    ]

    assert result["Product"].tolist() == [
        "Laptop",
        "Mouse",
    ]

    assert result["Total Sales"].tolist() == [
        2000,
        300,
    ]


def test_run_pipeline_removes_duplicates(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": ["2026-01-10", "2026-01-10", "2026-01-15"],
        "Customer": ["John", "John", "Jane"],
        "Product": ["Laptop", "Laptop", "Mouse"],
        "Quantity": [2, 2, 3],
        "Unit Price": [1000, 1000, 100],
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    run_pipeline(input_folder, output_path)

    result = pd.read_excel(output_path, sheet_name="Clean Data")

    assert len(result) == 2
    assert result["Customer"].tolist() == ["John", "Jane"]


def test_run_pipeline_flags_missing_values(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": ["2026-01-10", "2026-01-15"],
        "Customer": ["John", None],
        "Product": ["Laptop", "Mouse"],
        "Quantity": [2, 3],
        "Unit Price": [1000, 100],
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    run_pipeline(input_folder, output_path)

    result = pd.read_excel(output_path, sheet_name="Clean Data")

    assert len(result) == 2
    assert result["Has Missing Values"].tolist() == [False, True]
    assert pd.isna(result.loc[1, "Customer"])
    assert result["Total Sales"].tolist() == [2000, 300]


def test_run_pipeline_generates_correct_summaries(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": [
            "2026-01-10",
            "2026-01-15",
            "2026-02-10",
        ],
        "Customer": ["John", "Jane", "John"],
        "Product": ["Laptop", "Mouse", "Laptop"],
        "Quantity": [2, 3, 1],
        "Unit Price": [1000, 100, 1000],
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    run_pipeline(input_folder, output_path)

    product_summary = pd.read_excel(
        output_path,
        sheet_name="Summary",
        header=None,
    )

    assert "Laptop" in product_summary.values
    assert "Mouse" in product_summary.values
    assert 3000 in product_summary.values
    assert 300 in product_summary.values
    assert "John" in product_summary.values
    assert "Jane" in product_summary.values


def test_run_pipeline_raises_error_for_missing_columns(tmp_path):
    input_folder = tmp_path / "input"
    output_folder = tmp_path / "output"

    input_folder.mkdir()
    output_folder.mkdir()

    df = pd.DataFrame({
        "Date": ["2026-01-10"],
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Quantity": [2],
        "Price": [1000],  # Incorrect column name
    })

    df.to_csv(input_folder / "sales.csv", index=False)

    output_path = output_folder / "report.xlsx"

    with pytest.raises(ValueError, match="Unit Price"):
        run_pipeline(input_folder, output_path)

    assert not output_path.exists()
