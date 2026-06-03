# Data Directory

## How to obtain the dataset (required — not included in this repo)

The raw survey file **cannot be redistributed** under Pew Research Center's terms, so it is
gitignored. Each user must download it themselves (it's free):

1. Create a free account at **https://www.pewresearch.org/** (if you don't have one).
2. Go to the dataset page: **https://www.pewresearch.org/dataset/american-trends-panel-wave-126/**
3. Log in when prompted, then download the **ZIP** file.
4. Extract the ZIP. It contains an SPSS `.sav` data file plus a questionnaire and codebook.
5. Place the `.sav` file in **`data/raw/`**.

> **Expected filename:** Pew names ATP files like `ATP W126.sav`. The data loader
> (`src/data_loader.py`) auto-detects any `*.sav` in `data/raw/`, so the exact name does not
> matter — but note whatever filename you end up with here once confirmed.

## Dataset facts (validated against Pew's published reports)

| Field | Value |
|---|---|
| Survey | American Trends Panel, Wave 126 |
| Field dates | April 10–16, 2023 |
| Sample size | 5,073 U.S. adults |
| Topics | Racial attitudes; modern American family |
| Format | SPSS `.sav` (with value labels and variable labels embedded) |

## Directory layout

- `raw/` — the original `.sav` file (gitignored; you provide it)
- `processed/` — cleaned CSV/Parquet produced by Notebook 02 (gitignored; reproducible)

## Variable mapping

`notebooks/01_data_acquisition.ipynb` reads the embedded SPSS metadata (variable labels and
value labels) and writes a full variable dictionary here once the `.sav` is in place. This
section will be expanded with the concrete variable-name → question-text mapping after the
real file is inspected (per the project's "inspect a real sample first" rule).

## Citation

> Pew Research Center. *American Trends Panel Wave 126.* April 10–16, 2023. Dataset downloaded
> from https://www.pewresearch.org/dataset/american-trends-panel-wave-126/.
