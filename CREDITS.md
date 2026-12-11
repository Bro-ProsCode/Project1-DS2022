# Credits

## Data

`project-1/data/Treedataset.csv`: a tree inventory of 2,303 records (common name,
family, Latin name, DBH, height and spread).

- **Dataset:** *Middlebury College, Vermont Street Tree Inventory Data*, part of the
  project "Middlebury College, Vermont Street Tree Inventory"
- **Host:** Forest Ecosystem Monitoring Cooperative (FEMC), University of Vermont
- **Link:** <https://www.uvm.edu/femc/data/archive/project/middlebury_college_vermont_street_tree_inventory/dataset/middlebury-college-vermont-street-tree-inventory/metadata>
- **License:** [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](http://creativecommons.org/licenses/by-sa/4.0/)
- **Terms of use:** [FEMC data use policy](https://www.uvm.edu/femc/about/data_policy)

The MIT license in [LICENSE](LICENSE) covers this project's code only. The dataset
is not covered by the MIT license. The original data in `project-1/data/` and the
derived summary in `project-1/output/family_summary.csv` are shared under
CC BY-SA 4.0, as that license requires for adapted data.

Changes made by this project: non-numeric and non-positive measurements are
dropped, the misspelled family name "Aceracae" is corrected to "Aceraceae", and
calculated columns (DBH in cm, genus, basal area, canopy area) are added. See
`project-1/src/project_1/pipeline.py`.

## Code and tools

This project's code is written by Bro-ProsCode and released under the MIT license.
It relies on these open-source projects:

| Project | Used for | License |
|---|---|---|
| [Python](https://www.python.org/) | Language runtime | PSF License |
| [pandas](https://pandas.pydata.org/) | Reading, cleaning and summarizing the data | BSD 3-Clause |
| [NumPy](https://numpy.org/) | Numeric support for pandas | BSD 3-Clause |
| [pytest](https://pytest.org/) | Tests | MIT |
| [uv](https://github.com/astral-sh/uv) | Dependency management and the Docker build | MIT or Apache 2.0 |
| [Docker](https://www.docker.com/) `python:3.13-slim` image | Container runtime | Python image: PSF and component licenses |
