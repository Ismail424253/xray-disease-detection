<!-- When to write: end of October 2026, after notebook 01 (EDA) and the split notebook.
     Every number must come from results/eda/eda_summary.json or results/splits/. -->
# Data

## Datasets

TODO: Describe each dataset, its source, licence and role (see data/README.md). Cite [@shih2019rsna], [@liu2020tbx11k], [@jaeger2014twopublic].

## Exploratory Analysis of the RSNA Dataset

The RSNA Pneumonia Detection Challenge training set contains 26,684 chest radiographs, each assigned a unique identifier stored in the field named `patientId`; despite its name, this field identifies an individual image rather than a patient (see the Train, Validation and Test Splits subsection).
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

Although the RSNA Pneumonia Detection Challenge assigns each radiograph a field named `patientId`, this identifier designates an individual image rather than a unique patient.
The images originate from the NIH ChestX-ray14 dataset [@wang2017chestxray], in which a single patient may have been imaged on multiple occasions and therefore contribute several radiographs.

RSNA published a mapping file that links each challenge image to its original filename in the NIH dataset [@rsna2018challenge].
The first eight characters of an NIH image filename encode the patient number, and all 26,684 images in the challenge set were successfully matched to an NIH patient identifier. <!-- source: results/splits/split_summary.json -->

This matching revealed that the dataset contains 11,452 distinct patients. <!-- source: results/splits/split_summary.json -->
Of these, 4,355 patients contributed more than one image, together accounting for 19,587 images — approximately 73.4 % of the full dataset — and the most prolific single patient contributed 65 images. <!-- source: results/splits/split_summary.json -->
A random image-level split would therefore place images from the same patient in both the training and test sets, allowing the model to exploit patient-specific appearance cues during evaluation and producing an artificially optimistic estimate of generalisation performance.

To prevent this form of data leakage, we performed a patient-level stratified split using `StratifiedGroupKFold` from scikit-learn [@pedregosa2011scikit] with 20 folds and a fixed random seed of 42.
Groups were defined by the NIH patient identifier, and the stratification key was the joint combination of binary label (positive / negative) and acquisition view (AP / PA), so that the pneumonia prevalence and view distribution are kept consistent across all three subsets.
Folds 0–2 were assigned to the test set, folds 3–5 to the validation set, and folds 6–19 to the training set.

The resulting split is summarised in the table below. <!-- source: results/splits/split_summary.json -->

| Set        | Images | Patients | Share  | Positive rate | AP share |
|------------|-------:|---------:|-------:|--------------:|---------:|
| Train      | 18,322 |    7,979 | 68.7 % |        22.5 % |   44.9 % |
| Validation |  4,164 |    1,743 | 15.6 % |        22.4 % |   46.1 % |
| Test       |  4,198 |    1,730 | 15.7 % |        22.7 % |   48.4 % |

: Size, patient count, positive rate and AP share of each split. <!-- source: results/splits/split_summary.json -->

The table below further breaks down the positive rate by acquisition view and split. <!-- source: results/splits/split_summary.json -->

| Set        | AP positive rate | PA positive rate |
|------------|-----------------:|-----------------:|
| Train      |           38.7 % |            9.3 % |
| Validation |           37.2 % |            9.8 % |
| Test       |           37.8 % |            8.5 % |

: Positive rate by acquisition view (AP / PA) for each split. <!-- source: results/splits/split_summary.json -->

We note that the AP share in the test set (48.4 %) is somewhat higher than in the training set (44.9 %). <!-- source: results/splits/split_summary.json -->
This imbalance is an inherent consequence of the patient-level grouping constraint: patients who contributed many images cannot be split across subsets, so the random fold boundaries cannot guarantee a perfectly uniform view distribution across all three sets.
Because this disparity cannot be fully resolved without relaxing the no-leakage requirement, all evaluation metrics will be reported separately for AP and PA subsets in addition to the overall figures.

The test set was fixed before any modelling was performed and will be used exactly once for the final evaluation.
All model selection, hyperparameter tuning, and decision-threshold optimisation will be carried out on the validation set only.

## Preprocessing

All 26,684 <!-- source: results/preprocessing/preprocessing_summary.json --> DICOM files were decoded with pydicom.
Each pixel array was inspected for photometric interpretation and bit depth: images stored as MONOCHROME1 would have been intensity-inverted, and images not stored as 8-bit unsigned integers would have been rescaled; in practice, every image in the dataset was already MONOCHROME2 and uint8, so neither correction was applied. <!-- source: results/preprocessing/preprocessing_summary.json -->
Each image was then resized from 1024 × 1024 to 512 × 512 using OpenCV with the INTER\_AREA interpolation method, which is well suited to downsampling.

The resulting arrays were written as a single uint8 NumPy memory-mapped file of 7.0 GB, <!-- source: results/preprocessing/preprocessing_summary.json --> with row *i* of the array corresponding to row *i* of the image index table.
Storing all images in this format avoids repeated DICOM decoding at training time.
The 9,555 <!-- source: results/preprocessing/preprocessing_summary.json --> radiologist bounding boxes were rescaled proportionally to the 512 × 512 coordinate space.

Two sanity checks were applied: no stored image was completely black, and 20 randomly chosen images, when converted again from their original DICOM files, were byte-for-byte identical to the stored arrays (0 mismatches). <!-- source: results/preprocessing/preprocessing_summary.json -->
In addition, a visual comparison of original and resized images confirmed that the rescaled bounding boxes remain aligned with the image content (see figure below).
The full procedure is implemented in `notebooks/03_rsna_preprocess_512.ipynb`.

![Three randomly selected training images that each carry at least one bounding box, shown before resizing (left, 1024 × 1024) and after resizing (right, 512 × 512) with the boxes drawn at each resolution. The purpose of this figure is to confirm that the bounding boxes remain correctly aligned after the coordinate rescaling step.](../../results/preprocessing/fig_box_check.png)

Intensity normalisation, contrast enhancement and data augmentation will be applied at training time and will be described in the Methods chapter.
TODO(result): CLAHE experiment — compare training with and without CLAHE pre-processing on the validation AUROC.
