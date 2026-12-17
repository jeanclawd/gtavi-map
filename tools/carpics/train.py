#!/usr/bin/env python3
"""train.py LABELS.json [...] [--C=0.1] [--dry]  - fit the car-picture ranker from bench labels.

LABELS.json is the bench's "Export labels" file. Fits a scikit-learn LogisticRegression
(standardised features, class-balanced) and reports, with GroupKFold by video (quest):
  - ROC AUC on held-out quests,
  - top-1 precision: share of held-out quests whose best-scored labelled frame is a thumbs-up.
Then refits on everything and writes tools/carpics/weights.json in the format that
carpics.py and bench/app.js read (bias, w, mean, std). --dry prints without writing.
"""
import sys, json, os, datetime, warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
rows, feats = [], None
for p in args:
    d = json.load(open(p)); feats = feats or d["features"]; rows += d["rows"]
rows = list({r["file"]: r for r in rows}.values())
X = np.array([[r["f"][k] for k in feats] for r in rows]); y = np.array([r["label"] for r in rows])
g = np.array([r["quest"] for r in rows])
print(f"{len(rows)} labelled frames, {y.sum()} up / {len(y) - y.sum()} down, {len(set(g))} videos")
if len(set(y)) < 2:
    sys.exit("need both thumbs up and thumbs down")

mu, sd = X.mean(0), X.std(0) + 1e-9
Z = (X - mu) / sd
C = float(next((a.split("=",1)[1] for a in sys.argv if a.startswith("--C=")), "0.1"))  # 0.1 won leave-one-video-out on the first 204 labels
k = min(5, len(set(g)))
if k >= 2:
    probs = np.zeros(len(y)); hits = []
    for tr, te in GroupKFold(n_splits=k).split(Z, y, g):
        if len(set(y[tr])) < 2:
            continue
        m = LogisticRegression(C=C, class_weight="balanced", max_iter=1000).fit(Z[tr], y[tr])
        probs[te] = m.predict_proba(Z[te])[:, 1]
        for q in set(g[te]):
            i = np.where(g == q)[0]; hits.append(y[i[np.argmax(probs[i])]])
    if len(set(y)) == 2:
        print(f"held-out AUC {roc_auc_score(y, probs):.3f}; top-1 precision {np.mean(hits):.2f} over {len(hits)} videos")

m = LogisticRegression(C=C, class_weight="balanced", max_iter=1000).fit(Z, y)
W = {
    "version": "lr-" + datetime.date.today().isoformat(),
    "note": f"LogisticRegression(C={C}, balanced) on {len(rows)} bench labels from {len(set(g))} videos. score = sigmoid(bias + sum w_k * (f_k - mean_k) / std_k).",
    "bias": round(float(m.intercept_[0]), 4),
    "w": {k: round(float(v), 4) for k, v in zip(feats, m.coef_[0])},
    "mean": {k: round(float(v), 5) for k, v in zip(feats, mu)},
    "std": {k: round(float(v), 5) for k, v in zip(feats, sd)},
}
for k_, v in sorted(W["w"].items(), key=lambda kv: -abs(kv[1])):
    print(f"  {k_:10s} {v:+.3f}")
if "--dry" not in sys.argv:
    json.dump(W, open(os.path.join(HERE, "weights.json"), "w"), indent=1)
    print("wrote weights.json; re-run carpics.py --all to re-rank and refresh the bench")
