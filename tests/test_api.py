from pathlib import Path
from fastapi.testclient import TestClient
from app.api import app, MAX_FILE_SIZE
import pytest


client = TestClient(app)


def mock_pipeline(input_folder, output_path):
    """
    Simulate the sales pipeline by creating a dummy Excel report.
    This keeps API tests independent of the actual processing logic.
    """
    Path(output_path).write_bytes(b"fake excel report")


def pipeline_raises_value_error(input_folder, output_path):
    raise ValueError("Missing required columns: Unit Price")


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Sales Report Cleaner API",
        "status": "running"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_cors_allows_local_frontend_origin():
    response = client.options(
        "/process-sales",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:5173"
    )


def test_cors_rejects_unapproved_origin():
    response = client.options(
        "/process-sales",
        headers={
            "Origin": "https://unauthorized-example.com",
            "Access-Control-Request-Method": "POST",
        }
    )

    assert "access-control-allow-origin" not in response.headers


def test_process_sales_single_file(monkeypatch):
    monkeypatch.setattr("app.api.run_pipeline", mock_pipeline)

    files = {
        "files": (
            "sales.csv",
            b"Date,Customer,Product,Quantity,Unit Price\n"
            b"2026-03-01,John,Laptop,2,2500",
            "text/csv"
        )
    }

    response = client.post("/process-sales", files=files)

    assert response.status_code == 200
    assert response.headers["content-type"] == (
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet"
    )
    assert response.content == b"fake excel report"
    assert "attachment" in response.headers["content-disposition"]


def test_process_sales_multiple_files(monkeypatch):
    monkeypatch.setattr("app.api.run_pipeline", mock_pipeline)

    files = [
        (
            "files",
            (
                "sales1.csv",
                b"Date,Customer,Product,Quantity,Unit Price\n"
                b"2026-03-01,John,Laptop,2,2500",
                "text/csv"
            )
        ),
        (
            "files",
            (
                "sales2.csv",
                b"Date,Customer,Product,Quantity,Unit Price\n"
                b"2026-03-02,Jane,Mouse,3,200",
                "text/csv"
            )
        )
    ]

    response = client.post("/process-sales", files=files)

    assert response.status_code == 200
    assert response.content == b"fake excel report"


def test_process_sales_invalid_file_type(monkeypatch):
    pipeline_called = False

    def mock_pipeline_check(input_folder, output_path):
        nonlocal pipeline_called
        pipeline_called = True

    monkeypatch.setattr(
        "app.api.run_pipeline",
        mock_pipeline_check
    )

    files = {
        "files": (
            "sales.txt",
            b"This is not a sales report.",
            "text/plain"
        )
    }

    response = client.post("/process-sales", files=files)

    assert response.status_code == 400
    assert response.json() == {
        "detail": (
            "Unsupported file type: .txt. "
            "Upload CSV or XLSX files."
        )
    }

    assert pipeline_called is False


def test_process_sales_missing_required_column_returns_400(monkeypatch):
    monkeypatch.setattr(
        "app.api.run_pipeline",
        pipeline_raises_value_error
    )

    files = {
        "files": (
            "sales.csv",
            b"Date,Customer,Product,Quantity,Price\n"
            b"2026-03-01,John,Laptop,2,2500",
            "text/csv"
        )
    }

    response = client.post("/process-sales", files=files)

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Missing required columns: Unit Price"
    }


def test_process_sales_rejects_oversized_file(monkeypatch):
    pipeline_called = False

    def mock_pipeline_check(input_folder, output_path):
        nonlocal pipeline_called
        pipeline_called = True

    monkeypatch.setattr(
        "app.api.run_pipeline",
        mock_pipeline_check
    )

    files = {
        "files": (
            "large_sales.csv",
            b"x" * (MAX_FILE_SIZE + 1),
            "text/csv"
        )
    }

    response = client.post("/process-sales", files=files)

    assert response.status_code == 413
    assert response.json() == {
        "detail": "Each uploaded file must be 10 MB or smaller."
    }
    assert pipeline_called is False


def test_process_sales_deletes_report_after_response(monkeypatch):
    created_reports = []

    def mock_pipeline(input_folder, output_path):
        report_path = Path(output_path)
        report_path.write_bytes(b"fake excel report")
        created_reports.append(report_path)

    monkeypatch.setattr("app.api.run_pipeline", mock_pipeline)

    files = {
        "files": (
            "sales.csv",
            b"Date,Customer,Product,Quantity,Unit Price\n"
            b"2026-03-01,John,Laptop,2,2500",
            "text/csv"
        )
    }

    response = client.post("/process-sales", files=files)

    assert response.status_code == 200
    assert response.content == b"fake excel report"
    assert len(created_reports) == 1
    assert not created_reports[0].exists()


def test_process_sales_deletes_report_after_unexpected_error(monkeypatch):
    created_reports = []

    def mock_pipeline(input_folder, output_path):
        report_path = Path(output_path)
        report_path.write_bytes(b"partial report")
        created_reports.append(report_path)

        raise RuntimeError("Unexpected processing error")

    monkeypatch.setattr("app.api.run_pipeline", mock_pipeline)

    files = {
        "files": (
            "sales.csv",
            b"Date,Customer,Product,Quantity,Unit Price\n"
            b"2026-03-01,John,Laptop,2,2500",
            "text/csv"
        )
    }

    with pytest.raises(RuntimeError, match="Unexpected processing error"):
        client.post("/process-sales", files=files)

    assert len(created_reports) == 1
    assert not created_reports[0].exists()
