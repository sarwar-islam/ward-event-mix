# Same endpoint, different events

Code and aggregate results for the paper "Same endpoint, different events: outcome-mix standardised evaluation of ward deterioration models in two hospitals".

Author: Sarwar Islam, Department of Information and Communication Technology, Comilla University, Bangladesh. Archived version 1.0.0: https://doi.org/10.5281/zenodo.25566686. [Paper link to be added.]

**This repository contains no patient-level data.** The models are test cases for a study of evaluation methods and are not for clinical use.

## Contents

| Path | What it holds |
| --- | --- |
| `notebooks/01_main_analysis.ipynb` | Cohorts, features, models, RQ1 to RQ3 and sensitivity analyses |
| `notebooks/02_posthoc_measurement_pattern.ipynb` | Post-hoc analysis, added after the main results were seen |
| `notebooks/03_patient_characteristics.ipynb` | Patient characteristics (Table 2) |
| `run.py` | Runs a notebook without Jupyter |
| `make_figures.py` | Draws Figures 1 and 2 from `results/` |
| `results/` | Aggregate tables from the runs reported in the paper |
| `protocol/` | Protocol and notebook as frozen before modelling, their checksums, and later changes |
| `test/make_test_data.py` | Makes artificial data with the same file layout, for testing |

## Data

Both datasets are on PhysioNet and need credentialed access, the required training and a signed data use agreement:

- Hospital Clinic Barcelona Ward Deterioration Dataset v1.0, https://doi.org/10.13026/34wm-z966
- MIMIC-IV v3.1, https://doi.org/10.13026/kpb9-mt58

Files used, as `.csv` or `.csv.gz`. They are found by name in any subfolder of the input folder.

| Dataset | Files |
| --- | --- |
| Barcelona | `ward_stays`, `demographic`, `vitals`, `labs`, `laboratory_dic`, `vitals_values_dic`, `ou_med_ref_dic` |
| MIMIC-IV (`hosp`) | `admissions`, `transfers`, `patients`, `labevents`; `poe` and `poe_detail` for care-limit orders |

Follow the data use agreements. Do not share the data, and do not print or save patient rows.

## Run

```
pip install -r requirements.txt
python run.py notebooks/01_main_analysis.ipynb --input DATA_FOLDER --output out
python run.py notebooks/02_posthoc_measurement_pattern.ipynb --input DATA_FOLDER --output out_posthoc
python run.py notebooks/03_patient_characteristics.ipynb --input DATA_FOLDER --output out_table1
```

The reported runs took 79 minutes (main) and 13 minutes (post-hoc) on Kaggle without a GPU, using Python 3.13.18, pandas 2.3.3, numpy 2.1.3 and LightGBM 4.6.0. The scikit-learn and matplotlib versions were not recorded. The random seed is 20261220. Other package versions may change the last digits.

## Test without the real data

```
python test/make_test_data.py test/data 2500 3500
python run.py notebooks/01_main_analysis.ipynb --input test/data --output test/out --quick
```

The numbers from this test mean nothing clinically.

## Privacy rules in the code

- Only aggregate tables are written, and tables with patient or stay identifiers are refused.
- Counts from 1 to 9 are shown as `<10`.

## Use of artificial intelligence

An AI assistant (Claude, Anthropic) wrote and tested this code. The Methods section of the paper describes its full role.

## Licence

MIT, see `LICENSE`. The licence covers the code only. The datasets keep their own licences.
