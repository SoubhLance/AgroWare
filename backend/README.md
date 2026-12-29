# AgroWare backend — Crop Disease Classification (PyTorch)

This folder holds the API that serves the web app and all of the model research behind it. To run the whole app, see the [main README](../README.md).

| To do this | Use |
|---|---|
| Run the API | `requirements.txt`, then `uvicorn app.main:app --port 8000` |
| Run the API tests | `requirements-dev.txt`, then `python -m pytest` |
| Train or evaluate models | `requirements-training.txt` and the steps below |

---

A multi-backbone deep learning pipeline for multi-class crop disease classification using PyTorch and Transfer Learning. This repository trains and compares four state-of-the-art architectures (ResNet50, MobileNetV2, EfficientNet-B0, and DenseNet121) across a balanced dataset of 25 classes covering corn, paddy, potato, tomato and wheat. It also includes YOLO26s leaf and lesion detectors and a two-stage (detector + classifier) experiment.

> **Not in this repository:** the image datasets and most trained weights (`.pt`) are too large for Git and are kept separately. Only the EfficientNet-B0 checkpoint used by the API is included, in `weights/`. See [Datasets](#datasets) and [Trained weights](#trained-weights).

---

## 📂 Project Structure

```
backend/
├── app/                             # FastAPI service
├── tests/                           # API tests
├── weights/                         # EfficientNet-B0 checkpoint used by the API
├── Dockerfile
├── predict.py                       # Classify one leaf image (path or URL)
├── predict_with_remedies.py         # Same, plus treatment guidance (en / hi / pa)
├── disease_remedies_in.json         # Remedies knowledge base
├── requirements.txt                 # API packages (CPU PyTorch)
├── requirements-training.txt        # Notebook and evaluation packages
│
├── Model_training/notebooks/        # Data cleaning, 4 classifier notebooks, 3 YOLO notebooks
├── Dataset/
│   ├── splits.json                  # Leak-free train/val/test assignment for every image
│   ├── duplicates_report.csv        # Duplicate-image audit
│   ├── external/README_sources.md   # Detection dataset sources, licenses, citations
│   ├── AgroWare_Balanced/           # (not in Git) 25 classes x 600 images
│   └── external/<dataset>/          # (not in Git) PlantDoc, RLDDv2, Wheat-Dataset_dr
├── data_output/                     # Class labels, class weights, pipeline config
├── data/                            # (not in Git) YOLO-format data built by the notebooks
├── model_output/                    # (not in Git) Classifier weights and training plots
├── models/yolo/                     # Detector result summaries (weights not in Git)
├── comparison/                      # Reports, metrics, statistical tests, ablation
├── Test/                            # PlantDoc test images and evaluation scripts
├── paper/                           # Research paper source, PDF and figures
└── scripts/run_training_queue.bat   # Runs the training notebooks in sequence
```

---

## ⚙️ Setup and Installation

1. **Clone the Repository** and navigate to the project directory:
   ```bash
   git clone https://github.com/SoubhLance/AgroWare.git
   cd AgroWare/backend
   ```

2. **Create and Activate a Virtual Environment**:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   # PyTorch (versions used in this project, CUDA 12.1 build)
   pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
   pip install -r requirements-training.txt
   ```

4. **Predict** from the command line:
   ```bash
   python predict.py --image path/to/leaf.jpg --checkpoint weights/efficientnetb0_best_final.pt
   python predict_with_remedies.py --image path/to/leaf.jpg --checkpoint weights/efficientnetb0_best_final.pt --lang hi
   ```
   Without `--checkpoint`, both use `model_output/efficientnetb0_pt/best_final.pt`.

---

<a id="datasets"></a>

## 🌾 Datasets

### Classification: AgroWare_Balanced

15,000 images: 25 classes with 600 images each, drawn from public plant pathology repositories (including PlantVillage and Kaggle collections) and field photographs.

| Crop | Classes |
|---|---|
| Corn (4) | Blight, Common Rust, Gray Leaf Spot, Healthy |
| Paddy (10) | Bacterial Leaf Blight, Bacterial Leaf Streak, Bacterial Panicle Blight, Blast, Brown Spot, Dead Heart, Downy Mildew, Healthy, Hispa, Tungro |
| Potato (3) | Early Blight, Healthy, Late Blight |
| Tomato (5) | Healthy, Mosaic Virus, Spider Mites, Target Spot, Yellow Leaf Curl Virus |
| Wheat (3) | Healthy, Septoria, Stripe Rust |

Place the images in `Dataset/AgroWare_Balanced/<Class_Name>/`.

- **Original split:** 10,500 train / 2,250 val / 2,250 test (seed 42). The results below use it.
- **Leak-free split:** `Dataset/splits.json` has 10,209 train / 2,183 val / 2,188 test, with 420 images excluded.

### Detection

| Dataset | Used for | Final train / val / test images | License |
|---|---|---|---|
| [PlantDoc object detection](https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset) | Leaf detector | 1,818 / 513 / 236 | CC BY 4.0 |
| [RLDDv2](https://universe.roboflow.com/nrn-space/rlddv2), version 2 (paddy) | Lesion detector | Combined with wheat: 2,401 / 934 / 501 | CC BY 4.0 |
| [Wheat-Dataset_dr](https://universe.roboflow.com/wheatdataset/wheat-dataset_dr-kb98w), version 3 | Lesion detector | Combined with paddy, as above | CC BY 4.0 |

Full citations and class mappings are in [Dataset/external/README_sources.md](Dataset/external/README_sources.md).

<a id="trained-weights"></a>

## 🧠 Trained weights

`weights/efficientnetb0_best_final.pt` is included for the API. The others are not published here. To run the training and evaluation code, copy them to these paths or retrain with the notebooks:

| Model | Path |
|---|---|
| Classifiers | `model_output/<backbone>_pt/best_final.pt` and `agroware_<backbone>_full.pt` |
| Leaf detector | `models/yolo/yolo26s_plantdoc_leaf_best.pt` |
| Lesion detector (v2) | `models/yolo/lesion/yolo26s_lesion_v2_best.pt` |

`<backbone>` is `resnet50`, `mobilenetv2`, `efficientnetb0` or `densenet121`.

---

## 🔄 Workflow

1. **Data Cleaning & Balancing**:
   Run `Model_training/notebooks/data_cleaning.ipynb`. This notebook processes the raw image folder structure in `Dataset/AgroWare_Balanced/`, maps class distributions, and creates configuration metadata files inside `data_output/`.

2. **Model Training**:
   Run any of the training notebooks located in `Model_training/notebooks/`. The pipelines use PyTorch and execute training in two distinct phases:
   - **Phase 1 (Feature Extraction):** The backbone layers are frozen, and only the custom classification head is trained.
   - **Phase 2 (Fine-tuning):** Top-level backbone blocks are unfrozen and fine-tuned alongside the custom head at a lower learning rate.
   
   All models save checkpoints, training curves, confusion matrices, and test evaluation results inside `model_output/<backbone>_pt/`.

3. **Model Benchmarking**:
   Run the analysis script to generate comparative summaries. Benchmarking reports and ranking CSVs are located under `comparison/`.

---

## 📊 Summary of Model Performance

All models were evaluated under identical conditions using a held-out test set (15% split, 2,250 images total).

| Metric | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Total Parameters** | 24,072,793 | 2,590,489 | 4,374,165 | 7,254,425 |
| **Model Weight Size** | 92.15 MB | **10.13 MB** | 16.99 MB | 28.27 MB |
| **Best Val Accuracy** | 77.96% | 73.60% | 82.76% | **83.16%** |
| **Test Accuracy** | 78.04% | 74.00% | **82.36%** | 81.47% |
| **Test Accuracy, duplicates removed** | 77.49% | 73.13% | **81.67%** | 80.93% |
| **Test Loss** | 0.6526 | 0.7781 | **0.5607** | 0.5704 |
| **Validation/Test Gap** | **0.09%** | 0.40% | 0.40% | 1.69% |

The "duplicates removed" row is the same models on 2,155 test images, after removing 95 that duplicated training images or other test images ([details](comparison/clean_test_eval.txt)).

### Core Takeaways:
- **EfficientNet-B0** achieved the highest test accuracy (**82.36%**) with excellent computational efficiency (4.37M parameters).
- **DenseNet121** achieved the highest validation accuracy (**83.16%**), showing excellent representation learning through dense connectivity.
- **ResNet50** demonstrated the lowest generalization gap (**0.09%**), highlighting its structural resilience, though it is considerably larger in footprint.
- **MobileNetV2** is ideal for deployment on edge and resource-constrained devices, maintaining a compact weight footprint of only **10.13 MB**.

### Detectors (YOLO26s)

| Detector | Val mAP50 | Val mAP50-95 | Test mAP50 | Test mAP50-95 |
|---|---|---|---|---|
| Leaf (PlantDoc) | 0.796 | 0.537 | 0.921 | 0.695 |
| Lesion v2 (paddy + wheat) | 0.565 | 0.232 | 0.550 | 0.218 |

For the leaf detector, validation is the more realistic figure because the PlantDoc test images are mostly easier close-ups.

**Two-stage result:** adding the lesion detector did not improve paddy classification (accuracy 61.9% without it, 61.8% with cropping). It rarely finds lesions in AgroWare's wide canopy photos.

### Detailed reports

- [Model comparison](comparison/Model_Comparison_Report.md)
- [Statistical tests](comparison/stats_tests.md)
- [Leaf detector](comparison/yolo_results.md) and [lesion detector](comparison/lesion_v1_vs_v2.md)
- [Two-stage ablation](comparison/two_stage_ablation.md)
- [Research paper (PDF)](paper/agroware_research_paper_v2_1.pdf)
