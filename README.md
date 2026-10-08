# Disease Detection from Chest X-Rays Using Deep Learning

Graduation project, Department of Computer Engineering, Konya Food and Agriculture University.

Team: Muhammed İsmail Ketenci, Eray Kırcal, Furkan Özyücel, Kayra Meral.

## Goal

Detect pneumonia (primary) and tuberculosis (secondary) findings on frontal chest X-rays, explain each prediction with a Grad-CAM heatmap, and measure how well the heatmaps match radiologist annotations. The system is an academic decision-support prototype, not a diagnostic tool.

## Repository layout

| Folder | Contents |
|---|---|
| `notebooks/` | Notebooks that run on Kaggle, numbered in the order they are used |
| `src/` | Reusable Python modules |
| `results/` | Experiment log (`experiments.csv`) and small result files used in the report |
| `data/` | Split files only; image data is never committed |
| `docs/` | Experiment journal and meeting notes |
| `report/` | Graduation report chapters in Markdown |
| `tubitak/` | TÜBİTAK 2209-A proposal draft (Turkish) |

## How we work

1. Code is written and reviewed in this repository.
2. Notebooks are imported into Kaggle and run there, because the datasets and the GPU are on Kaggle.
3. Small outputs (figures, JSON summaries) are downloaded from Kaggle and committed under `results/`.
4. Every experiment is logged with `src/experiment_log.py`, and every number in the report comes from `results/`.

## Running the first notebook

1. On Kaggle, open the RSNA Pneumonia Detection Challenge, accept the rules, then go to **Code → New Notebook**.
2. In the notebook, choose **File → Import Notebook** and upload `notebooks/01_rsna_eda.ipynb`.
3. Keep the accelerator set to **None** (CPU). This notebook does not need a GPU.
4. Run all cells, then download `/kaggle/working/eda/` from the **Output** panel and copy it to `results/eda/`.

## Building the report

```bash
pip install pandas   # only needed for helper scripts
python report/build_report.py   # requires Pandoc: https://pandoc.org/installing.html
```

The Word file is written to `report/build/report.docx`.
