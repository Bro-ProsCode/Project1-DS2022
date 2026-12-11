import pandas as pd
import pytest
from project_1.pipeline import (
    extract,
    transform,
    summarize,
    load,
    run_pipeline,
)  # bring in the functions to test

# Give sample with error in row 3 to test NA catching, and a misspelled family ("Aceracae") in row 4 to test the typo fix
SAMPLE = """Common_Name,Genus_Family,LatinName,DBH,Height,Spread
American Elm,Ulmaceae,Ulmus americana,10,40,10
American Elm,Ulmaceae,Ulmus americana,20,60,20
American Beech,Fagaceae,Fagus grandifolia,12,33,
Red Maple,Aceracae,Acer rubrum,4,20,8
"""


# Create a pytest fixture to avoid repeating setup code
@pytest.fixture
def sample_csv(tmp_path):
    p = tmp_path / "trees.csv"
    p.write_text(SAMPLE)
    return p


# ---- Extraction ----
def test_extraction_reads_everything(sample_csv):
    df = extract(sample_csv)
    assert len(df) == 4
    assert list(df.columns) == [
        "Common_Name",
        "Genus_Family",
        "LatinName",
        "DBH",
        "Height",
        "Spread",
    ]


# ---- Invalid / missing data ----
def test_transform_rejects_missing_spread(sample_csv):
    # Beech row has a blank Spread -> rejected; 3 of 4 rows kept
    df = transform(extract(sample_csv))
    assert len(df) == 3
    assert "Fagaceae" not in df["family"].values


def test_transform_rejects_zero_values():
    # Height of 0 means "not measured" -> row rejected
    raw = pd.DataFrame({
        "Common_Name": ["A", "B"],
        "Genus_Family": ["Ulmaceae", "Ulmaceae"],
        "LatinName": ["Ulmus americana", "Ulmus americana"],
        "DBH": [10, 10],
        "Height": [40, 0],
        "Spread": [10, 10],
    })
    df = transform(raw)
    assert len(df) == 1


# ---- Transformations ----
def test_transform_converts_to_cm(sample_csv):
    df = transform(extract(sample_csv))
    # first tree: DBH 10 in -> 25.4 cm
    assert df.iloc[0]["DBH_cm"] == pytest.approx(25.4)


def test_transform_calculates_areas(sample_csv):
    df = transform(extract(sample_csv))
    first = df.iloc[0]
    # DBH 10 -> 0.005454 * 10^2 = 0.5454 sq ft
    assert first["basal_area_sqft"] == pytest.approx(0.5454)
    # Spread 10 -> pi * 5^2 = 78.54 sq ft
    assert first["canopy_area_sqft"] == pytest.approx(78.54, abs=0.01)
    assert first["Genus"] == "Ulmus"


def test_transform_col_rename(sample_csv):
    df = transform(extract(sample_csv))
    assert "Genus_Family" not in df.columns
    assert "family" in df.columns


def test_transform_fixes_family_typo(sample_csv):
    # "Aceracae" (typo) -> "Aceraceae"
    df = transform(extract(sample_csv))
    assert "Aceracae" not in df["family"].values
    assert "Aceraceae" in df["family"].values


def test_summarize_rounds_to_two_decimals():
    df = pd.DataFrame({
        "family": ["Ulmaceae"] * 3,
        "LatinName": ["Ulmus americana"] * 3,
        "DBH": [1, 1, 2],          # mean = 1.3333...
        "Height": [10, 10, 10],
        "canopy_area_sqft": [1.0, 1.0, 1.0],
    })
    result = summarize(df)
    assert result.loc[0, "avg_dbh"] == 1.33


# ---- Loading ----
def test_load_writes_expected_file(tmp_path):
    out = tmp_path / "out.csv"
    load(pd.DataFrame({"family": ["Ulmaceae"], "tree_count": [2]}), out)
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["family", "tree_count"]
    assert saved.loc[0, "tree_count"] == 2


# ---- Complete pipeline ----
def test_full_pipeline(sample_csv, tmp_path):
    out = tmp_path / "summary.csv"
    result = run_pipeline(sample_csv, out)
    # 2 families survive: Aceraceae (1 tree) and Ulmaceae (2 trees), sorted A-Z
    assert list(result["family"]) == ["Aceraceae", "Ulmaceae"]
    assert list(result["tree_count"]) == [1, 2]
    assert result.loc[1, "avg_dbh"] == pytest.approx(15.0)
    assert out.exists()