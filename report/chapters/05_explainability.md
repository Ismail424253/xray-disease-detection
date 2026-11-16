<!-- When to write: January 2027. -->
# Explainability with Grad-CAM

## Heatmap Generation

Grad-CAM [@selvaraju2017gradcam] was applied to the 384 × 384 reference model (the ImageNet-initialised DenseNet-121 selected in the previous chapter).
The target layer was the ReLU output of the last DenseNet-121 feature block, the same layer whose activations the classifier's global average pooling averages. <!-- source: results/gradcam/metrics.json -->
The resulting activation map has a spatial resolution of 12 × 12 <!-- source: results/gradcam/metrics.json --> and was upsampled bilinearly to 384 × 384 to match the input image. <!-- source: results/gradcam/metrics.json -->

Because the classifier consists of global average pooling followed by a single linear layer, Grad-CAM is mathematically identical to class activation mapping (CAM) [@zhou2016learning] up to a constant factor.
This equivalence was verified numerically: the maximum relative difference between the Grad-CAM map and the CAM map was 1.67 × 10⁻⁷. <!-- source: results/gradcam/metrics.json -->

Before computing heatmaps, the model weights were reloaded and all validation images were predicted again.
The largest absolute difference from the stored notebook 05 probabilities was 0.00036, <!-- source: results/gradcam/metrics.json --> and the recomputed validation AUROC was 0.888, <!-- source: results/gradcam/metrics.json --> equal to the value obtained in notebook 05.

## Explainability Evaluation

The evaluation set comprised all validation images with a pneumonia finding: 934 images <!-- source: results/gradcam/metrics.json --> from 365 patients <!-- source: results/gradcam/metrics.json --> with 1,509 radiologist-drawn bounding boxes. <!-- source: results/gradcam/metrics.json -->
Bounding boxes were rescaled to 384 × 384. <!-- source: results/gradcam/metrics.json -->

**Pointing game** [@zhang2018topdown]: a hit is recorded if the hottest pixel of the heatmap lies inside any bounding box of the image. <!-- source: results/gradcam/metrics.json -->

**IoU (intersection over union):** the heatmap is thresholded at *t* times its maximum value to produce a binary mask, and the IoU of this mask with the union of all bounding boxes is computed.
The threshold *t* was searched from 0.1 to 0.9; the value that maximised the mean IoU on the validation images (*t* = 0.3) <!-- source: results/gradcam/metrics.json --> was selected and frozen for the test set. <!-- source: results/gradcam/metrics.json -->

**Energy inside boxes:** the share of the total positive heatmap value that falls inside the bounding boxes. <!-- source: results/gradcam/metrics.json -->

Three references were used. (a) A random point, whose expected hit rate equals the fraction of the image covered by bounding boxes and is computed exactly (not sampled). <!-- source: results/gradcam/metrics.json --> (b) The image centre used as the hottest pixel. <!-- source: results/gradcam/metrics.json --> (c) A training-box prior: the average bounding-box mask of all training images, used as if it were a heatmap with the same pointing-game and IoU rules and the same IoU threshold. <!-- source: results/gradcam/metrics.json -->

Heatmaps with no positive value were counted as misses with zero energy. <!-- source: results/gradcam/metrics.json -->
Three such empty heatmaps were observed; all three belonged to images the model did not classify as pneumonia. <!-- source: results/gradcam/metrics.json -->

Results were also split by acquisition view (AP, PA) and by whether the model's prediction exceeded the Youden threshold on all validation images (0.234). <!-- source: results/gradcam/metrics.json -->
95% confidence intervals were computed by paired patient-level bootstrap with 2,000 resamples. <!-- source: results/gradcam/metrics.json -->

The full procedure is implemented in `notebooks/07_rsna_gradcam_validation.ipynb`.

## Error Analysis

TODO(result): Typical false positives and false negatives, and where the model looked.
