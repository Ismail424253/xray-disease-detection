<!-- When to write: end of October 2026, after notebook 01 (EDA) and the split notebook.
     Every number must come from results/eda/eda_summary.json or results/splits/. -->
# Data

## Datasets

TODO: Describe each dataset, its source, licence and role (see data/README.md). Cite [@shih2019rsna], [@liu2020tbx11k], [@jaeger2014twopublic].

## Exploratory Analysis of the RSNA Dataset

TODO(result): Number of images, class distribution, positive rate, boxes per positive image.
<!-- source: results/eda/eda_summary.json -->

TODO(result): View position (AP/PA) and positive rate by view; discuss the risk of shortcut learning.

![Image classes in the RSNA training set](../../results/eda/fig_class_distribution.png)

## Data Quality Issues

TODO: Implausible ages, missing files, label noise, and how each was handled.

## Train, Validation and Test Splits

TODO: Split ratios, how patient-level separation was ensured, and the fixed random seed.

## Preprocessing

TODO: DICOM decoding, resizing, normalisation, CLAHE experiment.
