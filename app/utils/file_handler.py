import os
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.utils.tabular import get_tabular_format, read_uploaded_tabular_file


UPLOAD_FOLDER = "uploads"


def validate_tabular_file(file: UploadFile):
    get_tabular_format(file.filename)
    read_uploaded_tabular_file(file)


def save_uploaded_file(file: UploadFile) -> str:
    validate_tabular_file(file)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # UploadFile.filename is supplied by the client.  Retain only its basename
    # so a crafted filename cannot influence the storage path.
    filename = Path(file.filename or "dataset").name
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

    file.file.seek(0)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_path
