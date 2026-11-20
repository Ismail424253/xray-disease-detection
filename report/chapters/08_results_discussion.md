<!-- When to write: May 2027, after the single final run on the test sets. -->

# Results and Discussion

## Development Experiment: Choice of Initial Weights

All numbers in this subsection are from the validation split (4,164 images from 1,743 patients <!-- source: results/baseline/metrics.json -->); the test split was not used.

The table below compares the two initialisations on the validation set. <!-- source: results/baseline/metrics.json -->

| Initialisation | AUROC (95% CI) | AUPRC | AUROC within AP | AUROC within PA | Best epoch | Epochs run | Training time (min) |
|---|---|---|---|---|---|---|---|
| ImageNet | 0.882 (0.867–0.896) | 0.691 | 0.833 | 0.871 | 3 | 6 | 8.3 |
| CheXpert | 0.873 (0.857–0.886) | 0.673 | 0.833 | 0.844 | 12 | 12 | 16.1 |

: Validation-set metrics for both DenseNet-121 initialisations. AUROC confidence intervals are 95% bootstrap intervals (1,000 patient-level resamples). <!-- source: results/baseline/metrics.json -->

The AUROC obtained by using the acquisition view alone as the predictor (AP = 1, PA = 0) was 0.695 (95% CI 0.673–0.714). <!-- source: results/baseline/metrics.json -->
The paired difference CheXpert minus ImageNet was −0.009 (95% CI −0.018 to −0.001), <!-- source: results/baseline/metrics.json --> indicating that ImageNet initialisation produced a slightly higher validation AUROC under these training settings.

![Loss (left) and validation AUROC (right) per epoch for the ImageNet-initialised (blue) and CheXpert-initialised (orange) models. The left panel shows both training loss (solid lines) and validation loss (dashed lines). The ImageNet run's training loss continues to fall after epoch 3, while its validation loss rises, indicating overfitting; early stopping ends the run at epoch 6. The CheXpert run's training loss decreases slowly and its validation loss and AUROC remain nearly flat from epoch 6 onwards.](../../results/baseline/fig_learning_curves.png)

![Receiver operating characteristic curves on the validation set for both initialisations, shown for all 4,164 images (left), the 1,918 AP images only (centre) and the 2,246 PA images only (right). Both curves lie well above the diagonal reference in all three panels. The curves are nearly identical in the AP subset; the gap is wider in the PA subset, where ImageNet initialisation (AUROC 0.871) outperforms CheXpert initialisation (AUROC 0.844).](../../results/baseline/fig_val_roc.png)

Both models clearly exceed the view-only reference AUROC of 0.695. <!-- source: results/baseline/metrics.json -->
Moreover, their AUROC within AP images (0.833 for both <!-- source: results/baseline/metrics.json -->) and within PA images (0.871 and 0.844, respectively <!-- source: results/baseline/metrics.json -->) remain well above 0.5, which shows that neither model relies on the acquisition view alone to discriminate pneumonia findings from negatives.

Under identical training settings, ImageNet initialisation achieved a validation AUROC of 0.882 <!-- source: results/baseline/metrics.json --> compared with 0.873 <!-- source: results/baseline/metrics.json --> for CheXpert initialisation.
The paired bootstrap confidence interval for the difference excludes zero (95% CI −0.018 to −0.001), <!-- source: results/baseline/metrics.json --> so the advantage of ImageNet initialisation is unlikely to be explained by the sampling of the validation set alone.
The difference was most pronounced within PA images: the ImageNet model achieved an AUROC of 0.871 <!-- source: results/baseline/metrics.json --> versus 0.844 <!-- source: results/baseline/metrics.json --> for the CheXpert model.

The learning curves further illustrate the difference in training dynamics.
The ImageNet model reached its best validation AUROC at epoch 3 <!-- source: results/baseline/history.csv --> and was stopped at epoch 6 <!-- source: results/baseline/history.csv --> by early stopping; after epoch 3, the training loss continued to fall while the validation loss increased, a pattern consistent with overfitting.
The CheXpert model improved more gradually: its best validation AUROC was reached at epoch 12, <!-- source: results/baseline/history.csv --> and its validation AUROC changed little after epoch 6. <!-- source: results/baseline/history.csv -->

Several limitations apply to this comparison.
Each initialisation was trained once with a single random seed (42), so the bootstrap confidence interval captures uncertainty from the finite validation set but not variation between training runs.
The shared hyperparameters — learning rate, weight decay, early-stopping patience and augmentation policy — were not tuned separately for each initialisation, so they may be better suited to one than the other.
The result therefore holds for this particular training setup and should not be interpreted as a general conclusion about the relative merit of the two weight sources.

ImageNet initialisation was selected for subsequent experiments because it produced the higher validation AUROC. Because early stopping ended its run after 6 epochs, it also needed about half of the training time of the CheXpert run (8.3 versus 16.1 minutes); <!-- source: results/baseline/metrics.json --> the time per epoch was similar for both runs.

## Development Experiment: Input Resolution

All numbers in this subsection are from the validation split (the same 4,164 images from 1,743 patients <!-- source: results/resolution/metrics.json --> as in the previous subsection); the test split was not used. <!-- source: results/resolution/metrics.json -->
The 224 × 224 model is the ImageNet-initialised model from the previous subsection, not retrained; <!-- source: results/resolution/metrics.json --> the 384 × 384 and 512 × 512 models were trained with identical settings except for the input size and micro-batch size (see the Methods chapter).
All confidence intervals for AUROC differences are paired patient-level bootstrap intervals (1,000 resamples). <!-- source: results/resolution/metrics.json -->

| Input size | AUROC (95% CI) | AUPRC | AUROC within AP | AUROC within PA | Best epoch | Epochs run | Training time (min) |
|---|---|---|---|---|---|---|---|
| 224 × 224 | 0.882 (0.867–0.896) | 0.691 | 0.833 | 0.871 | 3 | 6 | 8.3 |
| 384 × 384 | 0.888 (0.873–0.901) | 0.695 | 0.844 | 0.872 | 3 | 6 | 24.4 |
| 512 × 512 | 0.885 (0.872–0.898) | 0.688 | 0.839 | 0.877 | 3 | 6 | 42.9 |

: Validation-set metrics for three input sizes, all with ImageNet-initialised DenseNet-121. AUROC confidence intervals are 95% bootstrap intervals (1,000 patient-level resamples). The 224 × 224 result is taken from the previous subsection (not retrained). <!-- source: results/resolution/metrics.json -->

The paired AUROC differences were: 384 minus 224 = +0.006 (95% CI 0.000 to +0.013), <!-- source: results/resolution/metrics.json --> 512 minus 224 = +0.003 (95% CI −0.003 to +0.010), <!-- source: results/resolution/metrics.json --> and 512 minus 384 = −0.003 (95% CI −0.008 to +0.002). <!-- source: results/resolution/metrics.json -->

![Validation AUROC by input size for all images, AP images only and PA images only. Each group of three bars shows the three input sizes (224 × 224 in blue, 384 × 384 in orange, 512 × 512 in green). Error bars on the "All" group show 95% bootstrap confidence intervals. The overall AUROC values are 0.882, 0.888 and 0.885; the differences between the three sizes are small in every subset.](../../results/resolution/fig_val_auroc_by_size.png)

![Loss (left) and validation AUROC (right) per epoch for three input sizes: 224 × 224 (blue), 384 × 384 (orange) and 512 × 512 (green). The left panel shows both training loss (solid lines) and validation loss (dashed lines). All three sizes reach their best validation AUROC at epoch 3 and are stopped by early stopping at epoch 6. After epoch 3, the training loss continues to fall while the validation loss no longer decreases consistently, indicating overfitting at every size.](../../results/resolution/fig_learning_curves.png)

The 384 × 384 model reached the highest validation AUROC (0.888). <!-- source: results/resolution/metrics.json -->
Its improvement over 224 × 224 was small (+0.006), <!-- source: results/resolution/metrics.json --> and the lower bound of the confidence interval of the difference is 0.000, <!-- source: results/resolution/metrics.json --> so the improvement is at the limit of what this validation set can resolve.

The 512 × 512 model was not better than either smaller size: both paired confidence intervals include zero. <!-- source: results/resolution/metrics.json -->
It also required the longest training time (42.9 minutes versus 24.4 for 384 × 384 and 8.3 for 224 × 224). <!-- source: results/resolution/metrics.json -->

The largest change between sizes was within AP images (0.833 at 224, 0.844 at 384, 0.839 at 512). <!-- source: results/resolution/metrics.json -->
Because each size was trained once with one seed, this is not interpreted further.

All three sizes reached their best validation AUROC at epoch 3 <!-- source: results/resolution/metrics.json --> and were stopped by early stopping at epoch 6. <!-- source: results/resolution/metrics.json -->
After epoch 3 the training loss kept falling, whereas the validation loss no longer decreased consistently and was higher at epoch 6 than at epoch 3 for all three sizes. <!-- source: results/resolution/history.csv -->
Overfitting therefore occurred at every input size, and reducing it is the aim of the next experiment.

Several limitations apply to this comparison.
Each size was trained once with a single random seed (42), so the bootstrap confidence intervals capture uncertainty from the finite validation set but not variation between training runs.
At 384 × 384 and 512 × 512, the batch-normalisation statistics during training were computed on micro-batches of 32 and 16 images instead of 64, <!-- source: results/resolution/metrics.json --> so the input size was not the only difference between the runs.

The 384 × 384 input size was selected for subsequent experiments.
It produced the highest validation AUROC, required a little over half of the training time of 512 × 512 (24.4 versus 42.9 minutes), <!-- source: results/resolution/metrics.json --> and its final DenseNet-121 feature map is 12 × 12 instead of 7 × 7 at 224 × 224 (the network reduces the input size by a factor of 32), which gives finer Grad-CAM heatmaps for the planned localisation evaluation.

## Development Experiment: Reducing Overfitting

All numbers in this subsection are from the validation split (the same 4,164 images from 1,743 patients <!-- source: results/regularisation/metrics.json --> as in the previous subsections); the test split was not used. <!-- source: results/regularisation/metrics.json -->
The reference is the 384 × 384 ImageNet-initialised model from the previous subsection, not retrained; <!-- source: results/regularisation/metrics.json --> the three new runs each changed one aspect of the reference configuration (see the Methods chapter).
All confidence intervals for AUROC differences are paired patient-level bootstrap intervals (1,000 resamples). <!-- source: results/regularisation/metrics.json -->

| Run | AUROC (95% CI) | Δ AUROC vs reference (95% CI) | AUPRC | AUROC within AP | AUROC within PA | Best epoch | Epochs run |
|---|---|---|---|---|---|---|---|
| Reference (nb 05) | 0.888 (0.873–0.901) | | 0.695 | 0.844 | 0.872 | 3 | 6 |
| Lower learning rate | 0.883 (0.868–0.897) | −0.004 (−0.009 to −0.001) | 0.692 | 0.840 | 0.870 | 3 | 6 |
| Dropout + weight decay | 0.889 (0.875–0.901) | +0.001 (−0.003 to +0.005) | 0.696 | 0.842 | 0.877 | 3 | 6 |
| Stronger augmentation | 0.889 (0.875–0.902) | +0.001 (−0.006 to +0.009) | 0.710 | 0.835 | 0.885 | 5 | 8 |

: Validation-set metrics for the overfitting experiment at 384 × 384. All runs use ImageNet-initialised DenseNet-121. AUROC confidence intervals are 95% bootstrap intervals (1,000 patient-level resamples). The reference is the 384 × 384 model from the previous subsection (not retrained). <!-- source: results/regularisation/metrics.json -->

![Validation AUROC by run for all images, AP images only and PA images only. Each group of four bars shows the four runs (reference in blue, lower learning rate in orange, dropout and weight decay in green, stronger augmentation in purple). Error bars on the "All" group show 95% bootstrap confidence intervals. The overall AUROC values are 0.888, 0.883, 0.889 and 0.889; the differences between runs are small in every subset. Within PA images, stronger augmentation reached the highest value (0.885) and lower learning rate the lowest (0.870). Within AP images, the reference had the highest value (0.844) and stronger augmentation the lowest (0.835).](../../results/regularisation/fig_val_auroc_by_run.png)

![Training loss (left), validation loss (centre) and validation AUROC (right) per epoch for four runs: reference (blue), lower learning rate (orange), dropout and weight decay (green) and stronger augmentation (purple). The training loss decreases in all runs; at epoch 6 it is lowest for the reference run. In the validation-loss panel, all runs reach their lowest validation loss between epochs 3 and 5; the stronger-augmentation run reaches its minimum at epoch 5 (0.338) and then rises sharply to 0.410 at epoch 8. In the validation-AUROC panel, the curves are tightly clustered between about 0.85 and 0.89 and all peak between epochs 3 and 5.](../../results/regularisation/fig_learning_curves.png)

Neither dropout with weight decay nor stronger augmentation improved the validation AUROC compared with the reference: both differences were close to zero (+0.001 <!-- source: results/regularisation/metrics.json --> and +0.001, <!-- source: results/regularisation/metrics.json --> respectively) and their confidence intervals included zero (−0.003 to +0.005 <!-- source: results/regularisation/metrics.json --> and −0.006 to +0.009 <!-- source: results/regularisation/metrics.json -->).

The lower learning rate gave a slightly lower validation AUROC (0.883 <!-- source: results/regularisation/metrics.json --> versus 0.888 <!-- source: results/regularisation/metrics.json --> for the reference); the confidence interval of this difference did not include zero (−0.009 to −0.001). <!-- source: results/regularisation/metrics.json -->

Stronger augmentation moved the best epoch from 3 to 5 <!-- source: results/regularisation/metrics.json --> and reached the lowest validation loss of all runs in this experiment (0.338 at epoch 5). <!-- source: results/regularisation/history.csv -->
After epoch 5, however, its validation loss rose again (0.371 at epoch 6, 0.389 at epoch 7, 0.410 at epoch 8) <!-- source: results/regularisation/history.csv --> while its training loss kept falling (0.279 at epoch 6, 0.249 at epoch 7, 0.202 at epoch 8). <!-- source: results/regularisation/history.csv -->
Stronger augmentation therefore delayed overfitting but did not prevent it.

Stronger augmentation gave the highest AUROC within PA images (0.885) <!-- source: results/regularisation/metrics.json --> and the lowest within AP images (0.835). <!-- source: results/regularisation/metrics.json -->
Because each run used one seed, this is not interpreted further.

Across all models trained so far (notebooks 04, 05 and 06), no configuration exceeded the validation AUROC of the stronger-augmentation run (0.889). <!-- source: results/regularisation/metrics.json -->
The range of the validation AUROC was narrow: from 0.873 <!-- source: results/baseline/metrics.json --> (CheXpert initialisation at 224 × 224, notebook 04) to 0.889 <!-- source: results/regularisation/metrics.json --> (stronger augmentation at 384 × 384, notebook 06).

Several limitations apply to this comparison.
Each run was trained once with a single random seed (42), so the bootstrap confidence intervals capture uncertainty from the finite validation set but not variation between training runs.
Only one setting of each remedy was tested; other learning rates, dropout rates or augmentation policies might yield different results.

Because no change gave a measurable improvement over the reference, the simplest configuration — the 384 × 384 reference model with a learning rate of 1 × 10⁻⁴, <!-- source: results/regularisation/metrics.json --> no dropout <!-- source: results/regularisation/metrics.json --> and standard augmentation <!-- source: results/regularisation/metrics.json --> — was selected for the explainability analysis.
The effect of the random seed on this model will be checked before the final test evaluation.

## Development Experiment: Grad-CAM Localisation on the Validation Set

All numbers in this subsection are from the validation split; the test split was not used. <!-- source: results/gradcam/metrics.json -->

The table below summarises the pointing-game hit rate, IoU at the selected threshold (*t* = 0.3) <!-- source: results/gradcam/metrics.json --> and the fraction of heatmap energy inside the radiologist boxes, together with three references: a random point, the image centre and the training-box prior (see the Explainability chapter for definitions).

| Subset | Images | Pointing game (95% CI) | Random point | Image centre | Training-box prior | IoU at *t* = 0.3 (95% CI) | IoU of prior | Energy in boxes |
|---|---|---|---|---|---|---|---|---|
| All | 934 <!-- source: results/gradcam/metrics.json --> | 0.703 (0.658–0.741) <!-- source: results/gradcam/metrics.json --> | 0.118 <!-- source: results/gradcam/metrics.json --> | 0.107 <!-- source: results/gradcam/metrics.json --> | 0.592 (0.549–0.631) <!-- source: results/gradcam/metrics.json --> | 0.299 (0.280–0.316) <!-- source: results/gradcam/metrics.json --> | 0.298 (0.278–0.316) <!-- source: results/gradcam/metrics.json --> | 0.390 (0.364–0.411) <!-- source: results/gradcam/metrics.json --> |
| AP | 713 <!-- source: results/gradcam/metrics.json --> | 0.746 (0.698–0.787) <!-- source: results/gradcam/metrics.json --> | 0.135 <!-- source: results/gradcam/metrics.json --> | 0.136 <!-- source: results/gradcam/metrics.json --> | 0.617 (0.571–0.659) <!-- source: results/gradcam/metrics.json --> | 0.307 (0.286–0.325) <!-- source: results/gradcam/metrics.json --> | 0.329 (0.307–0.350) <!-- source: results/gradcam/metrics.json --> | 0.412 (0.383–0.437) <!-- source: results/gradcam/metrics.json --> |
| PA | 221 <!-- source: results/gradcam/metrics.json --> | 0.566 (0.496–0.637) <!-- source: results/gradcam/metrics.json --> | 0.065 <!-- source: results/gradcam/metrics.json --> | 0.014 <!-- source: results/gradcam/metrics.json --> | 0.511 (0.430–0.589) <!-- source: results/gradcam/metrics.json --> | 0.275 (0.242–0.308) <!-- source: results/gradcam/metrics.json --> | 0.197 (0.177–0.219) <!-- source: results/gradcam/metrics.json --> | 0.316 (0.280–0.352) <!-- source: results/gradcam/metrics.json --> |
| Found by model | 823 <!-- source: results/gradcam/metrics.json --> | 0.775 (0.735–0.811) <!-- source: results/gradcam/metrics.json --> | 0.127 <!-- source: results/gradcam/metrics.json --> | 0.117 <!-- source: results/gradcam/metrics.json --> | 0.628 (0.583–0.668) <!-- source: results/gradcam/metrics.json --> | 0.327 (0.309–0.344) <!-- source: results/gradcam/metrics.json --> | 0.316 (0.296–0.336) <!-- source: results/gradcam/metrics.json --> | 0.425 (0.401–0.446) <!-- source: results/gradcam/metrics.json --> |
| Missed by model | 111 <!-- source: results/gradcam/metrics.json --> | 0.171 (0.102–0.241) <!-- source: results/gradcam/metrics.json --> | 0.054 <!-- source: results/gradcam/metrics.json --> | 0.036 <!-- source: results/gradcam/metrics.json --> | 0.324 (0.235–0.413) <!-- source: results/gradcam/metrics.json --> | 0.093 (0.064–0.125) <!-- source: results/gradcam/metrics.json --> | 0.159 (0.137–0.183) <!-- source: results/gradcam/metrics.json --> | 0.124 (0.088–0.161) <!-- source: results/gradcam/metrics.json --> |

: Grad-CAM localisation metrics on the 934 validation pneumonia images (365 patients, 1,509 boxes). Confidence intervals are 95% paired patient-level bootstrap intervals (2,000 resamples). "Found by model" and "Missed by model" use the Youden threshold on all validation images (0.234). <!-- source: results/gradcam/metrics.json -->

The pointing-game hit rate for the model (0.703) <!-- source: results/gradcam/metrics.json --> is far above the random point (0.118) <!-- source: results/gradcam/metrics.json --> and the image centre (0.107). <!-- source: results/gradcam/metrics.json -->
The paired difference between the model and the random point is +0.585 (95% CI 0.546 to 0.618); <!-- source: results/gradcam/metrics.json --> the difference versus the image centre is +0.596 (95% CI 0.549 to 0.639). <!-- source: results/gradcam/metrics.json -->
The model also exceeds the training-box prior (0.592) <!-- source: results/gradcam/metrics.json --> by +0.111 (95% CI 0.070 to 0.149); <!-- source: results/gradcam/metrics.json --> the 95% CI excludes zero.
However, a large part of the hit rate is already explained by where bounding boxes tend to appear in the training data: the prior alone achieves a hit rate of 0.592. <!-- source: results/gradcam/metrics.json -->

The mean IoU at the selected threshold (*t* = 0.3) is 0.299 (95% CI 0.280–0.316), <!-- source: results/gradcam/metrics.json --> which is not higher than the training-box prior's IoU of 0.298 (95% CI 0.278–0.316); <!-- source: results/gradcam/metrics.json --> the paired difference is +0.001 (95% CI −0.017 to +0.020). <!-- source: results/gradcam/metrics.json -->
The threshold *t* = 0.3 was chosen to maximise the model's IoU; at its own best threshold (*t* = 0.4) the prior reached 0.308. <!-- source: results/gradcam/metrics.json -->
The 12 × 12 feature-map resolution limits the spatial precision of the thresholded region. The pointing game, which depends only on the location of the hottest pixel, is less affected by this and is therefore used as the main localisation measure.

The fraction of heatmap energy inside the bounding boxes is 0.390 (95% CI 0.364–0.411), <!-- source: results/gradcam/metrics.json --> which is +0.271 (95% CI 0.253 to 0.286) <!-- source: results/gradcam/metrics.json --> above the bounding-box area fraction.

**View position.** AP images (713 images, 254 patients): <!-- source: results/gradcam/metrics.json --> pointing game 0.746 (95% CI 0.698–0.787), <!-- source: results/gradcam/metrics.json --> prior 0.617, <!-- source: results/gradcam/metrics.json --> difference +0.129 (95% CI 0.083 to 0.170); <!-- source: results/gradcam/metrics.json --> the 95% CI excludes zero.
IoU 0.307 <!-- source: results/gradcam/metrics.json --> versus prior 0.329, <!-- source: results/gradcam/metrics.json --> difference −0.022 (95% CI −0.042 to −0.002). <!-- source: results/gradcam/metrics.json -->
PA images (221 images, 174 patients): <!-- source: results/gradcam/metrics.json --> pointing game 0.566 (95% CI 0.496–0.637), <!-- source: results/gradcam/metrics.json --> prior 0.511, <!-- source: results/gradcam/metrics.json --> difference +0.054 (95% CI −0.025 to +0.134); <!-- source: results/gradcam/metrics.json --> the 95% CI includes zero.
IoU 0.275 <!-- source: results/gradcam/metrics.json --> versus prior 0.197, <!-- source: results/gradcam/metrics.json --> difference +0.077 (95% CI 0.048 to 0.105). <!-- source: results/gradcam/metrics.json -->
Bounding boxes cover a larger share of AP images than PA images (expected random hit rate 0.135 versus 0.065), <!-- source: results/gradcam/metrics.json --> so hit rates are not directly comparable between the two views.

**Correct and missed predictions.** Among the 823 images <!-- source: results/gradcam/metrics.json --> where the model's predicted probability exceeded the Youden threshold, the pointing-game hit rate was 0.775 (95% CI 0.735–0.811). <!-- source: results/gradcam/metrics.json -->
Among the 111 images <!-- source: results/gradcam/metrics.json --> the model missed, it was 0.171 (95% CI 0.102–0.241), <!-- source: results/gradcam/metrics.json --> which is lower than the training-box prior for that subset (0.324); <!-- source: results/gradcam/metrics.json --> the difference is −0.153 (95% CI −0.263 to −0.040). <!-- source: results/gradcam/metrics.json -->
Three heatmaps were empty (all positive values zero); all three belonged to images the model did not classify as pneumonia. <!-- source: results/gradcam/per_image.csv -->

![Pointing-game hit rate for Grad-CAM, the image centre, the training-box prior and the random point, for all, AP and PA validation pneumonia images. Error bars show 95% bootstrap confidence intervals.](../../results/gradcam/fig_pointing_game.png)

![Mean IoU with the radiologist boxes against the threshold (fraction of each map's maximum) for Grad-CAM and the training-box prior. The dotted line marks the selected threshold *t* = 0.3.](../../results/gradcam/fig_iou_by_threshold.png)

![Grad-CAM overlays with radiologist boxes (white) and the hottest pixel (×). Top row: the four pointing-game hits with the highest predicted probability. Bottom row: the four pointing-game misses with the highest predicted probability. "Hit" and "Miss" refer to the pointing game, not to the classification. The examples are not randomly selected.](../../results/gradcam/fig_examples.png)

Several limitations apply.
This is a single model trained with a single random seed (42); the bootstrap confidence intervals capture uncertainty from the finite validation set but not variation between training runs.
The IoU threshold (*t* = 0.3) was selected to maximise the model's mean IoU on these same validation images, so the IoU comparison at this threshold slightly favours the model over the prior.
The 12 × 12 feature-map resolution restricts the IoU that any threshold can achieve.
All numbers are from the validation set; the threshold is now frozen and the test-set evaluation will follow after the final model is fixed.

## Development Experiment: Last Checks Before the Test Set

All numbers in this subsection are from the validation split (4,164 images from 1,743 patients <!-- source: results/pretest/metrics.json -->); the test split was not used. <!-- source: results/pretest/metrics.json -->
Confidence intervals are 95% paired patient-level bootstrap intervals (2,000 resamples). <!-- source: results/pretest/metrics.json -->

| Run | AUROC (95% CI) | View-stratified AUROC (95% CI) | AUROC within AP | AUROC within PA | Δ AUROC vs reference (95% CI) | Best epoch |
|---|---|---|---|---|---|---|
| Reference (seed 42) | 0.888 (0.873–0.901) <!-- source: results/pretest/metrics.json --> | 0.859 (0.842–0.876) <!-- source: results/pretest/metrics.json --> | 0.844 <!-- source: results/pretest/metrics.json --> | 0.872 <!-- source: results/pretest/metrics.json --> | | 3 <!-- source: results/pretest/metrics.json --> |
| CLAHE | 0.885 (0.870–0.898) <!-- source: results/pretest/metrics.json --> | 0.857 (0.840–0.874) <!-- source: results/pretest/metrics.json --> | 0.834 <!-- source: results/pretest/metrics.json --> | 0.876 <!-- source: results/pretest/metrics.json --> | −0.003 (−0.008 to +0.001) <!-- source: results/pretest/metrics.json --> | 3 <!-- source: results/pretest/metrics.json --> |
| Weighted loss | 0.887 (0.873–0.901) <!-- source: results/pretest/metrics.json --> | 0.861 (0.845–0.878) <!-- source: results/pretest/metrics.json --> | 0.837 <!-- source: results/pretest/metrics.json --> | 0.882 <!-- source: results/pretest/metrics.json --> | −0.000 (−0.007 to +0.006) <!-- source: results/pretest/metrics.json --> | 5 <!-- source: results/pretest/metrics.json --> |
| Seed 43 | 0.883 (0.867–0.896) <!-- source: results/pretest/metrics.json --> | 0.856 (0.839–0.872) <!-- source: results/pretest/metrics.json --> | 0.834 <!-- source: results/pretest/metrics.json --> | 0.875 <!-- source: results/pretest/metrics.json --> | −0.005 (−0.013 to +0.002) <!-- source: results/pretest/metrics.json --> | 4 <!-- source: results/pretest/metrics.json --> |
| Seed 44 | 0.884 (0.869–0.897) <!-- source: results/pretest/metrics.json --> | 0.852 (0.833–0.869) <!-- source: results/pretest/metrics.json --> | 0.840 <!-- source: results/pretest/metrics.json --> | 0.862 <!-- source: results/pretest/metrics.json --> | −0.004 (−0.011 to +0.002) <!-- source: results/pretest/metrics.json --> | 4 <!-- source: results/pretest/metrics.json --> |
| Mean of three seeds | 0.893 (0.878–0.905) <!-- source: results/pretest/metrics.json --> | 0.868 (0.852–0.884) <!-- source: results/pretest/metrics.json --> | 0.849 <!-- source: results/pretest/metrics.json --> | 0.885 <!-- source: results/pretest/metrics.json --> | +0.005 (+0.001 to +0.009) <!-- source: results/pretest/metrics.json --> | |

: Validation-set metrics for the pre-test checks at 384 × 384. The reference is the notebook 05 model (not retrained). AUROC confidence intervals are 95% paired patient-level bootstrap intervals (2,000 resamples). <!-- source: results/pretest/metrics.json -->

**CLAHE.** CLAHE (clip limit 2.0, 8 × 8 tiles) <!-- source: results/pretest/metrics.json --> was applied to training and validation images before augmentation. The validation AUROC was 0.885 <!-- source: results/pretest/metrics.json --> (difference −0.003, 95% CI −0.008 to +0.001 <!-- source: results/pretest/metrics.json -->). The 95% CI includes zero, so CLAHE was not adopted.

**Weighted loss.** The class-weighted loss with positive weight 3.44 <!-- source: results/pretest/metrics.json --> achieved a validation AUROC of 0.887 <!-- source: results/pretest/metrics.json --> (difference −0.000, 95% CI −0.007 to +0.006 <!-- source: results/pretest/metrics.json -->). The 95% CI includes zero, so the weighted loss was not adopted. The weighted loss raised the mean predicted probability on the validation images from 0.25 to 0.33 <!-- source: results/pretest/val_predictions.csv -->, which changes the scale of the probabilities but not their ranking; its unweighted validation loss is therefore not comparable with the other runs.

**Seed variation.** The validation AUROC of the three seeds was 0.888 <!-- source: results/pretest/metrics.json --> (seed 42), 0.883 <!-- source: results/pretest/metrics.json --> (seed 43) and 0.884 <!-- source: results/pretest/metrics.json --> (seed 44). The spread was 0.005 <!-- source: results/pretest/metrics.json --> (standard deviation 0.003 <!-- source: results/pretest/metrics.json -->), below the 0.02 limit <!-- source: results/pretest/metrics.json --> defined in the decision rules, so the single-model reference was kept. Seed 42 had the highest validation AUROC of the three seeds. Because the reference configuration was selected as the best of several runs on the same validation split, its validation AUROC is likely slightly optimistic; the mean AUROC over the three seeds is 0.885 <!-- source: results/pretest/metrics.json -->.

**Mean probability of the three seed models.** The AUROC of the mean probability was 0.893 <!-- source: results/pretest/metrics.json --> (difference +0.005, 95% CI +0.001 to +0.009 <!-- source: results/pretest/metrics.json -->). The 95% CI of this difference excludes zero. By the rule fixed before the run, the mean probability is not used because the seed spread is below 0.02; this result is reported for information only.

All runs reached their best validation AUROC between epochs 3 and 5, <!-- source: results/pretest/metrics.json --> and in every run the validation loss in the last epochs was higher than at the best epoch. <!-- source: results/pretest/history.csv -->

The view-stratified AUROC of the reference model was 0.859 (95% CI 0.842–0.876). <!-- source: results/pretest/metrics.json -->

![Validation AUROC (all images, view-stratified, AP only, PA only) for the reference, the CLAHE and weighted-loss runs, seeds 43 and 44, and the mean of the three seeds. Error bars show 95% bootstrap confidence intervals for all images and view-stratified AUROC.](../../results/pretest/fig_val_auroc_by_run.png)

![Training loss, unweighted validation loss and validation AUROC per epoch for each run. All runs reached their best validation AUROC between epochs 3 and 5; in every run the validation loss in the last epochs was higher than at the best epoch, while the training loss kept decreasing.](../../results/pretest/fig_learning_curves.png)

![One validation image as stored (384 × 384, left) and after CLAHE processing (right).](../../results/pretest/fig_clahe_example.png)

**Final model for the test set:** the notebook 05 model (384 × 384, ImageNet initialisation, seed 42).

TODO(result): Final test results with 95% confidence intervals, comparison with the targets in the requirements document, and limitations.
