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

TODO(result): Final test results with 95% confidence intervals, comparison with the targets in the requirements document, and limitations.

