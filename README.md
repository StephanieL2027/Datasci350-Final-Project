# DATASCI 350 final project starter

This is the starter repository for the DATASCI 350 final project. It gives
you a working pipeline on day one: a script that pulls data from the World
Bank API, a Quarto report that turns that data into a figure, and a
Dockerfile that renders the report inside a container.

Everything here is an example. Replace it with your own work. Keep the
structure.

## What is in the repository

| Path | What it does |
|------|--------------|
| `scripts/pull_data.py` | Calls the World Bank API once and saves the response to `data/raw/` |
| `data/raw/` | The saved data snapshot. Committed to the repository on purpose |
| `report.qmd` | The Quarto report, with headings that match the grading rubric |
| `requirements.txt` | The Python packages, pinned to exact versions |
| `Dockerfile` | The recipe that builds the container |
| `.dockerignore` | The list of files that stay out of the image |
| `.gitattributes` | Keeps Linux line endings, so scripts work inside the container |

## The design rule

Read this part twice, because the rubric turns on it.

The pull script talks to the API. The report does not. The report reads
only the saved copy in `data/raw/`, and that snapshot is committed to the
repository.

The reason is simple. The API may change its format, rename an indicator,
or be down on the day I mark your project. If your report called the API
while rendering, it would break, and a report that does not render scores
nothing for reproducibility. With the snapshot committed, the container
renders the same report in December that it rendered in November, on any
machine, even with no internet connection.

So you pull once, commit the snapshot, and leave it alone.

## Getting started

Fork or clone this repository first. Work in your group's own copy.

### Step 1: pull the data

The pull script runs on your own computer, so it needs Python and the
packages first. You need Python 3.11 or newer, because the pinned pandas
version does not install on older ones. Check your version.

```bash
python3 --version
```

If it is older, install a newer one from python.org. Then create a virtual
environment and install the packages, as in Lecture 23.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Open `scripts/pull_data.py`. Change the indicator, the countries, the years,
and the output name in the CONFIGURATION block near the top. If you change
the output name, change the CSV file name in `report.qmd` as well.

Run the script from the top folder of the repository.

```bash
python scripts/pull_data.py
```

The script writes two files into `data/raw/`. One is the raw JSON
response. The other is a tidy CSV.

Commit both files.

```bash
git add data/raw/
git commit -m "data: add World Bank snapshot"
```

### Step 2: build the container

Warning: the first build downloads Ubuntu, Quarto, and every Python
package. It takes several minutes. Later builds are much faster.

Run this command from the top folder of the repository.

```bash
docker build -t datasci350-project .
```

The `-t` flag names the image. The `.` tells Docker to use the current
folder as the build context.

### Step 3: render the report

Run the container.

```bash
docker run --rm -v "$(pwd)/output:/project/output" datasci350-project
```

The rendered report appears at `output/report.html`. Open it in a browser.

Here is what the flags mean.

- `--rm` deletes the container after it exits. The image stays.
- `-v "$(pwd)/output:/project/output"` connects the `output` folder inside
  the container to an `output` folder on your computer. Without it, the
  report renders inside the container and disappears with it.

You never need to push the image to Docker Hub. I build it myself from
your repository.

## Test the container early

Warning: a Dockerfile that fails on the night of the deadline cannot be
fixed in time. Build the container in the first week of the project.

Test it the way I will test it. Do not test only in the folder where you
wrote the code, because that computer already has your packages installed.

1. Clone your repository into a new, empty folder.
2. Change into that folder.
3. Build the image.
4. Run the container.
5. Confirm that `output/report.html` exists and contains your figures.

If step 5 fails, your project fails the reproducibility criterion, which
is 30% of the project grade.

## Working in a mixed group

Some of you use macOS and some use Windows with WSL. The container runs
Linux, so a few habits keep everyone's build working.

- Match the letter case of file names exactly. macOS treats `Data.csv`
  and `data.csv` as the same file, but Linux does not. A path that works
  on a Mac can fail inside the container.
- Keep Linux line endings. The `.gitattributes` file in this repository
  tells Git to do this for you, so do not delete it.
- On Windows, clone the repository inside your WSL home folder (`~/`),
  not under `/mnt/c/`. Turn on WSL integration in Docker Desktop
  (Settings, then Resources, then WSL integration), and run every command
  in the WSL terminal.
- Each member builds the image from the repository. Do not share built
  images: an image built on an Apple Silicon Mac does not run on most
  Windows laptops, and the other way round.

## Adding a package

Add the package to `requirements.txt`. Pin it to an exact version with
`==`. Rebuild the image.

Do not install packages by hand inside a running container. Those changes
disappear, and my build will not have them.

## Reminders

Your report needs a research question, at least two visualisations,
analysis that fits the question, an honest limitations section, a note on
your use of AI, and a contribution statement.

Every group member must commit their own work to the repository. I read
the commit history.

Full instructions and the grading rubric are in the course repository,
under `project/project-instructions.pdf`.

## GDP–UHC research question

The Methods and Results sections use the project's original saved indicators:
GDP per capita in current US dollars (`NY.GDP.PCAP.CD`) and UHC service coverage
(`SH_UHC_SCI`). No PPP series is used. Current-dollar GDP is affected by inflation
and exchange rates; annual comparisons should not be interpreted as real growth.
The existing Research question, Data, Limitations and Conclusion sections are
preserved.

Methods explains the graph choice, indicator use, complete country-year grid,
same-year matching, annual correlations, log-GDP regression and group summaries.
Results presents the 2023 labelled scatter, separate 2014–2023 panels, and the
numerical tables. All analysis code remains visible. Rendering reads only local
snapshots and exports seven full-precision CSVs, two figures and `key_numbers.txt`
to `output/gdp_uhc/`. The GDP column is named `gdp_current_usd` to make its unit
explicit. Generated outputs are ignored by Git and recreated by the container.

Income labels in `data/raw/income_groups_fy2024.csv` are the 12 selected countries
from the `FY24` column (column AL) in the `Country Analytical History` sheet of
`income_classification_history.xlsx`. The original workbook was downloaded
2026-12-06 from the World Bank's [historical classification download](https://ddh-openapi.worldbank.org/resources/DR0095334/download).
These fixed categories were effective July 2023 and based on 2022 Atlas GNI;
they are not current classifications or annually varying labels.

Build and render without network access:

```bash
docker build -t datasci350-project .
docker run --rm --network none -v "$(pwd)/output:/project/output" datasci350-project
python scripts/verify_gdp_uhc.py
```

The verification script independently checks exported numbers using Python's
standard library. It can also run in the image:

```bash
docker run --rm --network none -v "$(pwd)/output:/project/output" datasci350-project python scripts/verify_gdp_uhc.py
```

The seven CSVs contain all country-years, the main-year country table, annual
correlations and fit coefficients, annual income-group descriptive statistics,
annual residuals, and missingness by country and by year. The report checks the
CSV values against their original JSON responses before analysis.

Quarto 1.10.18 adds optional jQuery/RequireJS CDN includes for HTML table output,
so offline rendering emits two resource warnings. The static tables, embedded
PNG figures and visible code render without those resources; no data API is
called. The original `scripts/pull_data.py` remains the optional download step,
separate from rendering.
