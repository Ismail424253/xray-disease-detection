# Data

Image data is never committed to this repository. The datasets live on Kaggle and are attached to notebooks with **Add Input**.

| Dataset | Kaggle source | Role |
|---|---|---|
| RSNA Pneumonia Detection | competitions/rsna-pneumonia-detection-challenge | Pneumonia train/val/test, Grad-CAM reference boxes |
| TBX11K (simplified) | datasets/vbookshelf/tbx11k-simplified | Tuberculosis train/val/test |
| Shenzhen + Montgomery | datasets/kmader/pulmonary-chest-xray-abnormalities | Tuberculosis external test only |
| VinBigData (optional) | competitions/vinbigdata-chest-xray-abnormalities-detection | Multi-label extension |

`data/splits/` will hold the fixed train/validation/test ID lists. Once the test split is created, it must not be changed.
