from fastapi import UploadFile, HTTPException
from app.utils.tabular import read_uploaded_tabular_file


def extract_csv_metadata(file: UploadFile):

    try:
        
        file.file.seek(0)
        
        df = read_uploaded_tabular_file(file)

        file.file.seek(0)

        return {
            "row_count": len(df),
            "column_count": len(df.columns)
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to process tabular dataset."
        )


def extract_tabular_metadata(file: UploadFile):
    return extract_csv_metadata(file)
