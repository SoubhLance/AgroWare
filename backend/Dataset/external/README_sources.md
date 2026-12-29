# External detection datasets — sources, licenses, citations

All three datasets are used under **CC BY 4.0** (attribution required). Original files in this
folder are never modified; the notebooks write converted copies to `data/`.

| Folder | Dataset | Used for | Images (source page) | License | Placed by |
|---|---|---|---|---|---|
| `plantdoc_det/` | PlantDoc object detection | Leaf detector (single class `leaf`) | 2,592 with XML (2,567 after cleaning) | CC BY 4.0 | `git clone` (GitHub) |
| `rldd_v2/` | RLDDv2 (paddy) | Lesion detector — paddy | 1,807 | CC BY 4.0 | Manual Roboflow export, YOLO format |
| `wheat_dr/` | Wheat-Dataset_dr (wheat) | Lesion detector — wheat | 2,439 | CC BY 4.0 | Manual Roboflow export, YOLO format |

Image counts for the Roboflow datasets are the totals shown on their Universe pages (visited 2026-11-15).
Record the exact export version you downloaded below.

---

## 1. PlantDoc (object detection)

- **URL:** https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset
- **License:** CC BY 4.0 (`LICENSE.txt` in the repo)
- **Classes:** 29 disease/leaf class names in the annotations, collapsed to one class `leaf` in `data/yolo_agroware/`
- **Local notes:** Windows-unsafe filenames were sanitized on extraction (mapping in `plantdoc_det/filename_map.csv`).
- **Citation:**
  > Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020). PlantDoc: A Dataset for
  > Visual Plant Disease Detection. *Proceedings of the 7th ACM IKDD CoDS and 25th COMAD*, 249–253.
  > https://doi.org/10.1145/3371158.3371196

## 2. RLDDv2 — paddy lesions

- **URL:** https://universe.roboflow.com/nrn-space/rlddv2
- **License:** CC BY 4.0
- **Classes (source):** `healthy`, `brownspot`, `rice blast` → unified: `paddy_brown_spot`, `paddy_blast`; `healthy` boxes removed (image kept as background)
- **Upstream raw data:** Mendeley Data, https://data.mendeley.com/datasets/hx6f852hw4/2
- **Export used:** version `TODO` · format YOLOv8 · exported on `TODO` · preprocessing/augmentation: `TODO`
- **Citations:**
  ```bibtex
  @misc{rlddv2_dataset,
    title        = {RLDDv2 Dataset},
    type         = {Open Source Dataset},
    author       = {nrn space},
    howpublished = {\url{https://universe.roboflow.com/nrn-space/rlddv2}},
    journal      = {Roboflow Universe},
    publisher    = {Roboflow},
    year         = {TODO},
    month        = {TODO},
    note         = {visited on TODO}
  }
  ```
  > Hasan, M., Khatun, S., Raihan, M. A., & Uddin, A. H. (2023). *Rice leaf bacterial and fungal disease
  > dataset* (Version 2) [Data set]. Mendeley Data. `TODO: DOI from the Mendeley page`

## 3. Wheat-Dataset_dr — wheat lesions

- **URL:** https://universe.roboflow.com/wheatdataset/wheat-dataset_dr-kb98w
- **License:** CC BY 4.0
- **Classes (source):** `Healthy`, `BrownRust`, `Mildew`, `Septoria`, `YellowRust` → unified: `wheat_brown_rust`,
  `wheat_powdery_mildew`, `wheat_septoria`, `wheat_stripe_rust` (yellow rust = stripe rust); `Healthy` boxes removed
- **Upstream raw data:** not stated on the Roboflow page (`TODO` if you find it)
- **Export used:** version `TODO` · format YOLOv8 · exported on `TODO` · preprocessing/augmentation: `TODO`
- **Citation:**
  ```bibtex
  @misc{wheat-dataset_dr-kb98w_dataset,
    title        = {Wheat-Dataset_dr Dataset},
    type         = {Open Source Dataset},
    author       = {WheatDataset},
    howpublished = {\url{https://universe.roboflow.com/wheatdataset/wheat-dataset_dr-kb98w}},
    journal      = {Roboflow Universe},
    publisher    = {Roboflow},
    year         = {TODO},
    month        = {TODO},
    note         = {visited on TODO}
  }
  ```

---

### Attribution text for the paper (draft)

> Leaf localization was trained on the PlantDoc object-detection dataset [Singh et al., 2020]. Lesion
> detection was trained on RLDDv2 [nrn space; raw data: Hasan et al., 2023] and Wheat-Dataset_dr
> [WheatDataset], both obtained from Roboflow Universe under CC BY 4.0. Class names were mapped to a
> unified lesion taxonomy (see `data/yolo_lesion/class_mapping.csv`).
