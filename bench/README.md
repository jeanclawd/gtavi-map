# Car picture bench

A static test bench for issue #2. It is not part of the map. For each vehicle pin it shows the top candidate frames that `tools/carpics/carpics.py` picked from the pin's source video.

- **Re-ranking:** done live in the browser with the same logistic formula. The "Weights" panel has sliders for each feature weight.
- **Labels:** 👍/👎 on each frame are stored in localStorage. "Export labels" downloads `carpics-labels.json`.
- **Training:** `python tools/carpics/train.py carpics-labels.json` fits the ranker (scikit-learn LogisticRegression, GroupKFold by video). It writes `tools/carpics/weights.json`, and `carpics.py --all` then refreshes `bench/data/`.

No build step: deploy the `bench/` folder as is (Netlify: publish directory `bench`).
