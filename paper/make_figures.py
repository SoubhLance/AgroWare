"""Build every figure used by paper/agroware_research_paper.tex (inference only, no training).

Copied as-is: the four backbones' training_history.png / confusion_matrix.png (model_output/<m>_pt/),
leaf and lesion-v2 YOLO results.png, comparison/two_stage_domain_gap.png.
Generated at 300 dpi: fig1_workflow.png, leaf_yolo_predictions.png, lesion_ap_v1_v2.png,
lesion_v2_predictions.png, rldd_label_conflicts.png.

Usage (from the repo root): venv\\python.exe -X utf8 paper\\make_figures.py
"""

import csv
import json
import random
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper"
DPI = 300
LEAF_RUN = ROOT / "runs" / "yolo" / "yolo26s_leaf_20261115_173608_b16"
LESION_V2_RUN = ROOT / "runs" / "yolo_lesion" / "yolo26s_lesion_v2_20261116_120337_b8"
LEAF_W = ROOT / "models" / "yolo" / "yolo26s_plantdoc_leaf_best.pt"
LESION_W = ROOT / "models" / "yolo" / "lesion" / "yolo26s_lesion_v2_best.pt"
LESION_SUMMARY = ROOT / "models" / "yolo" / "lesion" / "results_summary.json"
LESION_NAMES = [
    "paddy_blast",
    "paddy_brown_spot",
    "wheat_septoria",
    "wheat_stripe_rust",
    "wheat_brown_rust",
    "wheat_powdery_mildew",
]
COLORS = ["#d1495b", "#edae49", "#00798c", "#66a182", "#8d5a97", "#30638e"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def copies():
    for m in ("resnet50", "mobilenetv2", "efficientnetb0", "densenet121"):
        src = ROOT / "model_output" / f"{m}_pt"
        shutil.copy2(src / "training_history.png", OUT / f"{m}_training_history.png")
        shutil.copy2(src / "confusion_matrix.png", OUT / f"{m}_confusion_matrix.png")
    shutil.copy2(LEAF_RUN / "results.png", OUT / "leaf_yolo_results.png")
    shutil.copy2(LESION_V2_RUN / "results.png", OUT / "lesion_v2_results.png")
    shutil.copy2(
        ROOT / "comparison" / "two_stage_domain_gap.png",
        OUT / "two_stage_domain_gap.png",
    )


# ------------------------------------------------------------------ workflow diagram
def workflow():
    fig, ax = plt.subplots(figsize=(13, 4.6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#ffffff", ec="#33415c", fs=8.3, bold=False):
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                fc=fc,
                ec=ec,
                lw=1.1,
            )
        )
        ax.text(
            x + w / 2,
            y + h / 2,
            text,
            ha="center",
            va="center",
            fontsize=fs,
            weight="bold" if bold else "normal",
            wrap=True,
        )

    def arrow(x1, y1, x2, y2, color="#33415c"):
        ax.add_patch(
            FancyArrowPatch(
                (x1, y1),
                (x2, y2),
                arrowstyle="-|>",
                mutation_scale=11,
                lw=1.1,
                color=color,
            )
        )

    panels = [
        (0.15, "#e8f1fa", "#2c6e9e", "(a) CNN benchmark + leakage-free re-evaluation"),
        (4.45, "#eef6ec", "#3f7d3a", "(b) YOLO26s leaf and lesion detectors"),
        (8.75, "#fbf1e6", "#b5651d", "(c) Two-stage evaluation (paddy)"),
    ]
    for x, fc, ec, title in panels:
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.12),
                4.1,
                4.3,
                boxstyle="round,pad=0.02,rounding_size=0.12",
                fc=fc,
                ec=ec,
                lw=1.4,
            )
        )
        ax.text(
            x + 2.05,
            4.18,
            title,
            ha="center",
            va="center",
            fontsize=9.5,
            weight="bold",
            color=ec,
        )

    # (a)
    x = 0.4
    box(
        x,
        3.25,
        3.6,
        0.6,
        "25-class dataset: 5 crops, 15,000 images\nseed-42 split 70/15/15",
    )
    box(
        x,
        2.3,
        3.6,
        0.6,
        "ResNet50 · MobileNetV2 · EfficientNet-B0 · DenseNet121\nImageNet init, 2-phase fine-tuning",
    )
    box(
        x,
        1.35,
        3.6,
        0.6,
        "Content-hash duplicate audit\n419 groups, 88 train–test links",
    )
    box(
        x,
        0.4,
        3.6,
        0.6,
        "Re-evaluate on leakage-free test subset\n(2,155 images, no retraining)",
        fc="#d6e6f5",
    )
    for y in (3.25, 2.3, 1.35):
        arrow(x + 1.8, y, x + 1.8, y - 0.35)

    # (b)
    x = 4.7
    box(x, 3.25, 1.7, 0.6, "PlantDoc\n(1 class: leaf)")
    box(x + 1.9, 3.25, 1.7, 0.6, "RLDDv2 (paddy) +\nWheat-Dataset_dr")
    box(
        x + 1.9,
        2.05,
        1.7,
        0.9,
        "Curation: 1 per aug. group,\nSIFT–RANSAC near-dups,\ndrop 217 label conflicts",
        fs=7.6,
    )
    box(x, 2.05, 1.7, 0.9, "Clean boxes, EXIF,\nremove train–test\nduplicates", fs=7.6)
    box(x, 0.4, 1.7, 1.25, "YOLO26s leaf\n640 px\ntest mAP50 0.921", fc="#d9ecd5")
    box(
        x + 1.9,
        0.4,
        1.7,
        1.25,
        "YOLO26s lesion\n6 classes\nv1 640 px / v2 1024 px\ntest mAP50 0.521 / 0.550",
        fc="#d9ecd5",
        fs=7.8,
    )
    for xx in (x + 0.85, x + 2.75):
        arrow(xx, 3.25, xx, 2.95)
        arrow(xx, 2.05, xx, 1.65)

    # (c)
    x = 9.0
    box(x, 3.25, 3.6, 0.6, "898 paddy images of the\nleakage-free test subset")
    box(x, 2.15, 1.7, 0.75, "Lesion v2\n(conf ≥ 0.25)", fc="#f6dfc4")
    box(x + 1.9, 2.15, 1.7, 0.75, "EfficientNet-B0\nwhole image", fc="#f6dfc4")
    box(x, 0.4, 1.1, 1.3, "A:\ncrop top box\n(+15 %)\n→ classifier", fs=7.6)
    box(
        x + 1.25,
        0.4,
        1.1,
        1.3,
        "B:\ndetector class\nif conf ≥ 0.5\nelse classifier",
        fs=7.4,
    )
    box(x + 2.5, 0.4, 1.1, 1.3, "Baseline:\nclassifier\nonly", fs=7.6)
    arrow(x + 0.85, 3.25, x + 0.85, 2.9)
    arrow(x + 2.75, 3.25, x + 2.75, 2.9)
    arrow(x + 0.55, 2.15, x + 0.55, 1.7)
    arrow(x + 1.2, 2.15, x + 1.8, 1.7)
    arrow(x + 2.3, 2.15, x + 1.9, 1.7)
    arrow(x + 3.05, 2.15, x + 3.05, 1.7)

    # between panels: lesion v2 weights feed the two-stage evaluation
    arrow(8.3, 1.0, 9.0, 2.5, "#888888")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig1_workflow.png", dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ helpers for YOLO images
def read_labels(img_path):
    lbl = Path(
        str(img_path)
        .replace("\\images\\", "\\labels\\")
        .replace("/images/", "/labels/")
    ).with_suffix(".txt")
    if not lbl.exists():
        return []
    out = []
    for ln in lbl.read_text().split("\n"):
        p = ln.split()
        if len(p) == 5:
            out.append((int(p[0]), *map(float, p[1:])))
        elif len(p) > 5 and len(p) % 2 == 1:  # polygon (Roboflow segmentation export) -> bbox
            xs, ys = list(map(float, p[1::2])), list(map(float, p[2::2]))
            x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
            out.append((int(p[0]), (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1))
    return out


def draw_boxes(ax, img, boxes, names, colors, dashed=False, conf=None):
    W, H = img.size
    for k, b in enumerate(boxes):
        c, xc, yc, w, h = b[:5]
        x1, y1 = (xc - w / 2) * W, (yc - h / 2) * H
        col = colors[c % len(colors)]
        ax.add_patch(
            mpatches.Rectangle(
                (x1, y1),
                w * W,
                h * H,
                fill=False,
                ec=col,
                lw=1.3,
                ls="--" if dashed else "-",
            )
        )
        if not dashed:
            lab = names[c].replace("paddy_", "").replace("wheat_", "") + (
                f" {b[5]:.2f}" if len(b) > 5 else ""
            )
            ax.text(
                x1,
                max(y1 - 2, 0),
                lab,
                fontsize=5.5,
                color="white",
                va="bottom",
                bbox=dict(fc=col, ec="none", pad=0.6),
            )


def predict(model, path, imgsz, conf=0.25):
    r = model.predict(str(path), imgsz=imgsz, conf=conf, verbose=False)[0]
    return [
        (int(k), *map(float, xywhn), float(c))
        for k, xywhn, c in zip(
            r.boxes.cls.cpu(), r.boxes.xywhn.cpu(), r.boxes.conf.cpu()
        )
    ]


# ------------------------------------------------------------------ leaf predictions
def leaf_predictions():
    from ultralytics import YOLO

    model = YOLO(str(LEAF_W))
    imgs = sorted((ROOT / "data" / "yolo_agroware" / "images" / "test").glob("*"))
    rng = random.Random(42)
    picks = rng.sample([p for p in imgs if read_labels(p)], 8)
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.2))
    for ax, p in zip(axes.flat, picks):
        img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        ax.imshow(img)
        draw_boxes(ax, img, read_labels(p), ["leaf"], ["#ffffff"], dashed=True)
        draw_boxes(ax, img, predict(model, p, 640), ["leaf"], ["#e4572e"])
        ax.axis("off")
    fig.suptitle(
        "YOLO26s leaf detector on PlantDoc test images (solid = prediction with confidence, "
        "dashed white = ground truth)",
        fontsize=9.5,
    )
    fig.tight_layout()
    fig.savefig(OUT / "leaf_yolo_predictions.png", dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ lesion AP bar chart
def lesion_ap_bars():
    runs = json.loads(LESION_SUMMARY.read_text(encoding="utf-8"))
    v1 = runs["yolo26s"]["test"]["per_class_AP"]
    v2 = runs["v2"]["test"]["per_class_AP"]
    labels = [n.replace("_", "\n", 1) for n in LESION_NAMES] + ["mean\n(mAP50)"]
    a = [v1[n]["AP50"] for n in LESION_NAMES] + [
        runs["yolo26s"]["test"]["overall"]["mAP50"]
    ]
    b = [v2[n]["AP50"] for n in LESION_NAMES] + [runs["v2"]["test"]["overall"]["mAP50"]]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    w = 0.38
    r1 = ax.bar(x - w / 2, a, w, label="v1 (640 px)", color="#9db4c0")
    r2 = ax.bar(x + w / 2, b, w, label="v2 (1024 px)", color="#2c6e9e")
    for rects in (r1, r2):
        for r in rects:
            ax.text(
                r.get_x() + r.get_width() / 2,
                r.get_height() + 0.01,
                f"{r.get_height():.3f}",
                ha="center",
                va="bottom",
                fontsize=6.5,
            )
    ax.axvline(len(labels) - 1.5, color="#bbbbbb", lw=0.8, ls=":")
    ax.set_xticks(x, labels, fontsize=7.8)
    ax.set_ylabel("Test AP50")
    ax.set_ylim(0, 0.78)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Lesion detector: per-class test AP50, v1 vs v2", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "lesion_ap_v1_v2.png", dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ lesion predictions
def lesion_predictions():
    from ultralytics import YOLO

    model = YOLO(str(LESION_W))
    test = sorted((ROOT / "data" / "yolo_lesion" / "images" / "test").glob("*.jpg"))
    rng = random.Random(42)
    picks = []
    for prefix, cls_set, n in (("rldd", {0, 1}, 4), ("wheat", {2, 3, 4, 5}, 4)):
        cands = [p for p in test if p.name.startswith(prefix) and read_labels(p)]
        # cover different classes: one image per class first, then fill
        by_cls = {}
        for p in rng.sample(cands, len(cands)):
            c = read_labels(p)[0][0]
            by_cls.setdefault(c, p)
        chosen = list(by_cls.values())[:n]
        chosen += [p for p in rng.sample(cands, len(cands)) if p not in chosen][
            : n - len(chosen)
        ]
        picks += chosen
    fig, axes = plt.subplots(2, 4, figsize=(12, 7.0))
    for ax, p in zip(axes.flat, picks):
        img = Image.open(p).convert("RGB")
        ax.imshow(img)
        draw_boxes(ax, img, read_labels(p), LESION_NAMES, ["#ffffff"] * 6, dashed=True)
        draw_boxes(ax, img, predict(model, p, 1024), LESION_NAMES, COLORS)
        gt = sorted({LESION_NAMES[b[0]] for b in read_labels(p)})
        ax.set_title("GT: " + ", ".join(gt), fontsize=7.5)
        ax.axis("off")
    fig.suptitle(
        "YOLO26s lesion detector v2 on held-out test images (top: paddy, bottom: wheat; "
        "solid = prediction, dashed white = ground truth)",
        fontsize=9.5,
    )
    fig.tight_layout(h_pad=2.0)
    fig.savefig(OUT / "lesion_v2_predictions.png", dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ RLDD label conflicts
def label_conflicts():
    rows = list(
        csv.DictReader(
            open(
                ROOT / "data" / "yolo_lesion_cache" / "conflicting_labels.csv",
                encoding="utf-8",
            )
        )
    )
    rng = random.Random(3)
    rng.shuffle(rows)
    rows.sort(key=lambda r: -int(r["inliers"]))
    # spread across the inlier range, no image reused
    qs = [rows[int(q * (len(rows) - 1))] for q in (0.05, 0.3, 0.6, 0.9)]
    used, picks = set(), []
    for r in qs + rows:
        if len(picks) == 4:
            break
        if r["image_a"] in used or r["image_b"] in used:
            continue
        used |= {r["image_a"], r["image_b"]}
        picks.append(r)
    picks.sort(key=lambda r: -int(r["inliers"]))
    fig, axes = plt.subplots(2, 4, figsize=(11, 7.0))
    for col, r in enumerate(picks):
        for row, (key, lab) in enumerate(
            (("image_a", "lesion_a"), ("image_b", "lesion_b"))
        ):
            p = ROOT / r[key]
            img = Image.open(p).convert("RGB")
            ax = axes[row, col]
            ax.imshow(img)
            draw_boxes(
                ax,
                img,
                [b for b in read_labels(p) if b[0] != 1],
                ["brown_spot", "healthy", "blast"],  # RLDDv2 source ids
                ["#edae49", "#66a182", "#d1495b"],
            )
            ax.set_title(
                f"label: {r[lab].replace('paddy_', '')}",
                fontsize=8.5,
                color="#d1495b" if "blast" in r[lab] else "#b07d10",
            )
            ax.axis("off")
        axes[0, col].text(
            0.5,
            1.2,
            f"pair {col + 1}: {r['inliers']} SIFT inliers",
            transform=axes[0, col].transAxes,
            ha="center",
            fontsize=9,
            weight="bold",
        )
    fig.suptitle(
        "Same rice photograph, conflicting main lesion labels (RLDDv2 export; source boxes shown)",
        fontsize=10,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.2)
    fig.savefig(OUT / "rldd_label_conflicts.png", dpi=DPI)
    plt.close(fig)


def sample_predictions():
    """Backbone sample-prediction grids, with the old report title baked into the PNG cropped off."""
    src = {
        "resnet50": "sample_predictions.png",
        "mobilenetv2": "mobilenetv2_sample_predictions.png",
        "efficientnetb0": "efficientnetb0_sample_predictions.png",
        "densenet121": "densenet121_sample_predictions.png",
    }
    for m, name in src.items():
        im = Image.open(ROOT / "model_output" / f"{m}_pt" / name).convert("RGB")
        im = im.crop((0, 175, im.width, im.height))  # printed at half-column width: 1600 px is ample
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(OUT / f"{m}_sample_predictions.png", dpi=(DPI, DPI))


# photo-heavy figures go into the PDF as JPEG (quality 90) to keep it small; charts/curves stay PNG
JPEG_FIGS = [
    *(f"{m}_confusion_matrix" for m in ("resnet50", "mobilenetv2", "efficientnetb0", "densenet121")),
    "leaf_yolo_predictions",
    "lesion_v2_predictions",
    "rldd_label_conflicts",
    "two_stage_domain_gap",
    *(f"{m}_sample_predictions" for m in ("resnet50", "mobilenetv2", "efficientnetb0", "densenet121")),
]


def to_jpeg():
    for stem in JPEG_FIGS:
        png = OUT / f"{stem}.png"
        im = Image.open(png)
        dpi = im.info.get("dpi", (DPI, DPI))
        im.convert("RGB").save(OUT / f"{stem}.jpg", quality=90, optimize=True, dpi=dpi)
        png.unlink()


if __name__ == "__main__":
    copies()
    workflow()
    lesion_ap_bars()
    label_conflicts()
    leaf_predictions()
    lesion_predictions()
    sample_predictions()
    to_jpeg()
    print("figures written to", OUT)
