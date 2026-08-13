import os
import ssl

# Workaround for Windows SSL bug: "ssl.SSLError: [ASN1: NOT_ENOUGH_DATA]"
# which happens if the Windows Certificate Store contains a corrupted/malformed certificate.
try:
    _orig_load_windows_store_certs = ssl.SSLContext._load_windows_store_certs
    def _patched_load_windows_store_certs(self, storename, purpose):
        try:
            _orig_load_windows_store_certs(self, storename, purpose)
        except Exception:
            pass # Ignore malformed cert store errors
    ssl.SSLContext._load_windows_store_certs = _patched_load_windows_store_certs
except AttributeError:
    pass

os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "300"

from datasets import load_dataset
from pathlib import Path
from PIL import Image
import pandas as pd
import random

# ============================================================
# CONFIG
# ============================================================

OUTPUT_DIR = Path("Test/plantdoc_images")
CSV_PATH = Path("Test/plantdoc_ground_truth.csv")

IMAGES_PER_CLASS = 10
SEED = 42

random.seed(SEED)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# LOAD PLANTDOC
# ============================================================

print("Loading PlantDoc...")

ds = load_dataset("Project-AgML/plant_doc_classification", trust_remote_code=True)

print(ds)
print()

dataset = ds["train"]

print("Number of images:", len(dataset))
print("Features:", dataset.features)
print()

# ============================================================
# PLANTDOC -> AGROWARE CLASS MAPPING
# ============================================================

CLASS_MAPPING = {
    "Corn Gray leaf spot": "Corn_Gray_Leaf_Spot",
    "Corn leaf blight": "Corn_Blight",
    "Corn rust leaf": "Corn_Common_Rust",

    "Potato leaf early blight": "Potato_Early_Blight",
    "Potato leaf late blight": "Potato_Late_Blight",

    "Tomato Early blight leaf": "Tomato_Early_Blight",
    "Tomato leaf late blight": "Tomato_Late_Blight",
    "Tomato leaf mosaic virus": "Tomato_Mosaic_Virus",
    "Tomato leaf yellow virus": "Tomato_Yellow_Leaf_Curl_Virus",
}

# ============================================================
# GET LABEL NAMES
# ============================================================

label_feature = dataset.features["label"]

print("PlantDoc classes:")
for idx, name in enumerate(label_feature.names):
    print(idx, "->", name)
print()

# ============================================================
# FIND DATASET INDICES FOR EACH CLASS
# (FIX: read the label column directly instead of iterating
#  `dataset[i]` per row, which forces PIL image decode on every
#  row just to check a label -- this was the main slowdown)
# ============================================================

all_labels = dataset["label"]  # single fast column read, no image decode

class_indices = {}
missing_classes = []

for plantdoc_name, agroware_name in CLASS_MAPPING.items():

    if plantdoc_name not in label_feature.names:
        print(f"[WARNING] Class not found: {plantdoc_name}")
        missing_classes.append(plantdoc_name)
        continue

    label_id = label_feature.names.index(plantdoc_name)

    indices = [i for i, lbl in enumerate(all_labels) if lbl == label_id]

    if len(indices) == 0:
        print(f"[WARNING] Class '{plantdoc_name}' has 0 examples in dataset")
        continue

    random.shuffle(indices)
    selected = indices[:IMAGES_PER_CLASS]

    if len(selected) < IMAGES_PER_CLASS:
        print(f"[WARNING] Only {len(selected)}/{IMAGES_PER_CLASS} available for '{plantdoc_name}'")

    # FIX: use setdefault + extend instead of plain assignment, so if two
    # PlantDoc class names ever map to the same AgroWare class in the future,
    # indices accumulate instead of silently overwriting each other.
    class_indices.setdefault(agroware_name, []).extend(selected)

    print(
        f"{plantdoc_name:35s} -> "
        f"{agroware_name:35s} "
        f"available={len(indices)}, selected={len(selected)}"
    )

if missing_classes:
    print(f"\n[SUMMARY] {len(missing_classes)} mapped class(es) not found in PlantDoc: {missing_classes}")

# ============================================================
# SAVE IMAGES
# ============================================================

records = []
counter = 1
failed = []

for agroware_class, indices in class_indices.items():
    for dataset_index in indices:
        try:
            example = dataset[dataset_index]
            image = example["image"]

            if not isinstance(image, Image.Image):
                image = Image.fromarray(image)

            image = image.convert("RGB")

            filename = f"plantdoc_{counter:04d}.jpg"
            output_path = OUTPUT_DIR / filename

            image.save(output_path, quality=95)

            records.append({
                "Image": filename,
                "Disease_Class": agroware_class,
                "PlantDoc_Index": dataset_index,
            })

            counter += 1

        except Exception as e:
            # FIX: don't let one corrupt/unreadable image kill the whole run
            print(f"[ERROR] Failed to save index {dataset_index} ({agroware_class}): {e}")
            failed.append((agroware_class, dataset_index, str(e)))

# ============================================================
# SAVE CSV
# ============================================================

df = pd.DataFrame(records)
df.to_csv(CSV_PATH, index=False)

print()
print("=" * 60)
print("DONE")
print("=" * 60)

print("Images saved:", len(df))
if failed:
    print(f"Images failed: {len(failed)}")
print("CSV:", CSV_PATH)
print("Image directory:", OUTPUT_DIR)

print()
print(df["Disease_Class"].value_counts())