#!/usr/bin/env python3
"""carpics.py: pick the best vehicle picture for each vehicle pin from its source video.

usage: carpics.py [--all | QUEST_ID ...] [--out bench/data] [--top 10]

For every quest_ride pin:
  1. find the time window: the pin's verbatim source.quote located in the whisper
     subtitles (VTT) of its video; the window runs from a little before the quote to
     the next pin from the same video (or +30 s);
  2. sample the window at 2 fps;
  3. detect vehicles with YOLOX-Nano (Apache-2.0, COCO, 3.5 MB ONNX) through cv2.dnn;
  4. compute cheap features for the best vehicle box of each frame, plus ref_sim: cosine
     similarity between the box and a stock picture of the pin's vehicle model (MobileNetV2
     ImageNet embedding of grayscale crops, so liveries matter less than shape);
  5. score with a logistic model (weights.json; same formula in bench/app.js);
  6. de-duplicate (perceptual hash + 1.5 s gap) and save the top N crops (4:3) and
     manifest.json (features, scores, window) for the test bench.

Reference pictures are not part of the repo (they belong to their publishers): put one per
pin in $CARPICS_REFS (default work/carpics/refs/<quest-id>.<ext>, any image format cv2 reads).
Pins without one get ref_sim = REF_NEUTRAL, which leaves their ranking unchanged.

Needs: opencv (with dnn), numpy, yt-dlp on PATH for videos not already in work/.
"""
import sys, os, re, json, glob, math, subprocess, argparse
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
MODEL = os.path.join(HERE, "models", "yolox_nano.onnx")
MODEL_URL = "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx"
TRANSCRIPTS = os.environ.get("CARPICS_TRANSCRIPTS", "/root/Projects/transcript-lab/transcripts")
VIDEO_DIRS = os.environ.get("CARPICS_VIDEOS", "/root/Projects/gtavi-map/work").split(":")
CACHE = os.path.join(VIDEO_DIRS[0], "carpics")
EMB_MODEL = os.path.join(HERE, "models", "mobilenetv2-12.onnx")   # 14 MB, Apache-2.0 (ONNX model zoo)
EMB_URL = "https://github.com/onnx/models/raw/main/validated/vision/classification/mobilenet/model/mobilenetv2-12.onnx"
REFS = os.environ.get("CARPICS_REFS", os.path.join(CACHE, "refs"))
REF_NEUTRAL = 0.72  # ref_sim for pins without a reference picture (the mean over labelled crops)

VEHICLE = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck", 8: "boat"}
FEATURES = ["area", "conf", "sharp", "sharp_rel", "center", "cut", "aspect",
            "bright", "contrast", "colorful", "yellow", "flat", "others", "person",
            "person_front", "inset", "solid", "ref_sim"]
INP = 416


# ---------- detector ----------
_net = None
def net():
    global _net
    if _net is None:
        if not os.path.exists(MODEL):
            os.makedirs(os.path.dirname(MODEL), exist_ok=True)
            subprocess.run(["curl", "-sSL", "-o", MODEL, MODEL_URL], check=True)
        _net = cv2.dnn.readNetFromONNX(MODEL)
    return _net

_grid = None
def grids():
    global _grid
    if _grid is None:
        g, s = [], []
        for stride in (8, 16, 32):
            n = INP // stride
            yy, xx = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
            g.append(np.stack([xx, yy], -1).reshape(-1, 2)); s.append(np.full((n * n, 1), stride))
        _grid = (np.concatenate(g), np.concatenate(s))
    return _grid

def detect(img, thr=0.25):
    """YOLOX-Nano. Returns [(x0,y0,x1,y1,conf,cls)] for vehicle classes, image coords."""
    h, w = img.shape[:2]
    r = min(INP / h, INP / w)
    pad = np.full((INP, INP, 3), 114, np.uint8)
    pad[: int(h * r), : int(w * r)] = cv2.resize(img, (int(w * r), int(h * r)))
    blob = cv2.dnn.blobFromImage(pad)            # BGR, 0-255, no mean/std (YOLOX >= 0.1.1)
    n = net(); n.setInput(blob); o = n.forward()[0]
    g, s = grids()
    xy = (o[:, :2] + g) * s; wh = np.exp(o[:, 2:4]) * s
    cls = o[:, 5:].argmax(1); conf = o[:, 4] * o[np.arange(len(o)), 5 + cls]
    keep = (conf > thr) & np.isin(cls, list(VEHICLE) + [0])
    if not keep.any():
        return []
    xy, wh, conf, cls = xy[keep] / r, wh[keep] / r, conf[keep], cls[keep]
    boxes = [[float(x - bw / 2), float(y - bh / 2), float(bw), float(bh)] for (x, y), (bw, bh) in zip(xy, wh)]
    idx = cv2.dnn.NMSBoxes(boxes, conf.tolist(), thr, 0.5)
    out = []
    for i in np.array(idx).reshape(-1):
        x, y, bw, bh = boxes[i]
        out.append((max(0, x), max(0, y), min(w, x + bw), min(h, y + bh), float(conf[i]), int(cls[i])))
    return out


# ---------- reference similarity ----------
_emb = None
_refs = {}
def embed(img):
    """MobileNetV2 (ImageNet) global-pool embedding of a grayscale picture, L2-normalised."""
    global _emb
    if _emb is None:
        if not os.path.exists(EMB_MODEL):
            os.makedirs(os.path.dirname(EMB_MODEL), exist_ok=True)
            subprocess.run(["curl", "-sSL", "-o", EMB_MODEL, EMB_URL], check=True)
        _emb = cv2.dnn.readNetFromONNX(EMB_MODEL)
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2RGB)
    x = cv2.resize(g, (224, 224), interpolation=cv2.INTER_AREA) / 255.0
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    _emb.setInput(x)
    o = _emb.forward("464").reshape(-1)          # output of GlobalAveragePool_97, 1280-d
    return o / (np.linalg.norm(o) + 1e-9)

def tight(img, box, pad=0.08):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box[:4]; bw, bh = x1 - x0, y1 - y0
    return img[max(0, int(y0 - pad * bh)):min(h, int(y1 + pad * bh)), max(0, int(x0 - pad * bw)):min(w, int(x1 + pad * bw))]

def reference(qid):
    """Embeddings (as is + mirrored) of the pin's reference picture, cropped to its biggest
    vehicle box; None when there is no reference."""
    if qid not in _refs:
        _refs[qid] = None
        for p in sorted(glob.glob(os.path.join(REFS, qid + ".*"))):
            img = cv2.imread(p)
            if img is None:
                continue
            d = [b for b in detect(img) if b[5] != 0]
            if d:
                img = tight(img, max(d, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]) * b[4]))
            _refs[qid] = np.stack([embed(img), embed(img[:, ::-1].copy())])
            break
    return _refs[qid]

def ref_sim(img, box, ref):
    """Cosine similarity between the vehicle box and the reference (best of the two mirrors)."""
    if ref is None:
        return REF_NEUTRAL
    return float((ref @ embed(tight(img, box))).max())


# ---------- features ----------
def lapvar(g):
    return float(cv2.Laplacian(g, cv2.CV_64F).var()) if g.size else 0.0

def flatness(gray):
    """Share of pixels with almost no gradient: high on pause maps, menus, black frames."""
    gx = np.abs(np.diff(gray.astype(np.int16), axis=1))[:-1]
    gy = np.abs(np.diff(gray.astype(np.int16), axis=0))[:, :-1]
    return float(((gx < 3) & (gy < 3)).mean())

def subtitle_share(c):
    """Share of the crop covered by burnt-in caption text: bright white or yellow strokes with a
    dark outline right next to them (TikTok/CapCut caption style), dilated to word blobs."""
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    bright = ((hsv[..., 2] > 225) & ((hsv[..., 1] < 40) | ((hsv[..., 0] >= 18) & (hsv[..., 0] <= 38) & (hsv[..., 1] > 120)))).astype(np.uint8)
    dark = (hsv[..., 2] < 50).astype(np.uint8)
    k = np.ones((5, 5), np.uint8)
    strokes = bright & cv2.dilate(dark, k)            # bright pixels touching an outline
    blobs = cv2.dilate(strokes, np.ones((9, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(blobs)
    keep = np.zeros_like(blobs)
    for i in range(1, n):                               # text-like: wide, short, dense in strokes
        x, y, w, h, a = st[i]
        if w > 2.0 * h and h < c.shape[0] * 0.25 and strokes[y:y + h, x:x + w].mean() > 0.06:
            keep[lab == i] = 1
    return float(keep.mean())


def inset_sides(img, box):
    """0..1: how many sides of the vehicle box have a long straight edge just outside it, parallel
    to it (a picture-in-picture frame such as a "From GTA 5" comparison inset)."""
    h, w = img.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in box[:4]]
    bw, bh = x1 - x0, y1 - y0
    mx, my = int(0.25 * bw) + 8, int(0.25 * bh) + 8
    X0, Y0, X1, Y1 = max(0, x0 - mx), max(0, y0 - my), min(w, x1 + mx), min(h, y1 + my)
    e = cv2.Canny(cv2.cvtColor(img[Y0:Y1, X0:X1], cv2.COLOR_BGR2GRAY), 60, 160)
    found = 0
    # a side counts if, in its outer band, one row (or column) is an edge over >=70% of the box span
    bands = [(e[: max(1, y0 - Y0 + 4), x0 - X0: x1 - X0], 1), (e[y1 - Y0 - 4:, x0 - X0: x1 - X0], 1),
             (e[y0 - Y0: y1 - Y0, : max(1, x0 - X0 + 4)], 0), (e[y0 - Y0: y1 - Y0, x1 - X0 - 4:], 0)]
    for band, horiz in bands:
        if band.size == 0:
            continue
        b = cv2.dilate(band, np.ones((3, 3), np.uint8)) > 0
        prof = b.mean(axis=1) if horiz else b.mean(axis=0)
        found += prof.max() >= 0.7 if len(prof) else 0
    return found / 4


def solid_share(crop):
    """Share of the box in its single dominant saturated colour: high for a shipping container
    or a trailer side (one flat colour), lower for a car (windows, tyres, shadows, trim)."""
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    m = (hsv[..., 1] > 70) & (hsv[..., 2] > 60)
    if m.mean() < 0.05:
        return 0.0
    hist = np.bincount((hsv[..., 0][m] // 6).ravel(), minlength=31)
    k = int(hist.argmax())
    near = hist[max(0, k - 1): k + 2].sum()
    return float(near / crop.shape[0] / crop.shape[1])


def features(img, box, nveh, frame_flat, frame_lap, persons=(), ref=None):
    h, w = img.shape[:2]
    x0, y0, x1, y1, conf, _ = box
    bw, bh = x1 - x0, y1 - y0
    crop = img[int(y0):int(y1), int(x0):int(x1)]
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    b, gch, rch = [crop[..., i].astype(float) for i in range(3)]
    rg, yb = rch - gch, 0.5 * (rch + gch) - b
    colorful = math.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * math.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    text = subtitle_share(crop43(img, box))   # caption text inside the picture we would publish
    edge = 3
    cut = sum([x0 <= edge, y0 <= edge, x1 >= w - edge, y1 >= h - edge]) / 4
    cx, cy = (x0 + x1) / 2 / w - 0.5, (y0 + y1) / 2 / h - 0.5
    sharp = lapvar(g)
    occl = front = 0.0  # share of the vehicle box covered by people (the player standing in front, gunfire)
    for p in persons:
        ix = max(0, min(x1, p[2]) - max(x0, p[0])); iy = max(0, min(y1, p[3]) - max(y0, p[1]))
        share = ix * iy / max(bw * bh, 1)
        occl += share
        # in front = feet below the middle of the vehicle and horizontally over its body, not beside it
        pcx = (p[0] + p[2]) / 2
        if p[3] > (y0 + y1) / 2 and x0 + 0.15 * bw < pcx < x1 - 0.15 * bw:
            front += share
    return {
        "area": bw * bh / (w * h),
        "conf": conf,
        "sharp": math.log1p(sharp) / 10,
        "sharp_rel": min(3.0, sharp / (frame_lap + 1e-6)),
        "center": math.hypot(cx, cy) / 0.7071,
        "cut": cut,
        "aspect": abs(math.log((bw / max(bh, 1)) / 1.6)),
        "bright": float(hsv[..., 2].mean() / 255),
        "contrast": float(g.std() / 128),
        "colorful": colorful / 100,
        "yellow": text,
        "flat": frame_flat,
        "others": min(nveh - 1, 5) / 5,
        "person": min(occl, 1.0),
        "person_front": min(front, 1.0),
        "inset": inset_sides(img, box),
        "solid": solid_share(crop),
        "ref_sim": ref_sim(img, box, ref),
    }

def score(f, W):
    z = W["bias"] + sum(W["w"].get(k, 0) * (f.get(k, REF_NEUTRAL if k == "ref_sim" else 0) - W["mean"].get(k, 0)) / W["std"].get(k, 1) for k in FEATURES)
    return 1 / (1 + math.exp(-z))


# ---------- windows from subtitles ----------
def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("\n", " ")).split()

def vtt_cues(path):
    cues, t = [], None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)", line)
        if m:
            a = [float(x) for x in m.groups()]
            t = (a[0] * 3600 + a[1] * 60 + a[2], a[3] * 3600 + a[4] * 60 + a[5]); cues.append([t[0], t[1], ""])
        elif line.strip() and cues and not line.startswith("WEBVTT"):
            cues[-1][2] += " " + line.strip()
    return cues

def find_quote(quote):
    """Return (vtt_path, t_start, t_end) where the quote sits in a whisper transcript.

    Captions repeat stock phrases ("you'll see this yellow Scoop Container"), so every place
    the quote's opening words occur is scored by how many of the quote's words then follow in
    order, and the best-matching place wins."""
    parts = [norm(p) for p in quote.split("[...]") if norm(p)]
    full = parts[0]
    if len(full) < 4:
        return None
    q = full[:6]
    best = None  # (matched words, vtt, start, end)
    for vtt in glob.glob(os.path.join(TRANSCRIPTS, "*", "*.vtt")):
        words = [(wd, s, e) for s, e, txt in vtt_cues(vtt) for wd in norm(txt)]
        ws = [w for w, _, _ in words]
        for i in range(len(ws) - len(q) + 1):
            if ws[i:i + len(q)] != q:
                continue
            n = 0
            while n < len(full) and i + n < len(ws) and ws[i + n] == full[n]:
                n += 1
            end = words[min(i + n, len(words)) - 1][2]
            if parts[1:]:  # quotes with [...]: end of the last part, searched close after
                last = parts[-1][-4:]
                for j in range(i + n, min(len(ws), i + n + 200) - len(last) + 1):
                    if ws[j:j + len(last)] == last:
                        end = words[j + len(last) - 1][2]; break
            if best is None or n > best[0]:
                best = (n, vtt, words[i][1], end)
    return best[1:] if best else None


# ---------- videos ----------
def video_id(url):
    m = re.search(r"/video/(\d+)", url)
    return m.group(1) if m else None

def find_video(url):
    vid = video_id(url)
    for d in VIDEO_DIRS:
        for info in glob.glob(os.path.join(d, "*", "v.info.json")):
            try:
                if json.load(open(info)).get("id") == vid and os.path.exists(info.replace("v.info.json", "v.mp4")):
                    return info.replace("v.info.json", "v.mp4")
            except Exception:
                pass
    p = os.path.join(CACHE, f"{vid}.mp4")
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "mp4", "-o", p, url.split("?")[0]], check=False)
    return p if os.path.exists(p) else None

def frames(path, t0, t1, fps=2.0):
    """Decode the window once with ffmpeg (fast) and yield (t, BGR frame) at `fps`."""
    cap = cv2.VideoCapture(path)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); cap.release()
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.2f}", "-i", path, "-t", f"{t1 - t0:.2f}",
           "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = pr.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        yield t0 + n / fps, np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
        n += 1
    pr.wait()


def phash(img):
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (32, 32)).astype(np.float32)
    d = cv2.dct(g)[:8, :8]
    return (d > np.median(d)).flatten()

def crop43(img, box, pad=0.18, out_w=640):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box[:4]
    bw, bh = (x1 - x0) * (1 + 2 * pad), (y1 - y0) * (1 + 2 * pad)
    cw = max(bw, bh * 4 / 3); ch = cw * 3 / 4
    if ch > h: ch = h; cw = ch * 4 / 3
    if cw > w: cw = w; ch = cw * 3 / 4
    cx = min(max((x0 + x1) / 2, cw / 2), w - cw / 2); cy = min(max((y0 + y1) / 2, ch / 2), h - ch / 2)
    c = img[int(cy - ch / 2):int(cy + ch / 2), int(cx - cw / 2):int(cx + cw / 2)]
    return cv2.resize(c, (out_w, int(out_w * 3 / 4)), interpolation=cv2.INTER_AREA)


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", default=os.path.join(REPO, "bench", "data"))
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--quests", default=os.path.join(REPO, "data", "quests.json"))
    a = ap.parse_args()
    W = json.load(open(os.path.join(HERE, "weights.json")))
    qs = [q for q in json.load(open(a.quests)) if q["category"] == "quest_ride"]
    if not a.all:
        qs = [q for q in qs if q["id"] in a.ids]

    # windows: quote position, then cap at the next pin from the same video
    starts = {}  # every pin (any category) can end the previous pin's window
    for q in json.load(open(a.quests)):
        f = find_quote(q["source"]["quote"])
        if f:
            starts[q["id"]] = f
    os.makedirs(a.out, exist_ok=True)
    mpath = os.path.join(a.out, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {"items": {}}
    for q in qs:
        qid, url = q["id"], q["source"]["url"]
        print(f"== {qid}", flush=True)
        f = starts.get(qid)
        override = manifest["items"].get(qid, {}).get("window_override")
        vpath = find_video(url)
        if not vpath:
            print("   no video"); continue
        dur = cv2.VideoCapture(vpath).get(cv2.CAP_PROP_FRAME_COUNT) / (cv2.VideoCapture(vpath).get(cv2.CAP_PROP_FPS) or 30)
        if override:
            t0, t1, how = override[0], override[1], "manual"
        elif f:
            vtt, qs0, qe = f
            nxt = [v[1] for k, v in starts.items() if v[0] == vtt and v[1] > qs0 + 1]
            t0 = max(0.0, qs0 - 3)
            t1 = min([qs0 + 35] + [n - 4 for n in nxt] + [dur])
            t1 = min(max(t1, qe + 3), qs0 + 45)
            how = f"quote at {qs0:.1f}s in {os.path.basename(os.path.dirname(vtt))}"
        else:
            t0, t1, how = 0.0, dur, "whole video (quote not found in a transcript)"
        print(f"   window {t0:.1f}-{t1:.1f}s ({how})", flush=True)
        cands = []
        ref = reference(qid)
        print(f"   reference: {'yes' if ref is not None else 'none'}", flush=True)
        for t, img in frames(vpath, t0, t1):
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            small = cv2.resize(gray, (270, 480)) if img.shape[0] > img.shape[1] else cv2.resize(gray, (480, 270))
            fl, flap = flatness(small), lapvar(gray)
            alld = detect(img)
            persons = [d for d in alld if d[5] == 0]
            dets = [d for d in alld if d[5] != 0]
            if not dets:
                continue
            for d in sorted(dets, key=lambda d: -(d[2] - d[0]) * (d[3] - d[1]) * d[4])[:2]:
                ft = features(img, d, len(dets), fl, flap, persons, ref)
                cands.append({"t": round(t, 2), "box": [round(v) for v in d[:4]], "cls": VEHICLE[d[5]],
                              "f": {k: round(v, 4) for k, v in ft.items()}, "score": score(ft, W), "_img": img})
        cands.sort(key=lambda c: -c["score"])
        kept = []
        for c in cands:
            h = phash(crop43(c["_img"], c["box"], out_w=160))
            if any(abs(c["t"] - k["t"]) < 1.5 or (h != k["_h"]).sum() <= 8 for k in kept):
                continue
            c["_h"] = h; kept.append(c)
            if len(kept) >= a.top:
                break
        d = os.path.join(a.out, qid); os.makedirs(d, exist_ok=True)
        for old in glob.glob(os.path.join(d, "*.jpg")):
            os.remove(old)
        items = []
        for i, c in enumerate(kept, 1):
            fn = f"{i:02d}_{int(c['t'] * 10):05d}.jpg"
            cv2.imwrite(os.path.join(d, fn), crop43(c["_img"], c["box"]), [cv2.IMWRITE_JPEG_QUALITY, 80])
            items.append({"file": f"{qid}/{fn}", "t": c["t"], "box": c["box"], "cls": c["cls"], "f": c["f"]})
        manifest["items"][qid] = {
            "title": q["title"], "url": url, "source": q["source"]["name"],
            "window": [round(t0, 1), round(t1, 1)], "window_how": how,
            "candidates_scored": len(cands), "frames": items,
            "candidates": [{"t": c["t"], "box": c["box"], "cls": c["cls"], "f": c["f"]} for c in cands],
            **({"window_override": override} if override else {}),
        }
        print(f"   {len(cands)} vehicle boxes, kept {len(items)}", flush=True)
        manifest["weights"] = W
        manifest["features"] = FEATURES
        json.dump(manifest, open(mpath, "w"), indent=1)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
    return ix * iy / max(u, 1)


def refeat(labels_path, boxes_manifest, out_path):
    """Recompute features for an exported label file after FEATURES changed. Each row's box comes
    from the manifest the labels were made on; the frame is decoded again at the row's t."""
    L = json.load(open(labels_path)); M = json.load(open(boxes_manifest))["items"]
    box_of = {f["file"]: f["box"] for it in M.values() for f in it["frames"]}
    rows = []
    for r in L["rows"]:
        it = M.get(r["quest"]); box = box_of.get(r["file"])
        vpath = it and find_video(it["url"])
        if not (box and vpath):
            print("skip", r["file"]); continue
        t, img = next(frames(vpath, r["t"], r["t"] + 0.6))
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(gray, (270, 480)) if img.shape[0] > img.shape[1] else cv2.resize(gray, (480, 270))
        alld = detect(img); persons = [d for d in alld if d[5] == 0]; dets = [d for d in alld if d[5] != 0]
        best = max(dets, key=lambda d: iou(d, box), default=None)
        d = best if best is not None and iou(best, box) > 0.5 else (*box, r["f"]["conf"], 2)
        ft = features(img, d, max(len(dets), 1), flatness(small), lapvar(gray), persons, reference(r["quest"]))
        rows.append({**r, "f": {k: round(v, 4) for k, v in ft.items()}})
    json.dump({**L, "features": FEATURES, "rows": rows}, open(out_path, "w"), indent=1)
    print(f"{len(rows)}/{len(L['rows'])} rows re-featured -> {out_path}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--refeat"]:   # carpics.py --refeat LABELS.json OLD_MANIFEST.json OUT.json
        refeat(*sys.argv[2:5])
    else:
        main()
