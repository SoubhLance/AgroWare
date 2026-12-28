"""Statistical tests for the 4 original backbones on the leak-free clean test subset (inference only).

1. Accuracy and macro-F1 (25 classes) with 95 % percentile bootstrap CIs
   (1,000 resamples of the 2,155 images, seed 42; the same resample indices for every model).
2. Pairwise McNemar tests on per-image correctness for all 6 backbone pairs, Holm-corrected.
   Exact binomial test when the number of discordant images (b + c) is < 25, otherwise the
   chi-square test with continuity correction.

The clean subset and the predictions come from comparison/clean_test_eval.py (same rebuild of the
original split, same eval transform). Models are only loaded and run in eval mode; nothing is saved.

Outputs: comparison/stats_tests.md, comparison/stats_tests.csv
Usage: venv\\python.exe -X utf8 comparison\\stats_tests.py
"""

import csv
import itertools
import sys
from pathlib import Path

import numpy as np
import torch
import torchvision
from scipy.stats import binomtest, chi2
from sklearn.metrics import f1_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean_test_eval import (  # noqa: E402
    BACKBONES,
    DATASET_DIR,
    EVAL_TF,
    ROOT,
    build_clean_subset,
    predict,
)

N_BOOT = 1000
SEED = 42
ALPHA = 0.05
EXACT_BELOW = 25  # b + c below this -> exact binomial McNemar
OUT_MD = ROOT / "comparison" / "stats_tests.md"
OUT_CSV = ROOT / "comparison" / "stats_tests.csv"


def macro_f1(y, p, n_classes):
    return f1_score(
        y, p, labels=list(range(n_classes)), average="macro", zero_division=0
    )


def mcnemar(correct_a, correct_b):
    b = int(np.sum(correct_a & ~correct_b))  # A right, B wrong
    c = int(np.sum(~correct_a & correct_b))  # A wrong, B right
    n = b + c
    if n == 0:
        return b, c, "none (no discordant pairs)", float("nan"), 1.0
    if n < EXACT_BELOW:
        return b, c, "exact binomial", float("nan"), binomtest(b, n, 0.5).pvalue
    stat = (abs(b - c) - 1) ** 2 / n
    return b, c, "chi-square (continuity-corrected)", stat, float(chi2.sf(stat, 1))


def holm(pvals):
    """Holm step-down adjusted p-values, returned in the input order."""
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj


def main():
    ds = torchvision.datasets.ImageFolder(str(DATASET_DIR), transform=EVAL_TF)
    n_classes = len(ds.classes)
    _, clean_idx, *_ = build_clean_subset(ds)
    y = np.array([ds.samples[i][1] for i in clean_idx])
    n = len(y)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    preds = {}
    for key, (disp, folder) in BACKBONES.items():
        ckpt = ROOT / "model_output" / folder / f"agroware_{key}_full.pt"
        print(f"predicting {disp} ...", file=sys.stderr, flush=True)
        model = torch.load(
            ckpt, map_location=device, weights_only=False
        ).eval()  # read-only
        p = predict(model, ds, clean_idx, device)
        preds[key] = np.array([p[i] for i in clean_idx])
        del model
        if device == "cuda":
            torch.cuda.empty_cache()

    # ---- bootstrap CIs (same resamples for every model)
    rng = np.random.default_rng(SEED)
    boots = rng.integers(0, n, size=(N_BOOT, n))
    rows, boot_rows = [], []
    for key, (disp, _) in BACKBONES.items():
        p = preds[key]
        acc = float(np.mean(p == y))
        mf1 = float(macro_f1(y, p, n_classes))
        b_acc = np.array([np.mean(p[s] == y[s]) for s in boots])
        b_f1 = np.array([macro_f1(y[s], p[s], n_classes) for s in boots])
        r = dict(
            key=key,
            name=disp,
            acc=acc,
            acc_lo=np.percentile(b_acc, 2.5),
            acc_hi=np.percentile(b_acc, 97.5),
            f1=mf1,
            f1_lo=np.percentile(b_f1, 2.5),
            f1_hi=np.percentile(b_f1, 97.5),
        )
        boot_rows.append(r)
        for metric, est, lo, hi in (
            ("accuracy", acc, r["acc_lo"], r["acc_hi"]),
            ("macro_f1", mf1, r["f1_lo"], r["f1_hi"]),
        ):
            rows.append(
                dict(
                    test="bootstrap_ci",
                    model_a=disp,
                    model_b="",
                    metric=metric,
                    estimate=round(est, 4),
                    ci_low=round(lo, 4),
                    ci_high=round(hi, 4),
                )
            )

    # ---- McNemar, all pairs
    correct = {k: preds[k] == y for k in preds}
    pairs = list(itertools.combinations(BACKBONES, 2))
    mc = [(a, b, *mcnemar(correct[a], correct[b])) for a, b in pairs]
    p_adj = holm(np.array([m[-1] for m in mc]))
    mc_rows = []
    for (a, b, nb, nc, method, stat, p_raw), pa in zip(mc, p_adj):
        da, db = BACKBONES[a][0], BACKBONES[b][0]
        d = dict(
            a=da,
            b=db,
            acc_a=float(correct[a].mean()),
            acc_b=float(correct[b].mean()),
            only_a=nb,
            only_b=nc,
            method=method,
            stat=stat,
            p=p_raw,
            p_holm=float(pa),
        )
        mc_rows.append(d)
        rows.append(
            dict(
                test="mcnemar",
                model_a=da,
                model_b=db,
                metric="accuracy",
                estimate=round(d["acc_a"] - d["acc_b"], 4),
                n_only_a_correct=nb,
                n_only_b_correct=nc,
                method=method,
                statistic="" if np.isnan(stat) else round(stat, 4),
                p_value=f"{p_raw:.3g}",
                p_holm=f"{pa:.3g}",
                significant_holm_0_05=pa < ALPHA,
            )
        )

    # ---- write CSV
    fields = [
        "test",
        "model_a",
        "model_b",
        "metric",
        "estimate",
        "ci_low",
        "ci_high",
        "n_only_a_correct",
        "n_only_b_correct",
        "method",
        "statistic",
        "p_value",
        "p_holm",
        "significant_holm_0_05",
    ]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # ---- write markdown
    def pct(x):
        return f"{100 * x:.2f}"

    L = [
        "# Statistical tests — original backbones on the leak-free clean test subset",
        "",
        "Generated by `comparison/stats_tests.py` (inference only; models loaded read-only, nothing trained or saved).",
        "",
        f"- **Images:** the {n:,} images of the leak-free clean test subset (`comparison/clean_test_eval.py`), 25 classes.",
        f"- **CIs:** 95 % percentile bootstrap, {N_BOOT:,} resamples of the {n:,} images with replacement, seed {SEED}; "
        "the same resamples are used for every model. Macro-F1 is over all 25 classes (zero_division = 0).",
        f"- **McNemar:** per-image correctness, all {len(pairs)} pairs. Exact binomial test when the discordant count "
        f"b + c < {EXACT_BELOW}, otherwise chi-square with continuity correction. p-values Holm-corrected over the "
        f"{len(pairs)} comparisons; significant at α = {ALPHA} after correction.",
        "",
        "## Accuracy and macro-F1 with 95 % bootstrap CIs",
        "",
        "| Backbone | Accuracy (%) | 95 % CI | Macro-F1 (%) | 95 % CI |",
        "|---|---|---|---|---|",
    ]
    for r in boot_rows:
        L.append(
            f"| {r['name']} | {pct(r['acc'])} | {pct(r['acc_lo'])}–{pct(r['acc_hi'])} | "
            f"{pct(r['f1'])} | {pct(r['f1_lo'])}–{pct(r['f1_hi'])} |"
        )
    L += [
        "",
        "## Pairwise McNemar tests (accuracy)",
        "",
        "b = images only the first model gets right, c = images only the second model gets right.",
        "",
        "| Model A | Model B | Acc A − Acc B (pts) | b | c | Test | Statistic | p | p (Holm) | Significant |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for d in sorted(mc_rows, key=lambda d: d["p"]):
        stat = "–" if np.isnan(d["stat"]) else f"{d['stat']:.2f}"
        L.append(
            f"| {d['a']} | {d['b']} | {100 * (d['acc_a'] - d['acc_b']):+.2f} | {d['only_a']} | {d['only_b']} | "
            f"{d['method']} | {stat} | {d['p']:.3g} | {d['p_holm']:.3g} | {'yes' if d['p_holm'] < ALPHA else 'no'} |"
        )
    L += [
        "",
        "Note: the bootstrap CIs are for each model on its own; overlapping CIs do not by themselves mean two "
        "models are indistinguishable. McNemar is the paired test on the same images and is the one to use "
        "for model-vs-model claims.",
        "",
    ]
    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    print(OUT_MD.read_text(encoding="utf-8"))
    print(f"Saved {OUT_MD.relative_to(ROOT)} and {OUT_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
