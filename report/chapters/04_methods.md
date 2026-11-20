<!-- When to write: November–December 2026, as experiments finish. -->

# Methods

## Model Architectures

The baseline experiment uses DenseNet-121 [@huang2017densely] as the backbone.
The convolutional part of a pretrained network is retained; a ReLU activation, global average pooling and a new linear layer with a single output (the pneumonia logit) are appended.
Both runs described below share this architecture exactly; only the initial weights differ.

**Initialisation 1 — ImageNet.**
The network is initialised with the torchvision `IMAGENET1K_V1` weights [@deng2009imagenet].
Because the weights expect three-channel input, each single-channel radiograph is copied to three channels and normalised with the ImageNet channel mean and standard deviation.

**Initialisation 2 — CheXpert.**
The network is initialised with the TorchXRayVision weights `densenet121-res224-chex` [@cohen2022torchxrayvision], pretrained on CheXpert [@irvin2019chexpert].
The library expects a single input channel with intensities scaled to \[−1024, 1024\], and this convention is followed here.

TorchXRayVision weights trained on NIH ChestX-ray14 or on the RSNA Pneumonia Detection Challenge data (weight keys `densenet121-res224-all`, `densenet121-res224-nih` and `densenet121-res224-rsna`) were deliberately excluded.
The RSNA images are a subset of NIH ChestX-ray14 [@rsna2018challenge], so those weights have already been exposed to images that appear in our test split; using them would constitute a form of data leakage.

## Training Setup

Images were loaded from the stored 512 × 512 arrays and resized to 224 × 224 at training time using area interpolation, matching the input resolution expected by the CheXpert weights.
The same input size was used for both initialisations so that the comparison is fair.
Only training and validation images were read; the test images were not accessed at any point during this experiment. <!-- source: results/baseline/metrics.json -->

The loss function was binary cross-entropy with logits without class weighting.
The optimiser was AdamW [@loshchilov2019decoupled] with a learning rate of 1 × 10⁻⁴, <!-- source: results/baseline/metrics.json -->
weight decay of 1 × 10⁻⁵ <!-- source: results/baseline/metrics.json --> and a batch size of 64. <!-- source: results/baseline/metrics.json -->
The learning-rate schedule followed the one-cycle policy with a 10% linear warm-up phase and cosine decay [@smith2019superconvergence]. <!-- source: results/baseline/metrics.json -->

Training ran for at most 12 epochs. <!-- source: results/baseline/metrics.json -->
Early stopping halted training when the validation AUROC did not improve for 3 consecutive epochs; <!-- source: results/baseline/metrics.json -->
the weights of the epoch with the highest validation AUROC were restored for evaluation.

The following augmentations were applied to training images only: random rotation of up to ±10°, random scaling between 0.9 and 1.1, random translation of up to 5% of the image width, random brightness change of up to ±0.05 and a random contrast factor between 0.9 and 1.1 (intensities in \[0, 1\]). <!-- source: results/baseline/metrics.json -->
Horizontal and vertical flipping were not used, because a mirrored chest radiograph is anatomically unrealistic.

Training used automatic mixed precision with a fixed random seed of 42 on a single NVIDIA Tesla T4 GPU on Kaggle. <!-- source: results/baseline/metrics.json -->
Library versions: PyTorch 2.11.0+cu128, torchvision 0.26.0+cu128, TorchXRayVision 1.5.5. <!-- source: results/baseline/metrics.json -->
For the input-resolution experiment, the stored 512 × 512 images were also used at 384 × 384 (resized with area interpolation) and at their full 512 × 512 size, with ImageNet initialisation and all other settings unchanged. <!-- source: results/resolution/metrics.json -->
Because a batch of 64 large images does not fit into GPU memory, the images were processed in micro-batches of 32 (at 384 × 384) <!-- source: results/resolution/metrics.json --> or 16 (at 512 × 512) <!-- source: results/resolution/metrics.json --> and the gradients were accumulated so that each weight update still used 64 images. <!-- source: results/resolution/metrics.json -->

For the overfitting experiment, three variants of the 384 × 384 ImageNet-initialised model were trained, each changing one aspect of the reference run: (a) learning rate 3 × 10⁻⁵ instead of 1 × 10⁻⁴; <!-- source: results/regularisation/metrics.json --> (b) dropout with probability 0.5 <!-- source: results/regularisation/metrics.json --> before the output layer together with weight decay 1 × 10⁻² instead of 1 × 10⁻⁵; <!-- source: results/regularisation/metrics.json --> (c) stronger augmentation with rotation of up to ±15°, scaling between 0.85 and 1.15, translation of up to 10% of the image width, brightness change of up to ±0.1 and contrast factor between 0.8 and 1.2, still without flipping. <!-- source: results/regularisation/metrics.json -->
All other settings were unchanged. <!-- source: results/regularisation/metrics.json -->

Before the test split was used, three questions were checked on the validation split with `notebooks/08_rsna_pretest_checks_384.ipynb`, each changing one aspect of the 384 × 384 reference model: (a) contrast-limited adaptive histogram equalisation (CLAHE) with clip limit 2.0 <!-- source: results/pretest/metrics.json --> and 8 × 8 tiles <!-- source: results/pretest/metrics.json --> applied to training and validation images before augmentation; (b) a class-weighted loss with positive weight 3.44 <!-- source: results/pretest/metrics.json --> (the ratio of negatives to positives in the training split); (c) retraining the reference configuration with seeds 43 <!-- source: results/pretest/metrics.json --> and 44 <!-- source: results/pretest/metrics.json -->. The decision rules were written and committed before the run (commit 61951a7): a change is adopted only if the lower bound of the 95% CI of its paired AUROC difference to the reference is above zero; if the validation AUROC of the three seeds spans more than 0.02 <!-- source: results/pretest/metrics.json -->, the mean probability of the three seeds is used instead of a single model.

The full procedure for the baseline experiment is implemented in `notebooks/04_rsna_baseline_densenet121.ipynb`.
The full procedure for the input-resolution experiment is implemented in `notebooks/05_rsna_resolution_imagenet.ipynb`.
The overfitting experiment is implemented in `notebooks/06_rsna_regularisation_384.ipynb`.

## Evaluation Metrics

AUROC is the primary metric; the area under the precision-recall curve (AUPRC) is also reported.

Because the positive rate differs substantially between AP and PA images (see the Data chapter), AUROC is computed separately within AP images and within PA images in addition to the overall figure.
As a reference for shortcut learning, we also report the AUROC obtained by using the view position alone as the predictor (AP = 1, PA = 0).

95% confidence intervals are computed by bootstrap with 1,000 resamples [@efron1993bootstrap]. <!-- source: results/baseline/metrics.json -->
Patients, not individual images, are the resampling unit, because images from the same patient are not independent.
The same set of bootstrap resamples is applied to both models, which yields a paired confidence interval for the difference between their AUROCs.

The decision threshold was chosen on the validation split only, as the threshold that maximises Youden's J (sensitivity + specificity − 1) on the stored validation predictions of the selected model. <!-- source: notebooks/09_rsna_final_test.ipynb -->
The threshold is 0.2344, which gives a validation sensitivity of 0.881 and a validation specificity of 0.741. <!-- source: results/test/metrics.json -->
It was committed before the test split was opened and was not changed afterwards. Sensitivity, specificity, F1 and the other measures that depend on the threshold are reported for the test split in the Results and Discussion chapter.
