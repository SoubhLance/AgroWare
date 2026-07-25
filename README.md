# AgroWare — Crop Disease Classification

Multi-backbone deep learning pipeline for crop disease classification using transfer learning.

---

## Project Structure

```
AgrowareV2/
│
├── data_cleaning.ipynb              # Dataset analysis, preprocessing & cache generation
├── mobilenet_training.ipynb         # MobileNetV2 training pipeline
├── resnet_training.ipynb            # ResNet50 training pipeline
├── efficientnet_training.ipynb      # EfficientNetB0 training pipeline (future)
├── densenet_training.ipynb          # DenseNet121 training pipeline (future)
│
├── Dataset/
│   └── AgroWare_Balanced/           # Balanced dataset (one subfolder per class)
│
├── dataset_cache/                   # tf.data disk cache — shared across all backbones
│   ├── train_cache/
│   ├── val_cache/
│   └── test_cache/
│
├── data_output/                     # Outputs from data_cleaning.ipynb
│   ├── class_labels.json
│   ├── class_weights.json
│   ├── data_report.json
│   └── pipeline_config.json
│
├── model_output/                    # Per-backbone model artefacts
│   ├── mobilenetv2/
│   ├── resnet50/
│   ├── efficientnetb0/              # future
│   └── densenet121/                 # future
│
├── comparison/                      # Cross-backbone comparison outputs
│   ├── backbone_comparison_table.json
│   └── backbone_comparison_chart.png
│
├── requirements.txt
└── README.md
```

---

## Setup

```bash
pip install -r requirements.txt
```

---

## Workflow

1. **Data Cleaning** — Run `data_cleaning.ipynb` first.  
   Generates `data_output/` JSONs and populates `dataset_cache/`.

2. **Backbone Training** — Run any of the `*_training.ipynb` notebooks.  
   Each notebook reads shared cache + config and writes to its own `model_output/<backbone>/` folder.

3. **Comparison** — After training multiple backbones, generate the cross-backbone comparison report in `comparison/`.

---

## Dataset

- Source: `Dataset/AgroWare_Balanced/`
- Each subdirectory is a class label (e.g. `Corn_Blight/`, `Wheat_Rust/`, …)
- Images are balanced across classes before training.

---

## Supported Backbones

| Backbone       | Notebook                        | Status   |
|----------------|---------------------------------|----------|
| MobileNetV2    | `mobilenet_training.ipynb`      | ✅ Active |
| ResNet50       | `resnet_training.ipynb`         | ✅ Active |
| EfficientNetB0 | `efficientnet_training.ipynb`   | 🔜 Future |
| DenseNet121    | `densenet_training.ipynb`       | 🔜 Future |
