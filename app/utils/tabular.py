import math
from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import HTTPException, UploadFile

from app.services.storage_service import get_object_storage


SUPPORTED_TABULAR_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def get_tabular_format(filename: str | None) -> str:
    extension = Path(filename or "").suffix.lower()
    if extension not in SUPPORTED_TABULAR_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX, and XLS files are supported."
        )
    return extension


def read_uploaded_tabular_file(file: UploadFile) -> pd.DataFrame:
    try:
        file.file.seek(0)
        contents = file.file.read()
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded tabular dataset."
        ) from exc
    finally:
        file.file.seek(0)

    return read_tabular_bytes(file.filename, contents)


def read_tabular_bytes(filename: str | None, contents: bytes) -> pd.DataFrame:
    extension = get_tabular_format(filename)
    try:
        source = BytesIO(contents)
        dataframe = pd.read_csv(source) if extension == ".csv" else pd.read_excel(source)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded tabular dataset."
        ) from exc

    if dataframe.empty or not len(dataframe.columns):
        raise HTTPException(
            status_code=400,
            detail="Dataset must contain headers and at least one data row."
        )
    return dataframe


def read_tabular_file(file_path: str) -> pd.DataFrame:
    extension = get_tabular_format(file_path)
    contents = get_object_storage().download_bytes(file_path)
    source = BytesIO(contents)
    return pd.read_csv(source) if extension == ".csv" else pd.read_excel(source)


def json_safe(value):
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_safe(item) for item in value]
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    return value
