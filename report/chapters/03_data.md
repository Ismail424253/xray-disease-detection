<!-- When to write: end of October 2026, after notebook 01 (EDA) and the split notebook.
     Every number must come from results/eda/eda_summary.json or results/splits/. -->
# Data

## Datasets

TODO: Describe each dataset, its source, licence and role (see data/README.md). Cite [@shih2019rsna], [@liu2020tbx11k], [@jaeger2014twopublic].

## Exploratory Analysis of the RSNA Dataset

The RSNA Pneumonia Detection Challenge training set contains 26,684 chest radiographs drawn from 26,684 unique images, each corresponding to one patient identifier.
The label file comprises 30,227 rows because positive cases carry one row per bounding box annotation.
Images are distributed across three mutually exclusive classes: *Normal* (8,851 images), *No Lung Opacity / Not Normal* (11,821 images), and *Lung Opacity* (6,012 images).
For the purpose of binary classification, *Lung Opacity* is treated as the positive class and the remaining two classes are treated as negative, yielding an overall positive rate of 22.5 %.
The *No Lung Opacity / Not Normal* class is particularly noteworthy: these images contain abnormalities other than lung opacity and therefore cannot be treated as unambiguously healthy controls [@shih2019rsna], which means the model must learn to distinguish them from true positives rather than simply separating abnormal from normal appearances.
This class is therefore expected to be the hardest group for the model and a likely source of false positives. <!-- source: results/eda/eda_summary.json -->

![Class distribution of the RSNA training set. The three-way split shows that *No Lung Opacity / Not Normal* is the largest single class, followed by *Normal* and *Lung Opacity* (positive).](../../results/eda/fig_class_distribution.png)

Among the 6,012 positive images, the total number of bounding box annotations is 9,555.
Most positive images carry either one (2,614 images) or two (3,266 images) annotated opacity regions; three boxes appear in 119 images and four boxes in 13 images, indicating that multi-focal disease is uncommon but present. <!-- source: results/eda/eda_summary.json -->

Radiograph acquisition view is available in the DICOM metadata.
Of the 26,684 images, 14,511 were acquired in the postero-anterior (PA) projection and 12,173 in the antero-posterior (AP) projection.
The positive rate differs markedly between the two views: 38.3 % for AP images versus 9.3 % for PA images. <!-- source: results/eda/eda_summary.json -->
This disparity is clinically plausible — AP projections are typically taken at the bedside for patients who are too ill to stand [CITATION NEEDED] — but it also creates a shortcut learning risk: a model that learns to associate the AP projection with a positive prediction would achieve inflated performance without having learned any genuine radiological features.
To mitigate this risk, we will (i) stratify the train/validation/test split by view position so that the positive rate by view is balanced across splits, (ii) report AUROC, sensitivity and specificity separately for AP and PA subsets in the evaluation, and (iii) inspect Grad-CAM heatmaps from both subsets to verify that attention is directed to the lung parenchyma rather than to projection-specific image characteristics such as the scapular shadow or supine positioning artefacts.

The sex distribution is 15,166 male (M) and 11,518 female (F) images.
The median patient age is 49 years.
All 26,684 images have a resolution of 1024 × 1024 pixels. <!-- source: results/eda/eda_summary.json -->

![Age distribution and view-position breakdown. The left panel shows the patient age histogram clipped at 100 years; the right panel shows the positive rate (%) for AP and PA projections as a bar chart.](../../results/eda/fig_age_and_view.png)

![Representative examples from each class arranged in a 3×3 grid. Top row: three *No Lung Opacity / Not Normal* images; middle row: three *Normal* images; bottom row: three *Lung Opacity* images with radiologist-annotated bounding boxes shown in red.](../../results/eda/fig_examples.png)

## Data Quality Issues

Five records contain age values greater than 100 years, which are clinically implausible and are treated as erroneous metadata entries; these records will be excluded from any age-stratified analysis. <!-- source: results/eda/eda_summary.json -->
No images are present in the label file without a corresponding DICOM file, and no DICOM files are present without a label entry, confirming complete alignment between the image archive and the annotation file. <!-- source: results/eda/eda_summary.json -->

## Train, Validation and Test Splits

TODO: Split ratios, how patient-level separation was ensured, and the fixed random seed.

## Preprocessing

TODO: DICOM decoding, resizing, normalisation, CLAHE experiment.
