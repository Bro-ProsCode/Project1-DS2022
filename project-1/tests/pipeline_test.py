import pandas as pd
import pytest
from project_1.pipeline import (
    extract,
    transform,
    summarize,
    load,
    run_pipeline,
)  # bring in the functions to test

# Give sample with error in row 3 to test NA catching
SAMPLE = """Common_Name,Genus_Family,LatinName,DBH,Height,Spread
American Elm,Ulmaceae,Ulmus americana,10,40,10
American Elm,Ulmaceae,Ulmus americana,20,60,20
American Beech,Fagaceae,Fagus grandifolia,12,33,
"""


# Create a pytest fixture to avoid repeating setup code
@pytest.fixture
def sample_csv(tmp_path):
    p = tmp_path / "trees.csv"
    p.write_text(SAMPLE)
    return p


def test_extraction_reads_everything(sample_csv):
    df = extract(sample_csv)
    assert len(df) == 3
    assert list(df.columns) == [
        "Common_Name",
        "Genus_Family",
        "LatinName",
        "DBH",
        "Height",
        "Spread",
    ]


def test_transform_rejects_missing_spread(sample_csv):
    df = transform(extract(sample_csv))
    assert len(df) == 2
    assert "Fagaceae" not in df["family"].values


def test_transform_converts_to_cm(sample_csv):
    df = transform(extract(sample_csv))
    # first tree: DBH 10 in -> 25.4 cm
    assert df.iloc[0]["DBH_cm"] == pytest.approx(25.4)


def test_transform_col_rename(sample_csv):
    df = transform(extract(sample_csv))
    assert "Genus_Family" not in df.columns
    assert "family" in df.columns


def test_load_writes_expected_file(tmp_path):
    out = tmp_path / "out.csv"
    load(pd.DataFrame({"family": ["Ulmaceae"], "tree_count": [2]}), out)
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["family", "tree_count"]
    assert saved.loc[0, "tree_count"] == 2


def test_full_pipeline(sample_csv, tmp_path):
    result = run_pipeline(sample_csv, tmp_path / "summary.csv")
    assert len(result) == 1
    assert result.loc[0, "tree_count"] == 2
    assert result.loc[0, "avg_dbh"] == pytest.approx(15.0)