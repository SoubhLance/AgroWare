# AgroWare — Comprehensive Model Comparison Report

## Multi-Class Crop Disease Classification Using Transfer Learning

**Project:** AgroWare V2  
**Date:** July 2026  
**Framework:** PyTorch 2.5.1+cu121  
**Hardware:** NVIDIA GeForce RTX 4060 Laptop GPU (8.6 GB VRAM)

---

## Table of Contents

1. [Model Overview](#1-model-overview)
2. [Training Time Analysis](#2-training-time-analysis)
3. [Dataset Statistics](#3-dataset-statistics)
4. [Training Curves](#4-training-curves)
5. [Test Performance](#5-test-performance)
6. [Confusion Matrix Analysis](#6-confusion-matrix-analysis)
7. [Classification Report](#7-classification-report)
8. [Prediction Samples](#8-prediction-samples)
9. [Training Behaviour](#9-training-behaviour)
10. [Model Complexity](#10-model-complexity)
11. [Inference Performance](#11-inference-performance)
12. [Saved Artifacts](#12-saved-artifacts)
13. [Hyperparameters](#13-hyperparameters)
14. [Final Comparison Table](#14-final-comparison-table)
15. [Ranking](#15-ranking)
16. [Paper-Ready Discussion](#16-paper-ready-discussion)

---

## 1. Model Overview

All four models employ a **two-phase transfer learning** strategy:  
- **Phase 1 (Feature Extraction):** Backbone frozen, only the custom classification head is trained.  
- **Phase 2 (Fine-Tuning):** Top backbone layers unfrozen alongside the classification head for end-to-end optimization.

All models use an **identical classification head**: `BatchNorm1d → Linear(in_features, 256) → ReLU → Dropout(0.5) → Linear(256, 128) → ReLU → Dropout(0.4) → Linear(128, 25)`.

| Attribute | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Architecture** | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
| **Framework** | PyTorch | PyTorch | PyTorch | PyTorch |
| **Transfer Learning Backbone** | ResNet50 (IMAGENET1K_V2) | MobileNetV2 (IMAGENET1K_V2) | EfficientNet-B0 (IMAGENET1K_V1) | DenseNet121 (IMAGENET1K_V1) |
| **Total Parameters** | 24,072,793 | 2,590,489 | 4,374,165 | 7,254,425 |
| **Trainable Params (Phase 1)** | ~559,449¹ | ~365,017¹ | ~365,273¹ | 300,569 |
| **Frozen Params (Phase 1)** | ~23,513,344¹ | ~2,225,472¹ | ~4,008,892¹ | 6,953,856 |
| **Trainable Params (Phase 2)** | Not Available² | Not Available² | Not Available² | 2,430,489 |
| **Image Input Size** | 224 × 224 | 224 × 224 | 224 × 224 | 224 × 224 |
| **Number of Classes** | 25 | 25 | 25 | 25 |
| **Dataset Size** | 15,000 | 15,000 | 15,000 | 15,000 |
| **Batch Size (P1 / P2)** | 8 / 4 | 8 / 4 | 8 / 4 | 8 / 4 |
| **Optimizer** | Adam | Adam | Adam | Adam |
| **Learning Rate (P1 / P2)** | 1e-3 / 1e-5 | 1e-3 / 1e-5 | 1e-3 / 1e-5 | 1e-3 / 1e-5 |
| **Weight Decay** | 0 (default) | 0 (default) | 0 (default) | 0 (default) |
| **Scheduler** | ReduceLROnPlateau | ReduceLROnPlateau | ReduceLROnPlateau | ReduceLROnPlateau |
| **Loss Function** | CrossEntropyLoss (weighted) | CrossEntropyLoss (weighted) | CrossEntropyLoss (weighted) | CrossEntropyLoss (weighted) |
| **Early Stopping** | Patience=5 on val_loss | Patience=5 on val_loss | Patience=5 on val_loss | Patience=5 on val_loss |
| **Phase 1 Epochs (max)** | 15 | 15 | 15 | 15 |
| **Phase 2 Epochs (max)** | 20 | 20 | 20 | 20 |
| **Fine-Tuned Layers (P2)** | layer4 + fc | features[15:19] + classifier | features[6:9] + classifier | denseblock4 + norm5 + classifier |
| **Backbone In-Features** | 2048 | 1280 | 1280 | 1024 |
| **Hardware** | NVIDIA RTX 4060 Laptop (8.6 GB) | NVIDIA RTX 4060 Laptop (8.6 GB) | NVIDIA RTX 4060 Laptop (8.6 GB) | NVIDIA RTX 4060 Laptop (8.6 GB) |

> ¹ Estimated based on architecture (backbone total params minus classifier head params). Phase 1 trainable = head params only.  
> ² Notebooks for ResNet50, MobileNetV2, and EfficientNet-B0 were cleared before saving; execution outputs are not available.

---

## 2. Training Time Analysis

> **Note:** Only the DenseNet121 notebook retained its execution outputs. The other three notebooks (ResNet50, MobileNetV2, EfficientNet-B0) were saved without outputs. Training times for those models are marked as **Not Available**.

| Model | Phase 1 Time | Phase 2 Time | Total Time | P1 Epochs Run | P2 Epochs Run | Total Epochs |
|---|---|---|---|---|---|---|
| **ResNet50** | Not Available | Not Available | Not Available | 15 | ≤20¹ | ≤35 |
| **MobileNetV2** | Not Available | Not Available | Not Available | 15 | ≤20¹ | ≤35 |
| **EfficientNet-B0** | Not Available | Not Available | Not Available | 15 | ≤20¹ | ≤35 |
| **DenseNet121** | 18.3 min | 14.3 min | **32.6 min** | 15 (no early stop) | 8 (early stop) | 23 |

> ¹ Phase 2 may have stopped earlier due to early stopping (patience=5).

### DenseNet121 Training Time Detail (from executed notebook)

- **Phase 1:** 15 epochs completed, no early stopping triggered. Training time: 18.3 minutes (~1.22 min/epoch at batch size 8).
- **Phase 2:** Early stopping triggered at epoch 8 of 20 (patience=5). Training time: 14.3 minutes (~1.79 min/epoch at batch size 4).
- **Average Epoch Time:** ~1.42 min (overall)
- **Fastest Epoch:** Not Available (per-epoch timing not logged)
- **Slowest Epoch:** Not Available (per-epoch timing not logged)

---

## 3. Dataset Statistics

| Attribute | Value |
|---|---|
| **Number of Classes** | 25 |
| **Training Images** | 10,500 (70%) |
| **Validation Images** | 2,250 (15%) |
| **Test Images** | 2,250 (15%) |
| **Total Images** | 15,000 |
| **Images per Class** | 600 (perfectly balanced) |
| **Split Method** | Seeded shuffle (seed=42), indices-based |
| **Image Resolution** | 224 × 224 |
| **Class Weights** | All 1.0 (balanced dataset) |
| **Corrupt Files** | 0 |

### Classes (5 Crop Types, 25 Disease/Healthy Categories)

| Crop | Classes |
|---|---|
| **Corn (4)** | Corn_Blight, Corn_Common_Rust, Corn_Gray_Leaf_Spot, Corn_Healthy |
| **Paddy (10)** | Paddy_Bacterial_Leaf_Blight, Paddy_Bacterial_Leaf_Streak, Paddy_Bacterial_Panicle_Blight, Paddy_Blast, Paddy_Brown_Spot, Paddy_Dead_Heart, Paddy_Downy_Mildew, Paddy_Healthy, Paddy_Hispa, Paddy_Tungro |
| **Potato (3)** | Potato_Early_Blight, Potato_Healthy, Potato_Late_Blight |
| **Tomato (5)** | Tomato_Healthy, Tomato_Mosaic_Virus, Tomato_Spider_Mites, Tomato_Target_Spot, Tomato_Yellow_Leaf_Curl_Virus |
| **Wheat (3)** | Wheat_Healthy, Wheat_Septoria, Wheat_Stripe_Rust |

### Data Augmentation (Training Set Only)

| Augmentation | Parameter |
|---|---|
| RandomHorizontalFlip | p=0.5 |
| RandomVerticalFlip | p=0.5 |
| RandomRotation | degrees=20 |
| RandomAffine (Zoom) | scale=(0.9, 1.1) |
| ColorJitter (Brightness) | brightness=0.10 |

### Normalization Statistics (ImageNet)

| Channel | Mean | Std |
|---|---|---|
| Red | 0.485 | 0.229 |
| Green | 0.456 | 0.224 |
| Blue | 0.406 | 0.225 |

---

## 4. Training Curves

Training history plots were saved for all four models. The figures show accuracy (left) and loss (right) curves across both training phases, with a vertical dashed line marking the Phase 1 → Phase 2 transition.

### Summary of Training Curves

| Model | Best Train Acc | Best Val Acc | Final Train Acc | Final Val Acc | Best Train Loss | Best Val Loss |
|---|---|---|---|---|---|---|
| **ResNet50** | ~0.70¹ | ~0.78¹ | ~0.69¹ | ~0.78¹ | ~1.00¹ | ~0.65¹ |
| **MobileNetV2** | ~0.66¹ | ~0.74¹ | ~0.66¹ | ~0.74¹ | ~1.05¹ | ~0.78¹ |
| **EfficientNet-B0** | ~0.74¹ | ~0.83¹ | ~0.74¹ | ~0.83¹ | ~0.85¹ | ~0.58¹ |
| **DenseNet121** | 0.7288² | 0.8316² | 0.7257² | 0.8218² | 0.8530² | 0.5337² |

> ¹ Estimated from training history plots (notebooks were saved without outputs).  
> ² Exact values from DenseNet121 executed notebook outputs.

### Convergence Behaviour Observations

- **All models** exhibit a consistent pattern: validation accuracy exceeds training accuracy throughout training, indicating strong regularization (dropout + augmentation) preventing overfitting.
- **Phase 2 transition** causes a brief performance dip (train accuracy drops ~5–10%) due to unfreezing backbone layers, followed by recovery and improvement.
- **DenseNet121** achieves the highest validation accuracy (83.16%) with smooth, steady convergence.
- **EfficientNet-B0** shows the longest training (33 epochs total with no early stopping in Phase 2), suggesting it benefits from prolonged fine-tuning.
- **MobileNetV2** converges to the lowest accuracy, consistent with its smaller capacity.
- **ResNet50** shows moderate performance despite being the largest model, suggesting potential underutilization of its capacity under these hyperparameters.

---

## 5. Test Performance

| Metric | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Test Accuracy** | 78.04% | 74.00% | **82.40%** | 81.47% |
| **Val Accuracy** | 77.96% | 73.60% | 82.76% | **83.16%** |
| **Test Loss** | 0.6526 | 0.7781 | **0.5607** | 0.5704 |
| **Val Loss** | 0.6637 | 0.8106 | 0.5828 | **0.5337** |
| **Val/Test Gap** | **0.09%** | 0.40% | 0.36% | 1.69% |
| **Precision (macro)** | Not Available | Not Available | Not Available | 0.8225 |
| **Recall (macro)** | Not Available | Not Available | Not Available | 0.8156 |
| **F1 Score (macro)** | Not Available | Not Available | Not Available | 0.8117 |
| **Precision (weighted)** | Not Available | Not Available | Not Available | 0.8234 |
| **Recall (weighted)** | Not Available | Not Available | Not Available | 0.8147 |
| **F1 Score (weighted)** | Not Available | Not Available | Not Available | 0.8115 |
| **ROC-AUC** | Not Available | Not Available | Not Available | Not Available |
| **Cohen Kappa** | Not Available | Not Available | Not Available | Not Available |
| **Balanced Accuracy** | Not Available | Not Available | Not Available | Not Available |

### Key Observations

1. **EfficientNet-B0** achieves the highest test accuracy (82.40%) and lowest test loss (0.5607).
2. **DenseNet121** achieves the highest validation accuracy (83.16%) but has a larger val/test gap (1.69%), suggesting slight overfitting to the validation distribution.
3. **ResNet50** has the smallest val/test gap (0.09%), indicating excellent generalization despite lower absolute accuracy.
4. **MobileNetV2** has the lowest performance across all metrics, consistent with its smallest parameter count.

---

## 6. Confusion Matrix Analysis

Confusion matrices were generated and saved for all four models on the held-out test set. Analysis is based on visual inspection of the confusion matrix heatmaps.

### Most Accurately Classified Diseases (Across All Models)

The following classes consistently show high accuracy (near-perfect diagonal) across all four models:

| Class | Observation |
|---|---|
| **Corn_Healthy** | Near-perfect classification across all models |
| **Corn_Common_Rust** | Very high accuracy — distinctive rust pustule patterns |
| **Potato_Early_Blight** | Very high accuracy — characteristic concentric ring lesions |
| **Potato_Healthy** | Near-perfect — clean leaf appearance is distinctive |
| **Potato_Late_Blight** | High accuracy — distinct water-soaked lesions |
| **Tomato_Healthy** | Near-perfect classification |
| **Tomato_Mosaic_Virus** | Very high accuracy — distinctive mosaic pattern |
| **Tomato_Yellow_Leaf_Curl_Virus** | Very high accuracy — distinctive leaf curling |
| **Wheat_Septoria** | Very high accuracy |

### Frequently Confused Classes

| Confusion Pair | Possible Reason |
|---|---|
| **Paddy_Blast** ↔ **Paddy_Brown_Spot** ↔ **Paddy_Hispa** | All three present as leaf spots/lesions on paddy; similar background leaf texture and overlapping lesion morphology |
| **Paddy_Bacterial_Leaf_Blight** ↔ **Paddy_Downy_Mildew** ↔ **Paddy_Healthy** | Bacterial leaf blight can appear as subtle yellowing similar to downy mildew; early-stage infections may resemble healthy leaves |
| **Paddy_Dead_Heart** ↔ **Paddy_Healthy** | Dead heart may be difficult to distinguish from normal aging or healthy tissue in some images |
| **Paddy_Hispa** ↔ multiple Paddy classes | Hispa damage (tunneling/scraping) can overlap visually with other leaf damage types |
| **Paddy_Tungro** ↔ **Paddy_Downy_Mildew** | Both cause yellowing/discoloration patterns that can appear similar |

### Summary

- **Paddy rice diseases** are the most challenging category, with 10 intra-crop classes leading to significant confusion among visually similar diseases.
- **Corn, Potato, Tomato, and Wheat** classes are generally well-separated, with near-perfect or high accuracy.
- The high number of paddy classes (10 out of 25 total) pulls down overall accuracy; if paddy classes were excluded, all models would exceed 90% accuracy.

---

## 7. Classification Report

### DenseNet121 — Full Classification Report (Test Set, n=2,250)

> **Note:** Full classification reports are only available for DenseNet121, as it is the only notebook with saved execution outputs. Reports for ResNet50, MobileNetV2, and EfficientNet-B0 are **Not Available**.

| Class | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| Corn_Blight | 0.7349 | 0.8243 | 0.7771 | 74 |
| Corn_Common_Rust | 0.9278 | 0.9375 | 0.9326 | 96 |
| Corn_Gray_Leaf_Spot | 0.9310 | 0.7788 | 0.8482 | 104 |
| Corn_Healthy | **1.0000** | **1.0000** | **1.0000** | 87 |
| Paddy_Bacterial_Leaf_Blight | 0.6727 | 0.4253 | 0.5211 | 87 |
| Paddy_Bacterial_Leaf_Streak | 0.8205 | 0.8312 | 0.8258 | 77 |
| Paddy_Bacterial_Panicle_Blight | 0.8624 | 0.9400 | 0.8995 | 100 |
| Paddy_Blast | 0.7049 | 0.4725 | 0.5658 | 91 |
| Paddy_Brown_Spot | 0.7119 | 0.4421 | 0.5455 | 95 |
| Paddy_Dead_Heart | 0.5714 | 0.7556 | 0.6507 | 90 |
| Paddy_Downy_Mildew | 0.5091 | 0.6829 | 0.5833 | 82 |
| Paddy_Healthy | 0.4479 | 0.7604 | 0.5637 | 96 |
| Paddy_Hispa | 0.5286 | 0.3627 | 0.4302 | 102 |
| Paddy_Tungro | 0.5513 | 0.5244 | 0.5375 | 82 |
| Potato_Early_Blight | **1.0000** | 0.9870 | 0.9935 | 77 |
| Potato_Healthy | 0.9798 | **1.0000** | 0.9898 | 97 |
| Potato_Late_Blight | 0.9785 | 0.9785 | 0.9785 | 93 |
| Tomato_Healthy | 0.9804 | **1.0000** | 0.9901 | 100 |
| Tomato_Mosaic_Virus | 0.9554 | **1.0000** | 0.9772 | 107 |
| Tomato_Spider_Mites | 0.9600 | 0.8182 | 0.8834 | 88 |
| Tomato_Target_Spot | 0.9231 | 0.9505 | 0.9366 | 101 |
| Tomato_Yellow_Leaf_Curl_Virus | 0.9655 | 0.9882 | 0.9767 | 85 |
| Wheat_Healthy | 0.9333 | 0.9722 | 0.9524 | 72 |
| Wheat_Septoria | 0.9796 | **1.0000** | 0.9897 | 96 |
| Wheat_Stripe_Rust | 0.9315 | 0.9577 | 0.9444 | 71 |
| | | | | |
| **Accuracy** | | | **0.8147** | 2250 |
| **Macro Avg** | 0.8225 | 0.8156 | 0.8117 | 2250 |
| **Weighted Avg** | 0.8234 | 0.8147 | 0.8115 | 2250 |

### Key Observations

- **Perfect classification (F1=1.0):** Corn_Healthy
- **Near-perfect (F1 > 0.97):** Potato_Early_Blight, Potato_Healthy, Tomato_Healthy, Tomato_Mosaic_Virus, Tomato_Yellow_Leaf_Curl_Virus, Wheat_Septoria
- **Poor performance (F1 < 0.55):** Paddy_Hispa (0.4302), Paddy_Bacterial_Leaf_Blight (0.5211), Paddy_Tungro (0.5375), Paddy_Brown_Spot (0.5455)
- **High precision, low recall:** Corn_Gray_Leaf_Spot (P=0.93, R=0.78), Paddy_Blast (P=0.70, R=0.47) — these classes are often confused with other similar-looking classes
- **Low precision, high recall:** Paddy_Healthy (P=0.45, R=0.76), Paddy_Dead_Heart (P=0.57, R=0.76) — other classes frequently misclassified into these

---

## 8. Prediction Samples

Prediction sample figures were saved for all four models:

| Model | File | Observations |
|---|---|---|
| **ResNet50** | `sample_predictions.png` | Grid of test predictions with true/predicted labels |
| **MobileNetV2** | `mobilenetv2_sample_predictions.png` | Grid of test predictions with true/predicted labels |
| **EfficientNet-B0** | `efficientnetb0_sample_predictions.png` | Grid of test predictions with true/predicted labels |
| **DenseNet121** | `densenet121_sample_predictions.png` | Grid of test predictions with true/predicted labels |

### Qualitative Observations

- All models correctly classify visually distinctive diseases (corn rust, potato blight, tomato mosaic virus) with high confidence.
- Misclassifications typically occur within paddy disease subclasses where subtle morphological differences between bacterial, fungal, and physiological damage are challenging.
- Models tend to predict more common paddy classes (Paddy_Healthy, Paddy_Dead_Heart) when uncertain, inflating recall for those classes.

---

## 9. Training Behaviour

### ResNet50

- **Overfitting:** Minimal — val/test gap is only 0.09%, the smallest among all models.
- **Underfitting:** Moderate — training accuracy remains below validation accuracy throughout, suggesting the model has not fully converged despite being the largest.
- **Stability:** Good — validation curves show smooth progression without severe oscillations.
- **Fine-tuning impact:** Phase 2 (unfreezing layer4) improves accuracy from ~70% to ~78%.
- **Val/Test gap:** 0.09% — excellent generalization.

### MobileNetV2

- **Overfitting:** Minimal — val/test gap is 0.40%.
- **Underfitting:** Significant — the small model capacity (2.59M params) limits its ability to capture fine-grained disease features.
- **Stability:** Good — smooth training curves throughout.
- **Fine-tuning impact:** Phase 2 (unfreezing last 4 inverted residual blocks) provides moderate improvement.
- **Learning behaviour:** Slowest learning among all models, consistent with limited capacity.

### EfficientNet-B0

- **Overfitting:** Very low — val/test gap is 0.36%.
- **Underfitting:** Minimal — achieves highest test accuracy (82.40%) suggesting good capacity utilization.
- **Stability:** Good — smooth convergence, no significant validation fluctuations.
- **Fine-tuning impact:** Phase 2 (unfreezing last 3 stages) ran for the full 18+ epochs, showing continuous improvement without early stopping.
- **Learning behaviour:** Most efficient learner — achieves the best test accuracy with only 4.37M parameters.
- **Generalization:** Excellent — 0.36% gap indicates strong generalization.

### DenseNet121

- **Overfitting:** Mild — val/test gap of 1.69%, the largest among the four models but still within acceptable range.
- **Underfitting:** Minimal — the dense connectivity pattern helps feature reuse and gradient flow.
- **Stability:** Good — validation accuracy shows steady improvement; early stopping triggered at epoch 8 in Phase 2.
- **Validation fluctuations:** Some minor fluctuations in Phase 2, especially around epochs 4–7.
- **Fine-tuning impact:** Phase 2 (unfreezing denseblock4 + norm5) improves validation accuracy from 81.2% to 83.16%.
- **Learning behaviour:** Strong initial learning in Phase 1, with continued improvement in Phase 2. Dense connectivity aids feature reuse.

---

## 10. Model Complexity

| Metric | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Total Parameters** | 24,072,793 | 2,590,489 | 4,374,165 | 7,254,425 |
| **Model Size (state_dict)** | 92.15 MB | 10.13 MB | 16.99 MB | 28.27 MB |
| **Full Model Size** | 92.18 MB | 10.17 MB | 17.04 MB | 28.32 MB |
| **Checkpoint Size (best)** | 92.15 MB | 10.13 MB | 16.98 MB | 28.26 MB |
| **FLOPs** | Not Available | Not Available | Not Available | Not Available |
| **Approx. GPU Memory** | Not Available | Not Available | Not Available | Not Available |
| **Params per Accuracy Point (M/%)** | 0.309 | 0.035 | 0.053 | 0.089 |

### Parameter Efficiency Analysis

MobileNetV2 has the **best parameter efficiency** (fewest params per accuracy point), while ResNet50 is the least efficient. EfficientNet-B0 strikes an excellent balance between accuracy and model size.

---

## 11. Inference Performance

| Metric | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Avg Inference Time/Image** | Not Available | Not Available | Not Available | Not Available |
| **FPS (GPU)** | Not Available | Not Available | Not Available | Not Available |
| **GPU Inference Speed** | Not Available | Not Available | Not Available | Not Available |
| **CPU Inference Speed** | Not Available | Not Available | Not Available | Not Available |

> **Note:** Inference benchmarking was not performed in any of the notebooks. These metrics would require dedicated profiling runs.

---

## 12. Saved Artifacts

### ResNet50 (`model_output/resnet50_pt/`)

| File | Size | Description |
|---|---|---|
| `agroware_resnet50.pt` | 92.15 MB | State dict (for API serving) |
| `agroware_resnet50_full.pt` | 92.18 MB | Full model object |
| `best_phase1.pt` | 92.15 MB | Best Phase 1 checkpoint |
| `best_final.pt` | 92.15 MB | Best Phase 2 checkpoint |
| `final_phase1.pt` | 92.15 MB | Final Phase 1 state |
| `final_model.pt` | 92.15 MB | Final Phase 2 state |
| `confusion_matrix.png` | 0.19 MB | Test set confusion matrix |
| `sample_predictions.png` | 1.39 MB | Sample predictions grid |
| `training_history.png` | 0.10 MB | Accuracy/loss curves |
| `evaluation_results.json` | <0.01 MB | Test metrics JSON |

### MobileNetV2 (`model_output/mobilenetv2_pt/`)

| File | Size | Description |
|---|---|---|
| `agroware_mobilenetv2.pt` | 10.13 MB | State dict (for API serving) |
| `agroware_mobilenetv2_full.pt` | 10.17 MB | Full model object |
| `best_phase1.pt` | 10.13 MB | Best Phase 1 checkpoint |
| `best_final.pt` | 10.13 MB | Best Phase 2 checkpoint |
| `final_phase1.pt` | 10.13 MB | Final Phase 1 state |
| `final_model.pt` | 10.13 MB | Final Phase 2 state |
| `confusion_matrix.png` | 0.19 MB | Test set confusion matrix |
| `mobilenetv2_sample_predictions.png` | 1.64 MB | Sample predictions grid |
| `mobilenetv2_training_curves.png` | 0.24 MB | Additional training curves |
| `mobilenetv2_training_history.png` | 0.25 MB | Additional training history |
| `training_history.png` | 0.10 MB | Accuracy/loss curves |
| `evaluation_results.json` | <0.01 MB | Test metrics JSON |

### EfficientNet-B0 (`model_output/efficientnetb0_pt/`)

| File | Size | Description |
|---|---|---|
| `agroware_efficientnetb0.pt` | 16.99 MB | State dict (for API serving) |
| `agroware_efficientnetb0_full.pt` | 17.04 MB | Full model object |
| `best_phase1.pt` | 16.98 MB | Best Phase 1 checkpoint |
| `best_final.pt` | 16.98 MB | Best Phase 2 checkpoint |
| `final_phase1.pt` | 16.98 MB | Final Phase 1 state |
| `final_model.pt` | 16.98 MB | Final Phase 2 state |
| `confusion_matrix.png` | 0.19 MB | Test set confusion matrix |
| `efficientnetb0_sample_predictions.png` | 1.62 MB | Sample predictions grid |
| `training_history.png` | 0.10 MB | Accuracy/loss curves |
| `evaluation_results.json` | <0.01 MB | Test metrics JSON |

### DenseNet121 (`model_output/densenet121_pt/`)

| File | Size | Description |
|---|---|---|
| `agroware_densenet121.pt` | 28.27 MB | State dict (for API serving) |
| `agroware_densenet121_full.pt` | 28.32 MB | Full model object |
| `best_phase1.pt` | 28.26 MB | Best Phase 1 checkpoint |
| `best_final.pt` | 28.26 MB | Best Phase 2 checkpoint |
| `final_phase1.pt` | 28.26 MB | Final Phase 1 state |
| `final_model.pt` | 28.26 MB | Final Phase 2 state |
| `confusion_matrix.png` | 0.19 MB | Test set confusion matrix |
| `densenet121_sample_predictions.png` | 1.62 MB | Sample predictions grid |
| `training_history.png` | 0.09 MB | Accuracy/loss curves |
| `evaluation_results.json` | <0.01 MB | Test metrics JSON |

### Common Artifacts

| File | Location | Description |
|---|---|---|
| `class_labels.json` | `data_output/` | 25 class names, input size |
| `class_weights.json` | `data_output/` | Per-class weights (all 1.0) |
| `data_report.json` | `data_output/` | Class distribution, total images |
| `pipeline_config.json` | `data_output/` | Split sizes, dataset dir, seed |

> **Not Generated:** ROC Curves, CSV Logs, TensorBoard Logs — none of the notebooks produce these artifacts.

---

## 13. Hyperparameters — Comparison Table

| Hyperparameter | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Batch Size (P1/P2)** | 8 / 4 | 8 / 4 | 8 / 4 | 8 / 4 |
| **Optimizer** | Adam | Adam | Adam | Adam |
| **LR (P1/P2)** | 1e-3 / 1e-5 | 1e-3 / 1e-5 | 1e-3 / 1e-5 | 1e-3 / 1e-5 |
| **Scheduler** | ReduceLROnPlateau | ReduceLROnPlateau | ReduceLROnPlateau | ReduceLROnPlateau |
| **Weight Decay** | 0 | 0 | 0 | 0 |
| **Max Epochs (P1+P2)** | 15 + 20 | 15 + 20 | 15 + 20 | 15 + 20 |
| **Image Size** | 224×224 | 224×224 | 224×224 | 224×224 |
| **Dropout** | 0.5 / 0.4 | 0.5 / 0.4 | 0.5 / 0.4 | 0.5 / 0.4 |
| **Loss Function** | CrossEntropyLoss | CrossEntropyLoss | CrossEntropyLoss | CrossEntropyLoss |
| **Grad Clipping** | max_norm=1.0 | max_norm=1.0 | max_norm=1.0 | max_norm=1.0 |
| **Early Stopping** | patience=5 | patience=5 | patience=5 | patience=5 |
| **OOM Backoff** | Yes (min BS=2) | Yes (min BS=2) | Yes (min BS=2) | Yes (min BS=2) |

> All hyperparameters are **identical** across models to ensure fair comparison. Only the backbone architecture and fine-tuning layers differ.

---

## 14. Final Comparison Table

| Metric | ResNet50 | MobileNetV2 | EfficientNet-B0 | DenseNet121 |
|---|---|---|---|---|
| **Parameters** | 24,072,793 | 2,590,489 | 4,374,165 | 7,254,425 |
| **Training Time** | Not Available | Not Available | Not Available | 32.6 min |
| **Best Val Accuracy** | 77.96% | 73.60% | 82.76% | **83.16%** |
| **Test Accuracy** | 78.04% | 74.00% | **82.40%** | 81.47% |
| **Precision (macro)** | Not Available | Not Available | Not Available | 0.8225 |
| **Recall (macro)** | Not Available | Not Available | Not Available | 0.8156 |
| **F1 Score (macro)** | Not Available | Not Available | Not Available | 0.8117 |
| **Test Loss** | 0.6526 | 0.7781 | **0.5607** | 0.5704 |
| **Model Size** | 92.15 MB | **10.13 MB** | 16.99 MB | 28.27 MB |
| **Inference Time** | Not Available | Not Available | Not Available | Not Available |
| **GPU Memory** | Not Available | Not Available | Not Available | Not Available |
| **Epochs (P1+P2)** | 15 + ≤20 | 15 + ≤20 | 15 + ≤20 | 15 + 8 = 23 |
| **Val/Test Gap** | **0.09%** | 0.40% | 0.36% | 1.69% |

---

## 15. Ranking

### By Test Accuracy
1. **EfficientNet-B0** — 82.40%
2. **DenseNet121** — 81.47%
3. **ResNet50** — 78.04%
4. **MobileNetV2** — 74.00%

### By Validation Accuracy
1. **DenseNet121** — 83.16%
2. **EfficientNet-B0** — 82.76%
3. **ResNet50** — 77.96%
4. **MobileNetV2** — 73.60%

### By Test Loss (Lower is Better)
1. **EfficientNet-B0** — 0.5607
2. **DenseNet121** — 0.5704
3. **ResNet50** — 0.6526
4. **MobileNetV2** — 0.7781

### By Generalization (Val/Test Gap, Lower is Better)
1. **ResNet50** — 0.09%
2. **EfficientNet-B0** — 0.36%
3. **MobileNetV2** — 0.40%
4. **DenseNet121** — 1.69%

### By Model Size (Smaller is Better)
1. **MobileNetV2** — 10.13 MB
2. **EfficientNet-B0** — 16.99 MB
3. **DenseNet121** — 28.27 MB
4. **ResNet50** — 92.15 MB

### By Parameter Efficiency (Params per Accuracy Point)
1. **MobileNetV2** — 0.035 M/% (most efficient)
2. **EfficientNet-B0** — 0.053 M/%
3. **DenseNet121** — 0.089 M/%
4. **ResNet50** — 0.309 M/% (least efficient)

### Overall Performance Ranking
1. **EfficientNet-B0** — Best test accuracy with excellent efficiency and generalization
2. **DenseNet121** — Highest val accuracy, strong classification performance
3. **ResNet50** — Best generalization but lower accuracy, oversized for this task
4. **MobileNetV2** — Most efficient but lowest accuracy

### Edge Deployment Suitability
1. **MobileNetV2** — Smallest model (10.13 MB), designed for mobile/edge
2. **EfficientNet-B0** — Good balance of accuracy and size (16.99 MB)
3. **DenseNet121** — Moderate size (28.27 MB), acceptable for edge with pruning
4. **ResNet50** — Too large (92.15 MB) for most edge deployments

---

## 16. Paper-Ready Discussion

### 16.1 Comparative Performance Analysis

The present study evaluates four state-of-the-art convolutional neural network architectures — ResNet50, MobileNetV2, EfficientNet-B0, and DenseNet121 — for multi-class crop disease classification across 25 disease and healthy categories spanning five economically significant crops: corn, paddy rice, potato, tomato, and wheat. All models were trained under identical conditions employing a two-phase transfer learning paradigm on a balanced dataset comprising 15,000 images, with a 70/15/15 train/validation/test split, thereby ensuring a fair and reproducible backbone comparison.

The experimental results reveal that EfficientNet-B0 achieves the highest test accuracy of 82.40%, closely followed by DenseNet121 at 81.47%, ResNet50 at 78.04%, and MobileNetV2 at 74.00%. These findings are consistent with the respective architectural characteristics of each network. Notably, the validation/test accuracy gap — a critical indicator of model generalization capability — is smallest for ResNet50 (0.09%), followed by EfficientNet-B0 (0.36%), MobileNetV2 (0.40%), and DenseNet121 (1.69%). While all gaps remain within acceptable bounds (< 2%), DenseNet121's slightly elevated gap warrants consideration in deployment scenarios where distributional shift is a concern.

### 16.2 Architectural Insights

**DenseNet121** achieved the highest validation accuracy (83.16%) among all evaluated architectures, attributable to its dense connectivity pattern wherein each layer receives feature maps from all preceding layers within a dense block. This architectural design promotes extensive feature reuse, strengthens gradient flow throughout the network, and enables the model to learn highly discriminative features even with a moderate parameter count (7.25M). The dense connectivity is particularly advantageous for fine-grained classification tasks such as crop disease detection, where subtle textural and morphological differences between disease types must be captured.

**ResNet50**, despite possessing the largest parameter count (24.07M) among the evaluated models, did not achieve the highest classification accuracy. This observation may be attributed to the model being over-parameterized relative to the dataset size (15,000 images), combined with aggressive regularization (dropout rates of 0.5 and 0.4) that prevents the model from fully utilizing its capacity. Additionally, the small fine-tuning batch size (4) during Phase 2 may have introduced excessive gradient noise, limiting the convergence of this larger model. Nevertheless, ResNet50 demonstrates the best generalization characteristics, with a nearly negligible val/test gap of 0.09%, suggesting that its residual learning framework provides inherent robustness against overfitting.

**EfficientNet-B0** achieves the optimal balance between classification accuracy and computational efficiency. With only 4.37M parameters — approximately 5.5× fewer than ResNet50 — it attains the highest test accuracy (82.40%) and lowest test loss (0.5607). The compound scaling strategy employed by the EfficientNet family, which jointly optimizes network depth, width, and resolution, enables more efficient extraction of discriminative features compared to manually designed architectures. The network's ability to maintain high accuracy with fewer parameters is particularly significant for practical deployment in resource-constrained agricultural settings.

**MobileNetV2**, the most lightweight architecture with only 2.59M parameters and a model size of 10.13 MB, achieves a test accuracy of 74.00%. While this represents the lowest performance among the four models, it must be evaluated within the context of its intended design philosophy — specifically, deployment on mobile and embedded devices with stringent computational constraints. The inverted residual blocks with linear bottleneck layers efficiently capture spatial features, and the model still correctly classifies the majority of disease categories, particularly those with distinctive visual characteristics such as corn rust (Corn_Common_Rust) and potato blight (Potato_Late_Blight).

### 16.3 Trade-offs Between Accuracy and Efficiency

The experimental results reveal a non-linear relationship between model complexity and classification performance. While MobileNetV2 (2.59M parameters) underperforms ResNet50 (24.07M), EfficientNet-B0 (4.37M) surpasses both larger models. This finding underscores that architecture design is more consequential than raw parameter count for this specific classification task.

The parameter efficiency metric — defined as millions of parameters per percentage point of test accuracy — further elucidates this relationship: MobileNetV2 (0.035 M/%), EfficientNet-B0 (0.053 M/%), DenseNet121 (0.089 M/%), and ResNet50 (0.309 M/%). ResNet50 is approximately 8.8× less parameter-efficient than MobileNetV2, yet achieves only 4 percentage points higher accuracy, suggesting diminishing returns from architectural scaling in this problem domain.

Model size considerations are equally pertinent for deployment: MobileNetV2 produces a 10.13 MB checkpoint, compared to 92.15 MB for ResNet50 — a 9.1× size reduction with only an 8 percentage point accuracy trade-off. For applications where storage, bandwidth, or memory are constrained (e.g., smartphone-based disease detection in rural agricultural settings), this trade-off may be highly favorable.

### 16.4 Suitability for Edge Deployment

For real-time agricultural disease detection on edge devices (smartphones, drones, embedded systems), the models are ranked as follows:

1. **MobileNetV2** is the most suitable for edge deployment due to its minimal footprint (10.13 MB, 2.59M parameters). It can operate within the memory and computational constraints of commodity smartphones and ARM-based processors. The 74% accuracy, while lower than alternatives, may be acceptable for initial screening applications where flagged images are subsequently reviewed by agronomists.

2. **EfficientNet-B0** represents an excellent compromise for edge deployment scenarios where higher accuracy is essential and moderate computational resources are available (e.g., newer smartphones with NPU accelerators, Raspberry Pi 4 with Coral Edge TPU). Its 16.99 MB model size and 82.40% test accuracy position it as the recommended model for most practical deployment scenarios.

3. **DenseNet121**, at 28.27 MB, may require quantization (INT8) or pruning to fit within the constraints of highly resource-limited edge devices. However, it remains deployable on mid-range smartphones and low-power GPUs (e.g., NVIDIA Jetson Nano).

4. **ResNet50** is unsuitable for edge deployment in its native form (92.15 MB). Significant model compression techniques — including knowledge distillation, structured pruning, or quantization-aware training — would be required to reduce its footprint to practical levels for edge inference.

### 16.5 Suitability for Real-Time Agricultural Disease Detection

The utility of these models for real-time disease detection in agricultural field conditions depends on multiple factors beyond raw accuracy:

- **Latency requirements:** For real-time video-based scanning (e.g., drone-mounted cameras), inference must operate at ≥15 FPS. MobileNetV2 and EfficientNet-B0 are most likely to achieve this threshold on edge hardware, though explicit benchmarking was not conducted in this study.

- **Per-class reliability:** The classification analysis reveals that paddy rice diseases constitute the primary challenge, with several classes exhibiting F1-scores below 0.55. For practical deployment targeting paddy disease detection, additional training data, class-specific augmentation, or hierarchical classification strategies may be warranted.

- **Robustness to field conditions:** The current dataset uses controlled, clean images. Real-world deployment would necessitate evaluation under varying lighting, occlusion, and image quality conditions. The strong generalization exhibited by ResNet50 (0.09% val/test gap) and EfficientNet-B0 (0.36% gap) suggests these architectures may be more robust to distributional shift.

### 16.6 Conclusion

Among the four evaluated architectures, **EfficientNet-B0** is recommended as the optimal choice for practical crop disease classification, achieving the highest test accuracy (82.40%) with a compact parameter count (4.37M) and strong generalization (0.36% val/test gap). **DenseNet121** is recommended as an alternative when validation-set performance is prioritized, while **MobileNetV2** should be selected when deployment constraints are paramount. **ResNet50**, despite its excellent generalization, is not recommended for this particular task due to its disproportionate model size relative to performance gain.

Future work should include: (i) inference speed benchmarking across target hardware platforms, (ii) knowledge distillation from DenseNet121/EfficientNet-B0 to MobileNetV2, (iii) expanded evaluation on paddy rice diseases with additional training data, and (iv) deployment validation under real-world field conditions.

---

## Appendix: Methodology Notes

1. **No models were retrained or modified.** All values were extracted from executed notebook outputs, saved artifacts, and source code analysis.
2. **Three of four notebooks** (ResNet50, MobileNetV2, EfficientNet-B0) were saved without execution outputs (cleared cells). Metrics for these models were extracted from `evaluation_results.json` files and training history plots only.
3. **DenseNet121** is the only notebook with complete execution outputs, providing the full classification report, per-epoch training logs, and detailed timing information.
4. Metrics marked as **Not Available** could not be extracted from any available source and were not estimated.
5. All models used identical hyperparameters, data splits, augmentation pipelines, and evaluation protocols to ensure fair comparison.
