"""Evaluate the ORIGINAL 4 backbones on a leak-free subset of the ORIGINAL test split.

No training and no model files are written: each model_output/<m>_pt/agroware_<m>_full.pt is
only loaded and run in eval mode.

Clean subset = original test split (rebuilt exactly: ImageFolder order, random.Random(42).shuffle,
slice 10500 / 2250 / rest) minus, in this order:
  1. test images whose byte-identical duplicate is in the original TRAIN split
  2. extra copies of duplicates within the test split (the first path in sort order is kept)
  3. both files of the Corn_Blight / Corn_Gray_Leaf_Spot label conflict

Outputs: comparison/clean_test_eval.csv (per-class F1, original vs clean) and
         comparison/clean_test_eval.txt (the full printed report).

Usage: venv\\python.exe comparison\\clean_test_eval.py [--threshold 3]
"""

import argparse
import csv
import hashlib
import io
import json
import random
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from pathlib import Path

import torch
import torchvision
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader, Subset
from torchvision import transforms

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "Dataset" / "AgroWare_Balanced"
OUT_CSV = ROOT / "comparison" / "clean_test_eval.csv"
OUT_TXT = ROOT / "comparison" / "clean_test_eval.txt"

OLD_SEED, OLD_TRAIN, OLD_VAL = 42, 10500, 2250  # same constants as compare_results.py
CORN_CONFLICT = {
    "Corn_Blight/Corn_Blight_0540.jpg",
    "Corn_Gray_Leaf_Spot/Corn_Gray_Leaf_Spot_0479.jpg",
}
BACKBONES = {  # key -> (display name, original folder)
    "resnet50": ("ResNet50", "resnet50_pt"),
    "mobilenetv2": ("MobileNetV2", "mobilenetv2_pt"),
    "efficientnetb0": ("EfficientNet-B0", "efficientnetb0_pt"),
    "densenet121": ("DenseNet121", "densenet121_pt"),
}
EVAL_TF = transforms.Compose(
    [  # identical to the notebooks' eval_transform
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


def build_clean_subset(ds):
    rel = [Path(p).relative_to(DATASET_DIR).as_posix() for p, _ in ds.samples]
    idx = list(range(len(ds)))
    random.Random(OLD_SEED).shuffle(idx)
    train_idx, val_idx, test_idx = (
        idx[:OLD_TRAIN],
        idx[OLD_TRAIN : OLD_TRAIN + OLD_VAL],
        idx[OLD_TRAIN + OLD_VAL :],
    )

    md5 = {}
    for i in train_idx + val_idx + test_idx:
        md5[i] = hashlib.md5(Path(ds.samples[i][0]).read_bytes()).hexdigest()
    train_md5 = {md5[i] for i in train_idx}
    val_md5 = {md5[i] for i in val_idx}

    removed = Counter()
    step1 = []
    for i in test_idx:
        if md5[i] in train_md5:
            removed["1. duplicate of an original TRAIN image"] += 1
        else:
            step1.append(i)
    by_hash = defaultdict(list)
    for i in step1:
        by_hash[md5[i]].append(i)
    step2 = []
    for group in by_hash.values():
        keep = min(group, key=lambda i: rel[i])
        step2.append(keep)
        removed["2. extra copy of a within-test duplicate"] += len(group) - 1
    clean = []
    for i in sorted(step2, key=lambda i: rel[i]):
        if rel[i] in CORN_CONFLICT:
            removed["3. corn label-conflict file"] += 1
        else:
            clean.append(i)
    info = {
        "clean_test_images_with_duplicate_in_original_VAL": sum(
            md5[i] in val_md5 for i in clean
        )
    }
    return test_idx, clean, removed, info, rel


def predict(model, ds, indices, device):
    loader = DataLoader(
        Subset(ds, indices), batch_size=32, shuffle=False, num_workers=0
    )
    preds = []
    with torch.no_grad():
        for x, _ in loader:
            preds += model(x.to(device)).argmax(1).cpu().tolist()
    return dict(zip(indices, preds))


def metrics(y_true, y_pred, n_classes):
    labels = list(range(n_classes))
    return dict(
        acc=accuracy_score(y_true, y_pred),
        macro_f1=f1_score(
            y_true, y_pred, labels=labels, average="macro", zero_division=0
        ),
        per_class=f1_score(
            y_true, y_pred, labels=labels, average=None, zero_division=0
        ).tolist(),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--threshold",
        type=float,
        default=3.0,
        help="flag F1 drops larger than this (points)",
    )
    args = ap.parse_args()

    ds = torchvision.datasets.ImageFolder(str(DATASET_DIR), transform=EVAL_TF)
    names = ds.classes
    test_idx, clean_idx, removed, info, rel = build_clean_subset(ds)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    results = {}
    for key, (disp, folder) in BACKBONES.items():
        ckpt = ROOT / "model_output" / folder / f"agroware_{key}_full.pt"
        print(
            f"evaluating {disp} ({ckpt.relative_to(ROOT)}) ...",
            file=sys.stderr,
            flush=True,
        )
        model = torch.load(
            ckpt, map_location=device, weights_only=False
        )  # read-only, never saved
        model.eval()
        pred = predict(
            model, ds, test_idx, device
        )  # one pass; clean subset is a subset of test
        del model
        if device == "cuda":
            torch.cuda.empty_cache()
        y = {i: ds.samples[i][1] for i in test_idx}
        results[key] = {
            "orig": metrics(
                [y[i] for i in test_idx], [pred[i] for i in test_idx], len(names)
            ),
            "clean": metrics(
                [y[i] for i in clean_idx], [pred[i] for i in clean_idx], len(names)
            ),
        }
        recorded = json.loads(
            (ROOT / "model_output" / folder / "evaluation_results.json").read_text()
        )
        results[key]["recorded_acc"] = recorded.get("test_accuracy")

    buf = io.StringIO()
    with redirect_stdout(buf):
        print(
            "=== Original models on a leak-free subset of the ORIGINAL test split ==="
        )
        print(
            f"Original test split : {len(test_idx)} images (seed {OLD_SEED}, sizes {OLD_TRAIN}/{OLD_VAL}/rest)"
        )
        for reason, n in sorted(removed.items()):
            print(f"  removed  {n:5d}  {reason}")
        print(f"  removed  {sum(removed.values()):5d}  total")
        print(f"Clean test subset   : {len(clean_idx)} images")
        print(
            f"  (info: {info['clean_test_images_with_duplicate_in_original_VAL']} clean test images still have a "
            "byte-identical copy in the original VAL split; val was used only for early stopping/LR, not kept)"
        )
        orig_counts = Counter(ds.samples[i][1] for i in test_idx)
        clean_counts = Counter(ds.samples[i][1] for i in clean_idx)

        print(
            f"\n{'Backbone':16s} {'Acc orig':>9s} {'Acc clean':>10s} {'Δ':>7s}   {'mF1 orig':>9s} {'mF1 clean':>10s} {'Δ':>7s}   check"
        )
        for key, (disp, _) in BACKBONES.items():
            o, c = results[key]["orig"], results[key]["clean"]
            rec = results[key]["recorded_acc"]
            check = (
                "orig acc matches record"
                if rec is not None and abs(o["acc"] - rec) < 0.005
                else f"MISMATCH vs {rec}"
            )
            print(
                f"{disp:16s} {100 * o['acc']:9.2f} {100 * c['acc']:10.2f} {100 * (c['acc'] - o['acc']):+7.2f}   "
                f"{100 * o['macro_f1']:9.2f} {100 * c['macro_f1']:10.2f} {100 * (c['macro_f1'] - o['macro_f1']):+7.2f}   {check}"
            )

        print(
            f"\n=== Per-class F1: orig → clean (Δ points); '!!' = drop > {args.threshold:g} ==="
        )
        print(
            f"{'Class':32s} {'n orig→clean':>13s}"
            + "".join(f" {BACKBONES[k][0]:>24s}" for k in BACKBONES)
        )
        flags, rows = [], []
        for ci, cname in enumerate(names):
            line = f"{cname:32s} {orig_counts[ci]:6d}→{clean_counts[ci]:<6d}"
            row = {
                "class": cname,
                "n_test_orig": orig_counts[ci],
                "n_test_clean": clean_counts[ci],
            }
            for key, (disp, _) in BACKBONES.items():
                of, cf = (
                    results[key]["orig"]["per_class"][ci],
                    results[key]["clean"]["per_class"][ci],
                )
                d = 100 * (cf - of)
                mark = "!!" if -d > args.threshold else "  "
                if mark == "!!":
                    flags.append((disp, cname, of, cf))
                line += f"  {100 * of:6.2f}→{100 * cf:6.2f} {d:+6.2f}{mark}"
                row.update(
                    {
                        f"{key}_f1_orig": round(of, 4),
                        f"{key}_f1_clean": round(cf, 4),
                        f"{key}_delta_pts": round(d, 2),
                    }
                )
            rows.append(row)
            print(line)
        overall = {
            "class": "_overall_accuracy",
            "n_test_orig": len(test_idx),
            "n_test_clean": len(clean_idx),
        }
        mf1 = {
            "class": "_macro_f1",
            "n_test_orig": len(test_idx),
            "n_test_clean": len(clean_idx),
        }
        for key in BACKBONES:
            o, c = results[key]["orig"], results[key]["clean"]
            overall.update(
                {
                    f"{key}_f1_orig": round(o["acc"], 4),
                    f"{key}_f1_clean": round(c["acc"], 4),
                    f"{key}_delta_pts": round(100 * (c["acc"] - o["acc"]), 2),
                }
            )
            mf1.update(
                {
                    f"{key}_f1_orig": round(o["macro_f1"], 4),
                    f"{key}_f1_clean": round(c["macro_f1"], 4),
                    f"{key}_delta_pts": round(100 * (c["macro_f1"] - o["macro_f1"]), 2),
                }
            )
        rows += [overall, mf1]

        print(f"\n=== Per-class F1 drops > {args.threshold:g} points ===")
        if not flags:
            print("none")
        for disp, cname, of, cf in sorted(flags, key=lambda t: t[3] - t[2]):
            print(
                f"  {disp:16s} {cname:32s} {100 * of:6.2f} → {100 * cf:6.2f}  ({100 * (cf - of):+.2f})"
            )
        print(
            "\nNote: classes that lost many test images (potato, Wheat_Healthy) have small clean test sets, "
            "so their per-class F1 is noisier than the rest."
        )

    report = buf.getvalue()
    print(report)
    OUT_TXT.write_text(report, encoding="utf-8")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {OUT_CSV.relative_to(ROOT)} and {OUT_TXT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
