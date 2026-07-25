# AgroWare — Crop Disease Classification (PyTorch)

A multi-backbone deep learning pipeline for multi-class crop disease classification using PyTorch and Transfer Learning. This repository trains and compares four state-of-the-art architectures (ResNet50, MobileNetV2, EfficientNet-B0, and DenseNet121) across a balanced dataset of 25 classes representing various crop types and diseases.

---

## 📂 Project Structure

```
AgrowareV2/
│
├── .gitignore                       # Git ignore configurations (datasets, virtual environments, .pt weights, caches)
├── requirements.txt                 # Project dependencies
├── README.md                        # Project documentation (this file)
│
├── Model_training/                  # Training pipelines and preprocessing notebooks
│   ├── data_cleaning.ipynb          # Preprocessing and dataset balancing config generator
│   ├── resnet_training_pytorch (3).ipynb # ResNet50 training pipeline
│   ├── mobilenetv2_training_pytorch.ipynb# MobileNetV2 training pipeline
│   ├── efficientnetb0_training_pytorch.ipynb # EfficientNet-B0 training pipeline
│   └── densenet121_training_pytorch.ipynb # DenseNet121 training pipeline (fully executed)
│
├── Dataset/
│   └── AgroWare_Balanced/           # Balanced image dataset (one folder per class, 600 images/class, 15,000 total)
│
├── data_output/                     # Data configuration outputs from data_cleaning.ipynb
│   ├── class_labels.json            # 25 Class names mapped to IDs
│   ├── class_weights.json           # Class weighting configurations (all 1.0)
│   ├── data_report.json             # Dataset size and distribution report
│   └── pipeline_config.json         # Data pipeline configuration (batch size, image size, dataset split)
│
├── model_output/                    # Trained model weights & local evaluation artifacts
│   ├── resnet50_pt/                 # ResNet50 model weights, confusion matrix, and training curves
│   ├── mobilenetv2_pt/              # MobileNetV2 model weights, confusion matrix, and training curves
│   ├── efficientnetb0_pt/           # EfficientNet-B0 model weights, confusion matrix, and training curves
│   └── densenet121_pt/              # DenseNet121 model weights, confusion matrix, and training curves
│
└── comparison/                      # Multi-model benchmarking reports and statistics
    ├── Model_Comparison_Report.md   # Extensive comparative analysis report (Markdown)
    ├── Model_Comparison_Report.pdf  # PDF copy of the comparison report
    ├── metrics_summary.csv          # Summary of val/test accuracies, losses, and size details
    ├── training_time_summary.csv    # Training phase times and epoch counts
    ├── hyperparameter_summary.csv   # Complete configuration mapping for all architectures
    ├── model_ranking.csv            # Performance, size, and suitability rankings
    └── generate_pdf.py              # Helper utility script to export the markdown report to PDF
```

---

## ⚙️ Setup and Installation

1. **Clone the Repository** and navigate to the project directory:
   ```bash
   git clone <repository_url>
   cd AgrowareV2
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
   pip install -r requirements.txt
   # For compiling the PDF report (requires fpdf2 and markdown):
   pip install markdown fpdf2
   ```

---

## 🔄 Workflow

1. **Data Cleaning & Balancing**:
   Run `Model_training/data_cleaning.ipynb`. This notebook processes the raw image folder structure in `Dataset/AgroWare_Balanced/`, maps class distributions, and creates configuration metadata files inside `data_output/`.

2. **Model Training**:
   Run any of the training notebooks located in `Model_training/`. The pipelines use PyTorch and execute training in two distinct phases:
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
| **Test Accuracy** | 78.04% | 74.00% | **82.40%** | 81.47% |
| **Test Loss** | 0.6526 | 0.7781 | **0.5607** | 0.5704 |
| **Validation/Test Gap** | **0.09%** | 0.40% | 0.36% | 1.69% |

### Core Takeaways:
- **EfficientNet-B0** achieved the highest test accuracy (**82.40%**) with excellent computational efficiency (4.37M parameters).
- **DenseNet121** achieved the highest validation accuracy (**83.16%**), showing excellent representation learning through dense connectivity.
- **ResNet50** demonstrated the lowest generalization gap (**0.09%**), highlighting its structural resilience, though it is considerably larger in footprint.
- **MobileNetV2** is ideal for deployment on edge and resource-constrained devices, maintaining a compact weight footprint of only **10.13 MB**.

For a detailed analysis of hyperparameters, class-wise performance, confusion matrices, and deployability discussions, refer to [comparison/Model_Comparison_Report.md](file:///d:/AgrowareV2/comparison/Model_Comparison_Report.md).
