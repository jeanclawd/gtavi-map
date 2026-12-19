// Car picture bench: browse the precomputed candidates per vehicle pin, re-rank them live
// with the same logistic formula as tools/carpics/carpics.py, label them, export labels.
const $ = (s) => document.querySelector(s);
const LS = "carpics-labels-v1";
let M, W, FEAT, cur = null;
let labels = JSON.parse(localStorage.getItem(LS) || "{}"); // file -> 1 | 0

const HELP = {
  area: "box area / frame", conf: "detector confidence", sharp: "log Laplacian variance in box",
  sharp_rel: "box sharpness / frame sharpness", center: "box centre distance from frame centre",
  cut: "share of box sides cut by frame edge", aspect: "|log(aspect/1.6)|", bright: "brightness",
  contrast: "contrast", colorful: "colourfulness", yellow: "caption text in the crop (bright strokes with dark outline)",
  flat: "flat frame (pause map / menu)", others: "other vehicles in frame", person: "share of box covered by people",
  person_front: "people covering the box while standing in front of the vehicle (feet below its middle)", inset: "straight frame edges just outside the box (picture-in-picture inset)", solid: "share of box in one flat colour (container / trailer side)",
  ref_sim: "shape similarity to a stock picture of the pin's model (grayscale MobileNetV2 cosine; 0.72 when the pin has no reference)",
};
const REF_NEUTRAL = 0.72; // same as carpics.py: value of ref_sim for pins without a reference picture
const fv = (f, k) => (k in f ? f[k] : k === "ref_sim" ? REF_NEUTRAL : 0);
const wv = (k) => W.w[k] || 0;

function score(f) {
  let z = W.bias;
  for (const k of FEAT) z += wv(k) * ((fv(f, k) - (W.mean[k] || 0)) / (W.std[k] || 1));
  return 1 / (1 + Math.exp(-z));
}

function save() {
  localStorage.setItem(LS, JSON.stringify(labels));
  $("#nlab").textContent = Object.keys(labels).length;
}

function list() {
  const ids = Object.keys(M.items);
  $("#list").innerHTML = ids.map((id) => {
    const it = M.items[id];
    const n = it.frames.filter((f) => f.file in labels).length;
    return `<a href="#${id}" data-id="${id}"><span class="cnt">${n}/${it.frames.length}</span>${it.title}<small>${it.source}</small></a>`;
  }).join("");
}

function show(id) {
  cur = id;
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("on", a.dataset.id === id));
  const it = M.items[id];
  if (!it) { $("#head").innerHTML = `<p class="empty">Pick a video on the left.</p>`; $("#grid").innerHTML = ""; return; }
  $("#head").innerHTML = `<h2>${it.title}</h2><p><a href="${it.url}" target="_blank" rel="noopener">${it.source}</a> ·
    window ${it.window[0]}–${it.window[1]} s (${it.window_how}) · ${it.candidates_scored} vehicle boxes scored, ${it.frames.length} distinct shots kept</p>`;
  const top = +$("#topn").value;
  const fr = it.frames.map((f) => ({ ...f, s: score(f.f) })).sort((a, b) => b.s - a.s).slice(0, top);
  if (!fr.length) { $("#grid").innerHTML = `<p class="empty">No vehicle detected in this window.</p>`; return; }
  $("#grid").innerHTML = fr.map((f, i) => {
    const l = labels[f.file];
    const rows = FEAT.map((k) => `<tr><td title="${HELP[k]}">${k}</td><td class="c">${fv(f.f, k).toFixed(3)}</td><td class="c">${(wv(k) * ((fv(f.f, k) - (W.mean[k] || 0)) / (W.std[k] || 1))).toFixed(2)}</td></tr>`).join("");
    return `<div class="card ${i === 0 ? "best" : ""} ${l === 1 ? "up" : l === 0 ? "down" : ""}" data-file="${f.file}">
      <span class="rank">#${i + 1}</span>
      <img loading="lazy" src="data/${f.file}" alt="candidate ${i + 1}">
      <div class="meta"><span class="s">${(f.s * 100).toFixed(1)}</span><span class="t">${f.t.toFixed(1)} s · ${f.cls}</span>
        <span class="votes"><button data-v="1" title="good popup picture">👍</button><button data-v="0" title="bad">👎</button></span></div>
      <details><summary>features</summary><table><tr><td></td><td class="c">value</td><td class="c">contrib</td></tr>${rows}</table></details>
    </div>`;
  }).join("");
}

function weightsPanel() {
  $("#weights").innerHTML = FEAT.map((k) => `<label title="${HELP[k]}">${k}<input type="range" min="-60" max="60" step="0.5" value="${wv(k)}" data-k="${k}"><span>${wv(k).toFixed(1)}</span></label>`).join("")
    + `<label title="intercept">bias<input type="range" min="-10" max="10" step="0.1" value="${W.bias}" data-k="__bias"><span>${W.bias.toFixed(1)}</span></label>`
    + `<div class="wbtn"><button id="wreset">Reset to ${M.weights.version}</button><button id="wcopy">Copy weights JSON</button></div>`;
}

document.addEventListener("input", (e) => {
  const k = e.target.dataset && e.target.dataset.k;
  if (!k) return;
  const v = +e.target.value;
  if (k === "__bias") W.bias = v; else W.w[k] = v;
  e.target.nextElementSibling.textContent = v.toFixed(1);
  $("#weightsver").textContent = "weights: edited";
  show(cur);
});

document.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.v !== undefined) {
    const file = b.closest(".card").dataset.file, v = +b.dataset.v;
    if (labels[file] === v) delete labels[file]; else labels[file] = v;
    save(); list(); show(cur);
  } else if (b.id === "toggleW") $("#weights").hidden = !$("#weights").hidden;
  else if (b.id === "wreset") { W = structuredClone(M.weights); weightsPanel(); $("#weightsver").textContent = `weights: ${W.version}`; show(cur); }
  else if (b.id === "wcopy") navigator.clipboard.writeText(JSON.stringify(W, null, 1));
  else if (b.id === "export") {
    const rows = [];
    for (const [id, it] of Object.entries(M.items))
      for (const f of it.frames) if (f.file in labels) rows.push({ quest: id, file: f.file, t: f.t, f: f.f, label: labels[f.file] });
    const blob = new Blob([JSON.stringify({ exported: new Date().toISOString(), features: FEAT, rows }, null, 1)], { type: "application/json" });
    const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: "carpics-labels.json" });
    a.click();
  }
});

$("#import").addEventListener("change", async (e) => {
  const d = JSON.parse(await e.target.files[0].text());
  for (const r of d.rows || []) labels[r.file] = r.label;
  save(); list(); show(cur);
});
$("#topn").addEventListener("change", () => show(cur));
window.addEventListener("hashchange", () => show(location.hash.slice(1)));

fetch("data/manifest.json").then((r) => r.json()).then((m) => {
  M = m; W = structuredClone(m.weights); FEAT = m.features;
  $("#weightsver").textContent = `weights: ${W.version}`;
  weightsPanel(); save(); list();
  show(location.hash.slice(1) || Object.keys(M.items)[0]);
});
