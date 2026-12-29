"""Original (leaky split) vs v3 leak-free results for the 4 backbones.

Usage (from anywhere, with the project venv):
    venv\\python.exe comparison\\compare_results.py [--threshold 3] [--recompute-old]

ORIGINAL results: the original runs saved test accuracy (and only some saved macro-F1), but
none saved per-class F1 in a usable form. So the script re-evaluates each original model
(model_output/<m>_pt/agroware_<m>_full.pt) once on the ORIGINAL test split, rebuilt exactly as
the old notebooks did (ImageFolder order, random.Random(42).shuffle, slice 10500/2250/rest).
It checks the result against the accuracy recorded in evaluation_results.json and caches it in
model_output_v3_leakfree/_original_baseline/. The original model folders are only read.

NEW results: model_output_v3_leakfree/<m>/evaluation_results.json + classification_report.json,
written by the updated notebooks.

Note: the two test sets differ (the original one contained images duplicated in train), so the
drop measures the leak's inflation plus a small change in test-set composition.
"""

import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "Dataset" / "AgroWare_Balanced"
NEW_ROOT = ROOT / "model_output_v3_leakfree"
CACHE_DIR = NEW_ROOT / "_original_baseline"

# The original split, frozen here: pipeline_config.json will change once data_cleaning is re-run.
OLD_SEED, OLD_TRAIN, OLD_VAL = 42, 10500, 2250

BACKBONES = {  # key -> (display name, original folder, new folder)
    "resnet50": ("ResNet50", "resnet50_pt", "resnet50"),
    "mobilenetv2": ("MobileNetV2", "mobilenetv2_pt", "mobilenetv2"),
    "efficientnetb0": ("EfficientNet-B0", "efficientnetb0_pt", "efficientnetb0"),
    "densenet121": ("DenseNet121", "densenet121_pt", "densenet121"),
}


def class_names():
    return json.loads((ROOT / "data_output" / "class_labels.json").read_text())[
        "class_names"
    ]


def recompute_original(key, old_dir):
    """Evaluate the original full-model checkpoint on the original test split → report dict."""
    import torch
    import torchvision
    from sklearn.metrics import classification_report
    from torch.utils.data import DataLoader, Subset
    from torchvision import transforms

    ckpt = old_dir / f"agroware_{key}_full.pt"
    if not ckpt.exists():
        return None
    tf = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    ds = torchvision.datasets.ImageFolder(str(DATASET_DIR), transform=tf)
    idx = list(range(len(ds)))
    random.Random(OLD_SEED).shuffle(idx)
    test_idx = idx[OLD_TRAIN + OLD_VAL :]
    loader = DataLoader(
        Subset(ds, test_idx), batch_size=32, shuffle=False, num_workers=0
    )

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = torch.load(
        ckpt, map_location=device, weights_only=False
    )  # own checkpoint, trusted
    model.eval()
    y_true, y_pred = [], []
    with torch.no_grad():
        for x, y in loader:
            y_pred += model(x.to(device)).argmax(1).cpu().tolist()
            y_true += y.tolist()
    names = ds.classes
    return classification_report(
        y_true,
        y_pred,
        labels=list(range(len(names))),
        target_names=names,
        digits=4,
        output_dict=True,
        zero_division=0,
    )


def original_metrics(key, old_folder, force):
    old_dir = ROOT / "model_output" / old_folder
    cache = CACHE_DIR / f"{key}_original_test_report.json"
    if cache.exists() and not force:
        report = json.loads(cache.read_text())
    else:
        print(
            f"  re-evaluating original {key} on the original test split ...", flush=True
        )
        report = recompute_original(key, old_dir)
        if report is None:
            return None
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(report, indent=2))
    recorded = {}
    if (old_dir / "evaluation_results.json").exists():
        recorded = json.loads((old_dir / "evaluation_results.json").read_text())
    return dict(
        acc=report["accuracy"],
        macro_f1=report["macro avg"]["f1-score"],
        per_class={c: report[c]["f1-score"] for c in class_names() if c in report},
        recorded_acc=recorded.get("test_accuracy"),
    )


def new_metrics(new_folder):
    d = NEW_ROOT / new_folder
    ev, rep = d / "evaluation_results.json", d / "classification_report.json"
    if not (ev.exists() and rep.exists()):
        return None
    e, r = json.loads(ev.read_text()), json.loads(rep.read_text())
    return dict(
        acc=e["test_accuracy"],
        macro_f1=r["macro avg"]["f1-score"],
        per_class={c: r[c]["f1-score"] for c in class_names() if c in r},
    )


def pts(x):
    return f"{100 * x:6.2f}" if x is not None else "     -"


def delta(a, b):
    return f"{100 * (b - a):+6.2f}" if a is not None and b is not None else "     -"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--threshold",
        type=float,
        default=3.0,
        help="flag per-class F1 drops larger than this (points)",
    )
    ap.add_argument(
        "--recompute-old",
        action="store_true",
        help="ignore the cached original-model evaluation",
    )
    args = ap.parse_args()

    old, new = {}, {}
    for key, (_, old_folder, new_folder) in BACKBONES.items():
        old[key] = original_metrics(key, old_folder, args.recompute_old)
        new[key] = new_metrics(new_folder)

    # ---- overall
    print(
        "\n=== Test metrics: ORIGINAL (leaky split) vs V3 (leak-free) — percentage points ==="
    )
    print(
        f"{'Backbone':16s} {'Acc old':>8s} {'Acc new':>8s} {'Δ':>7s}   {'mF1 old':>8s} {'mF1 new':>8s} {'Δ':>7s}   check"
    )
    for key, (disp, *_) in BACKBONES.items():
        o, n = old[key], new[key]
        oa, na = (o or {}).get("acc"), (n or {}).get("acc")
        of, nf = (o or {}).get("macro_f1"), (n or {}).get("macro_f1")
        check = ""
        if o and o["recorded_acc"] is not None:
            ok = abs(o["acc"] - o["recorded_acc"]) < 0.005
            check = (
                "recomputed old acc matches record"
                if ok
                else f"MISMATCH vs recorded {o['recorded_acc']:.4f}"
            )
        if n is None:
            check += ("; " if check else "") + "v3 not run yet"
        print(
            f"{disp:16s} {pts(oa)}   {pts(na)}  {delta(oa, na)}   {pts(of)}   {pts(nf)}  {delta(of, nf)}   {check}"
        )

    # ---- per class
    names = class_names()
    keys = list(BACKBONES)
    print(
        f"\n=== Per-class F1 (old → new, Δ points); '!!' = drop > {args.threshold:g} points ==="
    )
    header = f"{'Class':32s}" + "".join(f" {BACKBONES[k][0]:>22s}" for k in keys)
    print(header)
    flags, rows = [], []
    for c in names:
        line = f"{c:32s}"
        row = {"class": c}
        for k in keys:
            of = (old[k] or {}).get("per_class", {}).get(c)
            nf = (new[k] or {}).get("per_class", {}).get(c)
            mark = "  "
            if of is not None and nf is not None and 100 * (of - nf) > args.threshold:
                mark = "!!"
                flags.append((BACKBONES[k][0], c, of, nf))
            line += f" {pts(of)}→{pts(nf)} {delta(of, nf)}{mark}"[:23].rjust(23)
            row[f"{k}_old"], row[f"{k}_new"] = of, nf
        rows.append(row)
        print(line)

    print(f"\n=== Classes whose F1 dropped more than {args.threshold:g} points ===")
    if not any(new.values()):
        print(
            "(no v3 results yet — run the 4 updated notebooks, then re-run this script)"
        )
    elif not flags:
        print("none")
    for disp, c, of, nf in sorted(flags, key=lambda t: t[3] - t[2]):
        print(
            f"  {disp:16s} {c:32s} {100 * of:6.2f} → {100 * nf:6.2f}  ({100 * (nf - of):+.2f})"
        )

    out = ROOT / "comparison" / "leakfree_vs_original.csv"
    import csv

    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nPer-class table saved → {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
