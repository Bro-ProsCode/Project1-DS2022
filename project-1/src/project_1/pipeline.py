from pathlib import Path
import math
import pandas as pd

# Build the path from this file's location (src/project_1/ -> up two levels = project-1/)
ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "Treedataset.csv"
OUTPUT_PATH = ROOT / "output" / "family_summary.csv"
NUMERIC = ["DBH", "Height", "Spread"]


# ==== EXTRACT the data ====
def extract(path):
    """Read the raw tree CSV."""
    return pd.read_csv(path)


# ==== TRANSFORM the data ====
def transform(df):
    """Clean the rows, reject invalid ones, and add calculated columns."""
    df = df.copy()
    n_before = len(df)

    df[NUMERIC] = df[NUMERIC].apply(pd.to_numeric, errors="coerce")  # convert to numbers; "abc" -> NaN
    print("Number of NA vals: " + str(df.isna().sum().sum()))  # print NA cell count
    df = df.dropna(subset=NUMERIC + ["LatinName"])  # drop na vals
    df = df[(df[NUMERIC] > 0).all(axis=1)]  # drop rows with zero or negative sizes
    print(f"Rejected {n_before - len(df)} rows")

    # adds a Diameter at Breast Height (DBH) col in cm
    df["DBH_cm"] = df["DBH"] * 2.54

    # pull the genus out the LatinName column and add it as a new column
    df["Genus"] = df["LatinName"].str.split(" ").str[0]

    # Calculate the trunk's cross-sectional area and add as new col
    df["basal_area_sqft"] = df["DBH"] ** 2 * 0.005454

    # Calculate and add new canopy area col
    df["canopy_area_sqft"] = math.pi * (df["Spread"] / 2) ** 2

    # Create family col since the "genus_family" col is actually just family
    df = df.rename(columns={"Genus_Family": "family"})
    return df


def summarize(df):
    """Summarize the data by grouping by family (one row per family)."""
    return df.groupby("family", as_index=False).agg(
        tree_count=("LatinName", "size"),
        avg_dbh=("DBH", "mean"),
        avg_height=("Height", "mean"),
        total_canopy_area_sqft=("canopy_area_sqft", "sum"),
    )


# ==== LOAD (export) the data ====
def load(df, path):
    """Export the data to CSV (output/ should be a mounted folder)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def run_pipeline(in_path=DATA_PATH, out_path=OUTPUT_PATH):
    """Run extract -> transform -> summarize -> load."""
    summary = summarize(transform(extract(in_path)))
    load(summary, out_path)
    return summary


if __name__ == "__main__":
    run_pipeline()