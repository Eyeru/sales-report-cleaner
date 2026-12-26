from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from pathlib import Path
import shutil
import tempfile
from fastapi.responses import FileResponse
import uuid

from app.main import run_pipeline


app = FastAPI(
    title="Sales Report Cleaner API",
    description="API for cleaning sales data and generating reports.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Sales Report Cleaner API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}


@app.post("/process-sales")
async def process_sales(files: list[UploadFile] = File(...)):

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one file."
        )

    for uploaded_file in files:
        if not uploaded_file.filename:
            raise HTTPException(
                status_code=400,
                detail="An uploaded file has no filename."
            )

        extension = Path(uploaded_file.filename).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unsupported file type: {extension}. "
                    "Upload CSV or XLSX files."
                )
            )
    report_dir = Path("data/output/api_reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    report_filename = f"sales_report_{uuid.uuid4().hex}.xlsx"
    report_path = report_dir / report_filename

    # Create a temporary directory to store uploaded files
    with tempfile.TemporaryDirectory() as temp_dir:
        for uploaded_file in files:
            original_name = (
                uploaded_file.filename.replace("\\", "/").split("/")[-1]
            )
            safe_filename = f"{uuid.uuid4().hex}_{original_name}"
            file_path = Path(temp_dir) / safe_filename

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(uploaded_file.file, buffer)
        try:
            run_pipeline(
                input_folder=temp_dir,
                output_path=str(report_path)
            )
        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

        return FileResponse(
            path=report_path,
            filename=report_filename,
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    schemas = openapi_schema["components"]["schemas"]

    body_schema = schemas["Body_process_sales_process_sales_post"]

    file_items = body_schema["properties"]["files"]["items"]

    file_items.pop("contentMediaType", None)
    file_items["format"] = "binary"

    app.openapi_schema = openapi_schema

    return app.openapi_schema


app.openapi = custom_openapi
