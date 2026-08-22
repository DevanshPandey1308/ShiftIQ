import pandas as pd
import numpy as np

from app.utils.tabular import json_safe


def generate_dataset_profile(df: pd.DataFrame):

    profile = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "column_names": list(df.columns),
        "column_types": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "missing_value_rates": (df.isnull().mean() * 100).round(4).to_dict(),
        "cardinality": df.nunique(dropna=True).to_dict(),
        "duplicate_rows": int(df.duplicated().sum())
    }

    return json_safe(profile)

def get_numeric_statistics(df: pd.DataFrame):

    numeric_df = df.select_dtypes(include="number")

    stats = {}

    for column in numeric_df.columns:
        values = pd.to_numeric(numeric_df[column], errors="coerce").to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        distribution = {"bin_edges": [], "counts": []}
        if values.size:
            lower, upper = float(values.min()), float(values.max())
            if lower == upper:
                lower -= 0.5
                upper += 0.5
            counts, edges = np.histogram(values, bins=np.linspace(lower, upper, 11))
            distribution = {
                "bin_edges": edges.tolist(),
                "counts": counts.tolist(),
            }
        stats[column] = {
            "mean": float(numeric_df[column].mean()),
            "median": float(numeric_df[column].median()),
            "minimum": float(numeric_df[column].min()),
            "maximum": float(numeric_df[column].max()),
            "std_dev": float(numeric_df[column].std()),
            "distribution": distribution,
        }

    return json_safe(stats)

def get_categorical_statistics(df: pd.DataFrame):

    categorical_df = df.select_dtypes(include="object")

    stats = {}

    for column in categorical_df.columns:
        frequencies = categorical_df[column].dropna().value_counts()
        stats[column] = {
            "unique_values": int(categorical_df[column].nunique()),
            "most_frequent": (
                categorical_df[column].mode()[0]
                if not categorical_df[column].mode().empty
                else None
            ),
            "missing_values": int(categorical_df[column].isnull().sum()),
            "distribution": frequencies.to_dict(),
        }

    return json_safe(stats)
