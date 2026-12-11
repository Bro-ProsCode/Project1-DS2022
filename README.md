# Project1-DS2022

This pipeline takes in data from a tree identification dataset and cleans it,
then summarizes the trees by botanical family. It runs in a single Docker container
and writes the summary to a folder on your computer, so the results stay after the
container exits.

All project files are in [`project-1/`](project-1/).

## Architecture

![Architecture diagram](project-1/assets/ArchitectureV2.png)

## What each stage does

The code is in [`project-1/src/project_1/pipeline.py`](project-1/src/project_1/pipeline.py).
Each stage is its own function.

| Stage | Function | What it does |
|---|---|---|
| Extract | `extract()` | Reads `data/Treedataset.csv` (2,303 rows) into a DataFrame. |
| Transform | `transform()` | Converts DBH, Height and Spread to numbers. Rejects rows with missing, non-numeric, zero or negative measurements, or no Latin name. Adds `DBH_cm`, `Genus`, `basal_area_sqft` and `canopy_area_sqft`. Renames `Genus_Family` to `family` and fixes the misspelling "Aceracae". |
| Transform | `summarize()` | Groups by family: tree count, average DBH, average height and total canopy area, rounded to 2 decimals. |
| Load | `load()` | Writes the summary to `output/family_summary.csv`. |

`run_pipeline()` runs all four stages and prints run metrics: records read, rejected
and kept, rows written, and elapsed time.

## How to run it

You need Docker. Run every command from the `project-1/` folder:

```bash
cd project-1
```

**Build the image:**

```bash
docker build -t tree-pipeline .
```

**Run the pipeline on the sample data:**

```bash
docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" tree-pipeline
```

The two `-v` flags mount folders from your computer into the container:
`project-1/data/` is the input, and `project-1/output/` is where the result is saved,
so it stays after the container exits. In Windows Command Prompt, use `%cd%` instead of `$(pwd)`.

**Run the tests:**

```bash
docker run --rm tree-pipeline uv run pytest -v
```

pytest reports each test as passed or failed and exits with a non-zero status if any
test fails.

**Configuration:** none. The pipeline uses no environment variables or accounts. A copy
of the sample data is also built into the image, so the tests and the pipeline still
run if the `data/` folder is not mounted.

## Output

The output is saved to **`project-1/output/family_summary.csv`**: one row per tree family.
The run on the sample data prints:

```
Records read:     2303
Records rejected: 31
Records kept:     2272
Rows written:     27 -> /app/output/family_summary.csv
```

The first rows of the expected output (the full file is in the repo):

| family | tree_count | avg_dbh | avg_height | total_canopy_area_sqft |
|---|---|---|---|---|
| Aceraceae | 511 | 11.24 | 32.88 | 231452.91 |
| Anacardiaceae | 1 | 1.0 | 5.0 | 7.07 |
| Betulaceae | 134 | 6.2 | 24.12 | 31485.04 |

## Tests

[`project-1/tests/pipeline_test.py`](project-1/tests/pipeline_test.py) has 10 tests that
use a small fixed sample of 4 trees:

| Required case | Tests |
|---|---|
| Extraction | `test_extraction_reads_everything` |
| Transformation | `test_transform_converts_to_cm`, `test_transform_calculates_areas`, `test_transform_col_rename`, `test_transform_fixes_family_typo`, `test_summarize_rounds_to_two_decimals` |
| Invalid or missing data | `test_transform_rejects_missing_spread`, `test_transform_rejects_zero_values` |
| Loading | `test_load_writes_expected_file` |
| Complete pipeline | `test_full_pipeline` |

## Data source

*Middlebury College, Vermont Street Tree Inventory Data*, hosted by the Forest Ecosystem
Monitoring Cooperative (FEMC):
<https://www.uvm.edu/femc/data/archive/project/middlebury_college_vermont_street_tree_inventory/dataset/middlebury-college-vermont-street-tree-inventory/metadata>.
Licensed under [CC BY-SA 4.0](http://creativecommons.org/licenses/by-sa/4.0/).

Full data and code credits are in [CREDITS.md](CREDITS.md).

## License

The code is released under the MIT license. See [LICENSE](LICENSE).
