import pandas as pd
from openpyxl import load_workbook
from app.report_exporter import export_report, sanitize_excel_text


def test_export_report_creates_excel_file(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John", "Jane"],
        "Product": ["Laptop", "Mouse"],
        "Total Sales": [2000, 300],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop", "Mouse"],
            "Total Sales": [2000, 300],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01", "2026-02"],
            "Total Sales": [2000, 300],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John", "Jane"],
            "Total Sales": [2000, 300],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    assert output_file.exists()

    excel_file = pd.ExcelFile(output_file)

    assert "Clean Data" in excel_file.sheet_names
    assert "Summary" in excel_file.sheet_names


def test_export_report_writes_clean_data_correctly(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John", "Jane"],
        "Product": ["Laptop", "Mouse"],
        "Total Sales": [2000, 300],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop", "Mouse"],
            "Total Sales": [2000, 300],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01", "2026-02"],
            "Total Sales": [2000, 300],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John", "Jane"],
            "Total Sales": [2000, 300],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    result = pd.read_excel(output_file, sheet_name="Clean Data")

    assert result["Customer"].tolist() == ["John", "Jane"]
    assert result["Product"].tolist() == ["Laptop", "Mouse"]
    assert result["Total Sales"].tolist() == [2000, 300]


def test_export_report_writes_summary_data_correctly(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Total Sales": [2000],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop"],
            "Total Sales": [2000],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01"],
            "Total Sales": [2000],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John"],
            "Total Sales": [2000],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    result = pd.read_excel(
        output_file,
        sheet_name="Summary",
        header=None,
    )

    assert "Sales By Product" in result.values
    assert "Sales By Month" in result.values
    assert "Top Customers" in result.values
    assert "Laptop" in result.values
    assert "John" in result.values


def test_export_report_formats_clean_data_header(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Total Sales": [2000],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop"],
            "Total Sales": [2000],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01"],
            "Total Sales": [2000],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John"],
            "Total Sales": [2000],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    workbook = load_workbook(output_file)
    worksheet = workbook["Clean Data"]

    header_cell = worksheet["A1"]

    assert header_cell.font.bold is True
    assert header_cell.font.color.rgb.endswith("FFFFFF")
    assert header_cell.fill.fgColor.rgb.endswith("174C35")


def test_export_report_freezes_header_row(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Total Sales": [2000],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop"],
            "Total Sales": [2000],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01"],
            "Total Sales": [2000],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John"],
            "Total Sales": [2000],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    workbook = load_workbook(output_file)
    worksheet = workbook["Clean Data"]

    assert worksheet.freeze_panes == "A2"


def test_export_report_enables_auto_filter(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John", "Jane"],
        "Product": ["Laptop", "Mouse"],
        "Total Sales": [2000, 300],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop", "Mouse"],
            "Total Sales": [2000, 300],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01", "2026-02"],
            "Total Sales": [2000, 300],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John", "Jane"],
            "Total Sales": [2000, 300],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    workbook = load_workbook(output_file)
    worksheet = workbook["Clean Data"]

    assert worksheet.auto_filter.ref == "A1:C3"


def test_export_report_formats_sales_values(tmp_path):
    df = pd.DataFrame({
        "Customer": ["John"],
        "Product": ["Laptop"],
        "Unit Price": [1000],
        "Total Sales": [2000],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop"],
            "Total Sales": [2000],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01"],
            "Total Sales": [2000],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["John"],
            "Total Sales": [2000],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    workbook = load_workbook(output_file)
    worksheet = workbook["Clean Data"]

    assert worksheet["C2"].number_format == "#,##0.00"
    assert worksheet["D2"].number_format == "#,##0.00"


def test_export_report_adjusts_column_widths(tmp_path):
    df = pd.DataFrame({
        "Customer": ["A very long customer name"],
        "Product": ["Laptop"],
        "Total Sales": [2000],
    })

    summaries = {
        "sales_by_product": pd.DataFrame({
            "Product": ["Laptop"],
            "Total Sales": [2000],
        }),
        "sales_by_month": pd.DataFrame({
            "Month": ["2026-01"],
            "Total Sales": [2000],
        }),
        "top_customers": pd.DataFrame({
            "Customer": ["A very long customer name"],
            "Total Sales": [2000],
        }),
    }

    output_file = tmp_path / "sales_report.xlsx"

    export_report(df, summaries, output_file)

    workbook = load_workbook(output_file)
    worksheet = workbook["Clean Data"]

    assert worksheet.column_dimensions["A"].width > 20


def test_sanitize_excel_text_protects_formula_prefixes():
    df = pd.DataFrame({
        "Customer": ["=SUM(A1:A2)", "+command", "-formula", "@formula"],
        "Quantity": [2, 3, 4, 5],
    })

    result = sanitize_excel_text(df)

    assert result["Customer"].tolist() == [
        "'=SUM(A1:A2)",
        "'+command",
        "'-formula",
        "'@formula",
    ]


def test_sanitize_excel_text_preserves_numeric_values():
    df = pd.DataFrame({
        "Customer": ["John", "Jane"],
        "Quantity": [-250, 100],
    })

    result = sanitize_excel_text(df)

    assert result["Quantity"].tolist() == [-250, 100]


def test_sanitize_excel_text_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "Customer": ["=1+1"],
    })

    result = sanitize_excel_text(df)

    assert df["Customer"].iloc[0] == "=1+1"
    assert result["Customer"].iloc[0] == "'=1+1"


def test_sanitize_excel_text_protects_formulas_with_leading_whitespace():
    df = pd.DataFrame({
        "Customer": [
            " =SUM(A1:A2)",
            "\t=1+1",
            "\r@formula",
        ]
    })

    result = sanitize_excel_text(df)

    assert result["Customer"].tolist() == [
        "' =SUM(A1:A2)",
        "'\t=1+1",
        "'\r@formula",
    ]


def test_export_report_stores_formula_like_text_as_strings(tmp_path):
    df = pd.DataFrame({
        "Customer": ["=1+1"],
        "Product": ["Laptop"],
        "Quantity": [2],
        "Unit Price": [100],
    })

    summaries = {
        "customer_sales": pd.DataFrame({
            "Customer": ["=1+1"],
            "Total Sales": [200],
        })
    }

    output_path = tmp_path / "report.xlsx"

    export_report(df, summaries, output_path)

    workbook = load_workbook(output_path, data_only=False)

    clean_cell = workbook["Clean Data"]["A2"]
    summary_cell = workbook["Summary"]["A3"]

    assert clean_cell.value == "'=1+1"
    assert clean_cell.data_type != "f"

    assert summary_cell.value == "'=1+1"
    assert summary_cell.data_type != "f"

    workbook.close()