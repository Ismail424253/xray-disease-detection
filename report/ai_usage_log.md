# Generative AI Usage Log

One line per use. Required for honest disclosure to TÜBİTAK and the department.

| Date | Tool | Section / file | What the tool did | Reviewed and edited by |
|---|---|---|---|---|
| 2026-09-30 | Claude | Requirements specification | Drafted the document structure and content from the team's decisions | TODO |
| 2026-10-08 | Claude | Repository starter kit, report skeleton, notebook 01 | Created folder structure, rules files, chapter skeletons and the EDA notebook | TODO |
| 2026-10-08 | Antigravity (Claude Sonnet 4.6) | report/chapters/03_data.md — §Exploratory Analysis of the RSNA Dataset, §Data Quality Issues | Drafted both subsections using numbers from results/eda/eda_summary.json only; figure captions corrected in a follow-up request | Muhammed İsmail Ketenci |
| 2026-10-11 | Claude | notebooks/02_rsna_patient_split.ipynb | Wrote the patient-level split notebook (NIH patient mapping, StratifiedGroupKFold); the team ran it on Kaggle and checked the outputs | Muhammed İsmail Ketenci |
| 2026-10-11 | Antigravity (Claude Sonnet 4.6) | report/chapters/03_data.md — §Train, Validation and Test Splits; report/references.bib | Drafted the splits subsection using numbers from results/splits/split_summary.json only; corrected the patientId sentence in §Exploratory Analysis; added rsna2018challenge and pedregosa2011scikit to references.bib | Muhammed İsmail Ketenci |
| 2026-10-12 | Claude | notebooks/03_rsna_preprocess_512.ipynb | Wrote the preprocessing notebook (DICOM to 512 x 512, single NumPy file, box rescaling, checks); the team ran it on Kaggle and checked the outputs | Muhammed İsmail Ketenci |
| 2026-10-12 | Antigravity (Claude Sonnet 4.6) | report/chapters/03_data.md — §Preprocessing | Drafted the Preprocessing subsection using numbers from results/preprocessing/preprocessing_summary.json only; figure caption describes resizing check only, no anatomy | Muhammed İsmail Ketenci |
| 2026-10-13 | Claude | notebooks/04_rsna_baseline_densenet121.ipynb | Wrote the baseline training notebook (DenseNet-121, ImageNet vs CheXpert initialisation, patient-level bootstrap); the team ran it on Kaggle and checked the outputs | Muhammed İsmail Ketenci |
| 2026-10-13 | Antigravity (Claude Sonnet 4.6) | report/chapters/04_methods.md — §Model Architectures, §Training Setup, §Evaluation Metrics; report/chapters/08_results_discussion.md — §Development Experiment; report/references.bib | Drafted the subsections from results/baseline/metrics.json and history.csv only; bibliography entries supplied by the user | Muhammed İsmail Ketenci |
| 2026-10-19 | Claude | notebooks/05_rsna_resolution_imagenet.ipynb | Wrote the input-resolution notebook (384 and 512 training with gradient accumulation, paired bootstrap against the notebook 04 predictions); the team ran it on Kaggle and checked the outputs | Muhammed İsmail Ketenci |
| 2026-10-19 | Antigravity (Claude Opus 4.6) | report/chapters/04_methods.md — §Training Setup; report/chapters/08_results_discussion.md — §Development Experiment: Input Resolution | Drafted the text from results/resolution/metrics.json and history.csv only | Muhammed İsmail Ketenci |
| 2026-10-21 | Claude | notebooks/06_rsna_regularisation_384.ipynb | Wrote the overfitting notebook (three variants at 384 × 384, paired bootstrap against the notebook 05 predictions); the team ran it on Kaggle and checked the outputs | Muhammed İsmail Ketenci |
| 2026-10-22 | Antigravity (Claude Opus 4.6) | report/chapters/04_methods.md — §Training Setup; report/chapters/08_results_discussion.md — §Development Experiment: Reducing Overfitting | Drafted the text from results/regularisation/metrics.json and history.csv only | Muhammed İsmail Ketenci |
