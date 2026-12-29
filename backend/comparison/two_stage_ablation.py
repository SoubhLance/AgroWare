"""Two-stage ablation (inference only): lesion detector v2 + original EfficientNet-B0 on paddy.

Image set: the 10 Paddy_* classes of the leak-free clean test subset (same subset as
comparison/clean_test_eval.py). Paddy_Blast and Paddy_Brown_Spot are the detector's classes; the
other 8 paddy classes act as negatives (the detector should find nothing / not override them).

  Baseline  EfficientNet-B0 on the whole image (recomputed here on the same paddy-only image set).
  A         Detector v2 (conf >= 0.25). Highest-confidence box of any class, padded by 15 % of its
            width/height on each side, cropped and classified by EfficientNet-B0.
            Images with no box fall back to the whole-image prediction.
  B         Baseline prediction, overridden by the detector when its best paddy_blast/paddy_brown_spot
            box has conf >= 0.5 (-> Paddy_Blast / Paddy_Brown_Spot).

Hit rate = fraction of images with any box at conf >= 0.25 (per true class).
F1 is computed over the paddy images only, with the classifier's full 25-class output, so a
paddy image predicted as a non-paddy class counts as a miss for its class.

No model files are written. Outputs: comparison/two_stage_ablation.md,
comparison/two_stage_examples.png, comparison/two_stage_ablation_preds.csv.

Usage: venv\\python.exe -X utf8 comparison\\two_stage_ablation.py
"""

import csv
import random
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import torch
import torchvision
from PIL import Image
from sklearn.metrics import f1_score
from ultralytics import YOLO

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean_test_eval import DATASET_DIR, EVAL_TF, ROOT, build_clean_subset  # noqa: E402

CLS_CKPT = (
    ROOT / "model_output" / "efficientnetb0_pt" / "agroware_efficientnetb0_full.pt"
)
DET_CKPT = ROOT / "models" / "yolo" / "lesion" / "yolo26s_lesion_v2_best.pt"
DET_IMGSZ = 1024  # v2 training size
DET_CONF = 0.25
OVERRIDE_CONF = 0.5
PAD = 0.15
DET_TO_CLS = {"paddy_blast": "Paddy_Blast", "paddy_brown_spot": "Paddy_Brown_Spot"}
OUT_MD = ROOT / "comparison" / "two_stage_ablation.md"
OUT_PNG = ROOT / "comparison" / "two_stage_examples.png"
OUT_GAP = ROOT / "comparison" / "two_stage_domain_gap.png"
OUT_CSV = ROOT / "comparison" / "two_stage_ablation_preds.csv"
SHORT = lambda n: n.replace("Paddy_", "").replace("Bacterial_", "Bact_")  # noqa: E731


def pad_crop(img, xyxy):
    x1, y1, x2, y2 = xyxy
    pw, ph = PAD * (x2 - x1), PAD * (y2 - y1)
    W, H = img.size
    box = (max(0, x1 - pw), max(0, y1 - ph), min(W, x2 + pw), min(H, y2 + ph))
    return img.crop(tuple(round(v) for v in box)), box


def main():
    ds = torchvision.datasets.ImageFolder(str(DATASET_DIR), transform=EVAL_TF)
    names = ds.classes
    _, clean_idx, *_ = build_clean_subset(ds)
    paddy = [i for i in clean_idx if names[ds.samples[i][1]].startswith("Paddy_")]
    paddy_classes = sorted({ds.samples[i][1] for i in paddy})
    print(f"paddy clean-test images: {len(paddy)}", file=sys.stderr)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    clf = torch.load(
        CLS_CKPT, map_location=device, weights_only=False
    ).eval()  # read-only
    det = YOLO(str(DET_CKPT))
    det_names = det.names

    def classify(pil_images):
        x = torch.stack([EVAL_TF(im) for im in pil_images]).to(device)
        with torch.no_grad():
            return clf(x).argmax(1).cpu().tolist()

    rows = []
    for n, i in enumerate(paddy):
        path, y = ds.samples[i]
        img = Image.open(path).convert("RGB")
        r = det.predict(
            img,
            imgsz=DET_IMGSZ,
            conf=DET_CONF,
            device=0 if device == "cuda" else "cpu",
            verbose=False,
        )[0]
        boxes = [
            (float(c), det_names[int(k)], [float(v) for v in xy])
            for c, k, xy in zip(
                r.boxes.conf.cpu(), r.boxes.cls.cpu(), r.boxes.xyxy.cpu()
            )
        ]
        boxes.sort(key=lambda b: -b[0])
        base = classify([img])[0]
        if boxes:
            crop, crop_box = pad_crop(img, boxes[0][2])
            a = classify([crop])[0]
        else:
            crop_box, a = None, base
        paddy_boxes = [b for b in boxes if b[1] in DET_TO_CLS]
        if paddy_boxes and paddy_boxes[0][0] >= OVERRIDE_CONF:
            b_pred = names.index(DET_TO_CLS[paddy_boxes[0][1]])
        else:
            b_pred = base
        rows.append(
            dict(
                idx=i,
                path=path,
                y=y,
                base=base,
                a=a,
                b=b_pred,
                boxes=boxes,
                crop_box=crop_box,
            )
        )
        if n % 100 == 0:
            print(f"  {n}/{len(paddy)}", file=sys.stderr, flush=True)

    # ---- metrics
    yt = [r["y"] for r in rows]
    f1 = {
        v: f1_score(
            yt,
            [r[v] for r in rows],
            labels=paddy_classes,
            average=None,
            zero_division=0,
        )
        for v in ("base", "a", "b")
    }
    acc = {v: sum(r[v] == r["y"] for r in rows) / len(rows) for v in ("base", "a", "b")}
    n_by = Counter(yt)
    hit = Counter(r["y"] for r in rows if r["boxes"])
    hit_override = Counter(
        r["y"]
        for r in rows
        if any(b[1] in DET_TO_CLS and b[0] >= OVERRIDE_CONF for b in r["boxes"])
    )
    blast, brown = names.index("Paddy_Blast"), names.index("Paddy_Brown_Spot")
    target = {blast, brown}
    det_top_correct = Counter(
        r["y"]
        for r in rows
        if r["y"] in target
        and r["boxes"]
        and DET_TO_CLS.get(r["boxes"][0][1]) == names[r["y"]]
    )
    b_changed = [r for r in rows if r["b"] != r["base"]]
    b_fixed = sum(r["b"] == r["y"] for r in b_changed)
    b_broke = sum(r["base"] == r["y"] for r in b_changed)
    a_changed = [r for r in rows if r["a"] != r["base"]]
    a_fixed = sum(r["a"] == r["y"] for r in a_changed)
    a_broke = sum(r["base"] == r["y"] for r in a_changed)

    # ---- markdown
    def p(x):
        return f"{100 * x:.1f}"

    L = [
        "# Two-stage ablation — lesion detector v2 + EfficientNet-B0 (paddy, clean test)",
        "",
        "Generated by `comparison/two_stage_ablation.py` (inference only; no model trained or modified).",
        "",
        f"- **Images:** the {len(rows)} paddy images of the leak-free clean test subset "
        "(`comparison/clean_test_eval.py`). Paddy_Blast and Paddy_Brown_Spot are the detector's classes; "
        "the 8 other paddy classes are negatives.",
        "- **Classifier:** original `model_output/efficientnetb0_pt/agroware_efficientnetb0_full.pt` (25-class output; "
        "a paddy image predicted as another crop counts as a miss).",
        f"- **Detector:** `models/yolo/lesion/yolo26s_lesion_v2_best.pt`, imgsz {DET_IMGSZ}, conf ≥ {DET_CONF}.",
        "- **Baseline:** classifier on the whole image, recomputed on this paddy-only image set. Per-class F1 differs "
        "slightly from `clean_test_eval.csv` because false positives from non-paddy images are not in this set.",
        f"- **A:** highest-confidence box (any class), +{int(PAD * 100)} % padding per side, crop classified by the "
        f"classifier. Images with no box keep the whole-image prediction ({len(rows) - sum(hit.values())} images).",
        f"- **B:** whole-image prediction, overridden by the detector when its best paddy_blast / paddy_brown_spot "
        f"box has conf ≥ {OVERRIDE_CONF}.",
        "",
        "## Per-class F1 (%)",
        "",
        "| Class | n | Baseline | A (crop) | Δ A | B (override) | Δ B |",
        "|---|---|---|---|---|---|---|",
    ]
    for k, c in enumerate(paddy_classes):
        fb, fa, fbb = f1["base"][k], f1["a"][k], f1["b"][k]
        bold = "**" if c in target else ""
        L.append(
            f"| {bold}{names[c]}{bold} | {n_by[c]} | {p(fb)} | {p(fa)} | {100 * (fa - fb):+.1f} | {p(fbb)} | {100 * (fbb - fb):+.1f} |"
        )
    mf = {v: f1[v].mean() for v in f1}
    L += [
        f"| *macro F1 (10 paddy)* | {len(rows)} | {p(mf['base'])} | {p(mf['a'])} | {100 * (mf['a'] - mf['base']):+.1f} | {p(mf['b'])} | {100 * (mf['b'] - mf['base']):+.1f} |",
        f"| *accuracy* | {len(rows)} | {p(acc['base'])} | {p(acc['a'])} | {100 * (acc['a'] - acc['base']):+.1f} | {p(acc['b'])} | {100 * (acc['b'] - acc['base']):+.1f} |",
        "",
        f"Predictions changed vs baseline — A: {len(a_changed)} ({a_fixed} fixed, {a_broke} broken); "
        f"B: {len(b_changed)} ({b_fixed} fixed, {b_broke} broken).",
        "",
        "## Detector behaviour per true class",
        "",
        f"| Class | n | Hit rate (any box ≥ {DET_CONF}) | Override fired (blast/brown ≥ {OVERRIDE_CONF}) | Top box = true class |",
        "|---|---|---|---|---|",
    ]
    for c in paddy_classes:
        top = f"{p(det_top_correct[c] / n_by[c])} %" if c in target else "–"
        L.append(
            f"| {names[c]} | {n_by[c]} | {p(hit[c] / n_by[c])} % | {p(hit_override[c] / n_by[c])} % | {top} |"
        )
    tot_t = sum(n_by[c] for c in target)
    tot_n = len(rows) - tot_t
    L += [
        f"| *blast + brown spot* | {tot_t} | {p(sum(hit[c] for c in target) / tot_t)} % | "
        f"{p(sum(hit_override[c] for c in target) / tot_t)} % | {p(sum(det_top_correct.values()) / tot_t)} % |",
        f"| *8 negative classes* | {tot_n} | {p(sum(hit[c] for c in paddy_classes if c not in target) / tot_n)} % | "
        f"{p(sum(hit_override[c] for c in paddy_classes if c not in target) / tot_n)} % | – |",
        f"| *all paddy* | {len(rows)} | {p(sum(hit.values()) / len(rows))} % | {p(sum(hit_override.values()) / len(rows))} % | – |",
        "",
        "Hit rate on the negative classes is the detector's false-alarm rate on other paddy diseases / healthy leaves.",
        "",
        f"Example figure: `comparison/two_stage_examples.png`. Per-image predictions: `comparison/{OUT_CSV.name}`.",
        "",
        "## Why the detector barely fires",
        "",
        "Sanity check (same code path): on 60 RLDDv2 test images the detector returns a box in 55 % of images "
        "(45 % at imgsz 640). On 120 AgroWare blast/brown-spot images it returns none at imgsz 1024, 640 or 256 "
        "with conf 0.25, and 0–3 % even at conf 0.05. So this is not a pipeline bug: AgroWare paddy images are "
        "wide canopy shots in which lesions are a few pixels, while RLDDv2 boxes are lesions on close-up "
        "leaves (see `comparison/two_stage_domain_gap.png`).",
        "",
        "Conclusion: with this detector, the two-stage pipeline is effectively the baseline on AgroWare paddy "
        "(A changes 3 of 898 predictions, B changes none). A gain would need detector training data from "
        "the AgroWare/Paddy Doctor domain (lesion boxes on canopy images) or close-up capture at inference time.",
        "",
        "## Caveats",
        "",
        f"- Domain shift: the detector was trained on RLDDv2 (Roboflow 640 px field photos); AgroWare paddy images "
        f"are 256×256 (Paddy Doctor-style), upscaled to {DET_IMGSZ} for detection.",
        "- The classifier was trained on whole images, so a lesion crop is out of distribution for it (variant A).",
        "- Each class has ~80–100 test images; F1 differences of a few points are within noise.",
        "",
    ]
    OUT_MD.write_text("\n".join(L), encoding="utf-8")

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "file",
                "true",
                "baseline",
                "A",
                "B",
                "n_boxes",
                "top_box_class",
                "top_box_conf",
            ]
        )
        for r in rows:
            w.writerow(
                [
                    Path(r["path"]).relative_to(DATASET_DIR).as_posix(),
                    names[r["y"]],
                    names[r["base"]],
                    names[r["a"]],
                    names[r["b"]],
                    len(r["boxes"]),
                    r["boxes"][0][1] if r["boxes"] else "",
                    f"{r['boxes'][0][0]:.3f}" if r["boxes"] else "",
                ]
            )

    # ---- example figure: the detector rarely fires on AgroWare, so show (up to 4) images where it did,
    # highest top-box confidence first, then blast / brown-spot images it missed (seeded random).
    rng = random.Random(42)
    fired = sorted((r for r in rows if r["boxes"]), key=lambda r: -r["boxes"][0][0])[:4]
    picks = [("Detector fired", r) for r in fired]
    for cls_i, lab in ((blast, "Blast"), (brown, "Brown spot")):
        if len(picks) >= 6:
            break
        miss = [r for r in rows if r["y"] == cls_i and not r["boxes"]]
        picks.append((f"{lab}: detector finds nothing", rng.choice(miss)))
    while len(picks) < 6:
        picks.append(
            (
                "Detector finds nothing",
                rng.choice(
                    [
                        r
                        for r in rows
                        if not r["boxes"] and r not in [p[1] for p in picks]
                    ]
                ),
            )
        )

    colors = {"paddy_blast": "#e4572e", "paddy_brown_spot": "#f3a712"}
    fig, axes = plt.subplots(2, 3, figsize=(13, 10.5))
    for ax, (title, r) in zip(axes.flat, picks):
        img = Image.open(r["path"]).convert("RGB")
        ax.imshow(img)
        for k, (c, lab, (x1, y1, x2, y2)) in enumerate(r["boxes"]):
            col = colors.get(lab, "#4c9be8")
            ax.add_patch(
                mpatches.Rectangle(
                    (x1, y1),
                    x2 - x1,
                    y2 - y1,
                    fill=False,
                    ec=col,
                    lw=2.2 if k == 0 else 1.2,
                )
            )
            if k < 3:
                ax.text(
                    x1,
                    y1 - 2,
                    f"{lab.replace('paddy_', '')} {c:.2f}",
                    color="white",
                    fontsize=7,
                    bbox=dict(fc=col, ec="none", pad=1),
                )
        if r["crop_box"]:
            x1, y1, x2, y2 = r["crop_box"]
            ax.add_patch(
                mpatches.Rectangle(
                    (x1, y1), x2 - x1, y2 - y1, fill=False, ec="white", ls="--", lw=1
                )
            )

        def mark(v):
            return "✓" if r[v] == r["y"] else "✗"

        ax.set_title(
            f"{title}\ntrue: {SHORT(names[r['y']])}\n"
            f"baseline: {SHORT(names[r['base']])} {mark('base')}\n"
            f"A: {SHORT(names[r['a']])} {mark('a')}   B: {SHORT(names[r['b']])} {mark('b')}",
            fontsize=8.5,
        )
        ax.axis("off")
    fig.suptitle(
        f"Lesion detector v2 (conf ≥ {DET_CONF}; thick = top box, dashed = A's padded crop) + EfficientNet-B0",
        fontsize=11,
    )
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=110)
    # ---- domain-gap figure: AgroWare paddy (classifier data) vs RLDDv2 test (detector data)
    ag = [ds.samples[i][0] for i in paddy if ds.samples[i][1] in target]
    rl = sorted(
        (ROOT / "data" / "yolo_lesion" / "images" / "test").glob("rldd_v2_*.jpg")
    )
    rl = [
        f
        for f in rl
        if (f.parent.parent.parent / "labels" / "test" / (f.stem + ".txt"))
        .stat()
        .st_size
        > 0
    ]
    rng2 = random.Random(7)
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.6))
    for ax, f in zip(axes[0], rng2.sample(ag, 4)):
        ax.imshow(Image.open(f).convert("RGB"))
        ax.axis("off")
        ax.set_title(
            f"AgroWare {Path(f).parent.name.replace('Paddy_', '')}", fontsize=9
        )
    for ax, f in zip(axes[1], rng2.sample(rl, 4)):
        ax.imshow(Image.open(f).convert("RGB"))
        ax.axis("off")
        ax.set_title("RLDDv2 test (detector domain)", fontsize=9)
    fig.suptitle(
        "Domain gap: AgroWare paddy = canopy/field shots (256 px); RLDDv2 = leaf close-ups (640 px)",
        fontsize=11,
    )
    fig.tight_layout()
    fig.savefig(OUT_GAP, dpi=90)
    print(OUT_MD.read_text(encoding="utf-8"))
    print(
        f"Saved {OUT_MD.relative_to(ROOT)}, {OUT_PNG.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
