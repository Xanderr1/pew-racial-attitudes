# Racial Attitudes in the U.S. — Pew ATP Wave 126

A weighted survey-data pipeline and analysis of U.S. public opinion on the Black Lives Matter
movement, racial inequality, and the treatment of Black people, using **Pew Research Center's
American Trends Panel Wave 126** (April 2023, 5,073 U.S. adults). Every estimate is
survey-weighted and **validated against Pew's own published figures**.

> Companion to the *racial-equity-grantmaking* project: that one analyzes how **funders**
> behave; this one analyzes what the **public** thinks.

## Key findings

*All figures survey-weighted (n = 5,073).*

- **Partisanship is the dominant divide.**   ~84% of Democrats vs ~17% of Republicans support BLM
  — the largest gap of any factor (chi-square Cramér's V = **0.67**, very large).
- **Race matters too, even net of party.** Black adults are most supportive (~81%); in a weighted
  logistic model, Black respondents have ~2× the odds of supporting BLM vs White respondents,
  controlling for party, age, education, gender, income, and region.
- **Race × party interaction.** Among Democrats, support is uniformly high across races; among
  Republicans it varies sharply — Black Republicans (~45%) are about **3× as likely** to support
  BLM as White Republicans (~14%).
- **Perceived unfair treatment peaks in policing.** ~68% say Black people are treated less fairly
  than White people in dealing with the police — far above voting (~37%).

## Validation against Pew's published report

Weighted estimates reproduce *"Support for the Black Lives Matter Movement Has Dropped
Considerably From Its Peak in 2020"* (Pew, June 14, 2023) within ±1 percentage point:

| Statistic | This project | Pew published |
|---|---|---|
| Support BLM (overall) | 50.6% | 51% |
| Support BLM (Black adults) | 81.1% | 81% |
| Support BLM (Democrats) | 83.9% | 84% |
| Oppose BLM (Republicans) | 81.6% | 82% |

These four checks are enforced as automated tests (`tests/test_validation.py`).

## Methodology

- **Data:** Pew ATP Wave 126 SPSS `.sav`, read with `pyreadstat` (preserves variable + value
  labels). Single survey weight `WEIGHT_W126` applied to **all** statistics.
- **Cleaning:** "Refused" (99) and "DK/No lean" (9) → `NaN`; numeric codes → readable labels from
  the embedded metadata; derived `blm_support`, `age_group`, `party_3way` (leaners folded in), and
  `racial_fairness_index` (0–6 count of domains where Black people are seen as treated less fairly).
- **Analysis:** weighted distributions and cross-tabs; weighted chi-square with Cramér's V;
  weighted logistic regression (odds ratios) for BLM support; weighted least squares for the
  fairness index.
- **Inference caveat:** the public file ships a single final weight (no replicate weights), so
  model standard errors are approximate. Point estimates and effect sizes are the robust takeaways.

## Repository structure

```
pew-racial-attitudes/
├── notebooks/
│   ├── 01_data_acquisition.ipynb   # load .sav, inspect metadata, variable dictionary
│   ├── 02_data_cleaning.ipynb      # recode, derive vars, validate vs Pew, load SQLite
│   ├── 03_eda.ipynb                # weighted distributions, cross-tabs, domain + descriptor charts
│   ├── 04_analysis.ipynb           # chi-square + Cramér's V, interaction, logistic + WLS
│   └── 05_findings.ipynb           # narrative + polished visuals
├── src/
│   ├── data_loader.py              # find/load .sav, build variable dictionary
│   ├── cleaning.py                 # NaN-safe recodes + derived variables + item labels
│   ├── analysis.py                 # weighted %, crosstab, chi-square/Cramér's V helpers
│   └── visualization.py            # consistent styled charts with Pew attribution
├── sql/
│   ├── create_tables.sql           # responses table schema
│   └── analysis_queries.sql        # weighted analytical queries
├── tests/                          # pytest: loader, cleaning (incl. NaN units), Pew validations
├── data/
│   ├── raw/                        # the .sav (gitignored — you download it; see data/README.md)
│   └── processed/                  # cleaned outputs (gitignored, reproducible)
├── requirements.txt / requirements-lock.txt
└── setup.sh
```

## How to reproduce

**Prerequisites:** Python 3.11+ (from [python.org](https://www.python.org/downloads/) — on Windows,
**not** the Microsoft Store build, which can hang on `venv`). Use a short project path on Windows
(e.g. `C:\Projects\`) to avoid the 260-char path limit.

```bash
git clone https://github.com/Xanderr1/pew-racial-attitudes.git
cd pew-racial-attitudes

python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt        # or requirements-lock.txt for exact versions
```

### Get the data (required — not in this repo)

The `.sav` cannot be redistributed under Pew's terms, so you download it (free):

1. Create a free account at <https://www.pewresearch.org/>.
2. Go to <https://www.pewresearch.org/dataset/american-trends-panel-wave-126/>, log in, download the ZIP.
3. Extract it into `data/raw/` (the loader auto-detects the `.sav` — Pew names it `ATP W126.sav`).

See `data/README.md` for details.

### Run

```bash
# Notebooks, in order (each is also runnable headless):
jupyter lab        # then run 01 -> 02 -> 03 -> 04 -> 05
# or:
jupyter nbconvert --to notebook --execute notebooks/01_data_acquisition.ipynb
# ... 02 .. 05

pytest -q          # runs the validation + cleaning tests (skips gracefully if .sav absent)
```

In Jupyter/VS Code, select the **"Python (.venv pew-atp)"** kernel (registered during setup) or the
`.venv` interpreter. `ipykernel` is in `requirements.txt`.

### If `pyreadstat` won't install

It ships prebuilt wheels for most platforms. If pip can't find one for your Python/OS, either use a
slightly older Python (3.11/3.12) or install via conda: `conda install -c conda-forge pyreadstat`.

## Tested environment

Built and verified on Windows with Python 3.14, `pyreadstat` 1.3.5, `pandas` 3.0, `statsmodels`
0.14.6. All five notebooks run end-to-end via `nbconvert`; 15 tests pass. Exact versions are pinned
in `requirements-lock.txt`.

## Data citation

> Pew Research Center. *American Trends Panel Wave 126.* April 10–16, 2023. Dataset downloaded from
> <https://www.pewresearch.org/dataset/american-trends-panel-wave-126/>.

The dataset is © Pew Research Center and is **not** redistributed here. This repository's code is
MIT-licensed (see `LICENSE`); the data is not.

---
*Built with [Claude Code](https://claude.com/claude-code) as an AI-assisted development tool.*
