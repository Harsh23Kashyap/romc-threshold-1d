import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface SeedRow { seed: number; eps: number; n_regions: number; js_distance_truth: number; js_distance_abc_eps: number }

const PREFS_KEY = "romc-elfi-threshold-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const chart = document.querySelector<HTMLElement>("#chart")!;
const SVG = "http://www.w3.org/2000/svg";

const fmt = (x: number) => x.toFixed(4);

function claimValue(data: StudyData, id: string, index: number): number {
  const c = data.claims.find((k) => k.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return Number(c.display_values[index]);
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function drawChart(rows: Map<number, { hi: SeedRow; lo: SeedRow }>, targetHi: number, targetLo: number, selected: number): void {
  const W = 520, H = 400, x0 = 120, x1 = 400, top = 32, bottom = 360;
  let max = 0;
  for (const r of rows.values()) max = Math.max(max, r.hi.js_distance_truth, r.lo.js_distance_truth);
  max *= 1.08;
  const y = (v: number) => bottom - (v / max) * (bottom - top);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Slope chart of JS distance to the exact posterior for 24 seeds, eps 0.75 on the left and eps 0.25 on the right; seed ${selected} highlighted` });
  root.appendChild(svg("line", { x1: x0, x2: x0, y1: top - 8, y2: bottom, stroke: "rgba(230,236,233,0.18)" }));
  root.appendChild(svg("line", { x1: x1, x2: x1, y1: top - 8, y2: bottom, stroke: "rgba(230,236,233,0.18)" }));
  root.appendChild(svg("line", { x1: x0 - 8, x2: x1 + 8, y1: bottom, y2: bottom, stroke: "rgba(230,236,233,0.18)" }));
  for (const [label, x] of [["eps 0.75", x0], ["eps 0.25", x1]] as const) {
    const t = svg("text", { x, y: H - 12, "text-anchor": "middle", "font-size": 13, class: "threshold-label" });
    t.textContent = label;
    root.appendChild(t);
  }
  const yl = svg("text", { x: 12, y: top - 14, "font-size": 12 });
  yl.textContent = "JS distance to exact posterior (0 at the base line)";
  root.appendChild(yl);
  for (const [seed, r] of rows) {
    if (seed === selected) continue;
    root.appendChild(svg("line", { x1: x0, x2: x1, y1: y(r.hi.js_distance_truth), y2: y(r.lo.js_distance_truth), stroke: "#6f817c", "stroke-width": 1, "stroke-opacity": 0.7 }));
  }
  root.appendChild(svg("line", { x1: x0, x2: x1, y1: y(targetHi), y2: y(targetLo), stroke: "#d9b46a", "stroke-width": 2, "stroke-dasharray": "6 5" }));
  const tLab = svg("text", { x: x1 + 10, y: y(targetLo) + 4, "font-size": 12, fill: "#d9b46a" });
  tLab.textContent = "ABC target";
  root.appendChild(tLab);
  const s = rows.get(selected)!;
  root.appendChild(svg("line", { x1: x0, x2: x1, y1: y(s.hi.js_distance_truth), y2: y(s.lo.js_distance_truth), stroke: "#1eadad", "stroke-width": 3 }));
  for (const [x, v] of [[x0, s.hi.js_distance_truth], [x1, s.lo.js_distance_truth]]) {
    root.appendChild(svg("circle", { cx: x, cy: y(v), r: 5, fill: "#1eadad" }));
  }
  const l1 = svg("text", { x: x0 - 10, y: y(s.hi.js_distance_truth) + 4, "text-anchor": "end", "font-size": 12, fill: "#e6ece9" });
  l1.textContent = `seed ${selected}  ${fmt(s.hi.js_distance_truth)}`;
  const l2 = svg("text", { x: x1 + 10, y: y(s.lo.js_distance_truth) + 4, "font-size": 12, fill: "#e6ece9" });
  l2.textContent = fmt(s.lo.js_distance_truth);
  root.append(l1, l2);
  const key = el("div", { class: "phone-chart-key" });
  key.append(
    el("p", {}, "JS distance to the exact posterior. Zero is at the bottom."),
    el("p", { class: "seed-key" },
      `Highlighted seed ${selected}, from left to right: ${fmt(s.hi.js_distance_truth)} → ${fmt(s.lo.js_distance_truth)}`),
    el("p", { class: "target-key" },
      `Dashed ABC reference, from left to right: ${fmt(targetHi)} → ${fmt(targetLo)}`),
  );
  chart.replaceChildren(root, key);
}

function render(data: StudyData): void {
  const rows = new Map<number, { hi: SeedRow; lo: SeedRow }>();
  for (const r of data.seeds as SeedRow[]) {
    const entry = rows.get(r.seed) ?? ({} as { hi: SeedRow; lo: SeedRow });
    if (r.eps === 0.75) entry.hi = r; else if (r.eps === 0.25) entry.lo = r;
    rows.set(r.seed, entry);
  }
  const seeds = [...rows.keys()].sort((a, b) => a - b);
  const targetHi = claimValue(data, "C3", 0), targetLo = claimValue(data, "C3", 2);
  const meanHi = claimValue(data, "C2", 1), meanLo = claimValue(data, "C2", 3);
  const prefs = readPrefs(PREFS_KEY, { seed: seeds[0] });
  let selected = seeds.includes(Number(prefs.seed)) ? Number(prefs.seed) : seeds[0];

  const select = el("select", { id: "seed" });
  for (const s of seeds) select.appendChild(el("option", { value: String(s) }, `Seed ${s}`));
  const label = el("label", { for: "seed" }, "Seed");
  label.appendChild(select);
  const prev = el("button", { type: "button", id: "prev" }, "Previous seed");
  const next = el("button", { type: "button", id: "next" }, "Next seed");
  const play = el("button", { type: "button", id: "play" }, "Play through seeds");
  const pause = el("button", { type: "button", id: "pause" }, "Pause");
  const playstate = el("span", { id: "playstate", "aria-live": "polite" }, "stopped");
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export seed evidence card");
  const controls = el("div", { class: "controls" });
  controls.append(label, prev, next, play, pause, playstate, exportBtn);
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playstate.hidden = true; }

  const cards = el("div", { class: "cards stack-grid" });
  const compare = el("div", { class: "compare", id: "compare" });
  app.replaceChildren(controls, cards, compare);

  const card = (title: string, r: SeedRow, target: number) => {
    const c = el("article", { class: "card" });
    c.appendChild(el("h3", {}, title));
    const dl = el("dl", { class: "pair-list" });
    const closer = r.js_distance_abc_eps < r.js_distance_truth ? "the ABC target" : "the exact posterior";
    for (const [k, v, ...rest] of [
      ["Regions kept", String(r.n_regions)],
      ["JS distance to exact posterior", fmt(r.js_distance_truth)],
      ["JS distance to ABC target", fmt(r.js_distance_abc_eps)],
      ["ABC target to exact posterior", fmt(target)],
      ["Estimate is closer to", closer, "word"],
    ]) { dl.append(el("dt", {}, k), el("dd", rest.length ? { class: "word" } : {}, v)); }
    c.appendChild(dl);
    return c;
  };

  const show = (seed: number) => {
    selected = seed;
    select.value = String(seed);
    const r = rows.get(seed)!;
    cards.replaceChildren(card("At the paper's setting, eps 0.75", r.hi, targetHi), card("At the lower threshold, eps 0.25", r.lo, targetLo));
    const diff = r.lo.js_distance_truth - r.hi.js_distance_truth;
    compare.replaceChildren(
      el("h3", {}, `Seed ${seed}: change from eps 0.75 to eps 0.25`),
      el("p", { id: "result" }, `JS distance to the exact posterior changed by ${diff >= 0 ? "+" : ""}${fmt(diff)} (${diff < 0 ? "improved" : "worse"}). Across all 24 seeds the means were ${meanHi} and ${meanLo}.`),
    );
    drawChart(rows, targetHi, targetLo, seed);
    writePrefs(PREFS_KEY, { seed });
  };

  const idx = () => seeds.indexOf(selected);
  const playback = new Playback(seeds.length, 700, (i) => show(seeds[i]), (st) => { playstate.textContent = st; });
  select.addEventListener("change", () => show(Number(select.value)));
  prev.addEventListener("click", () => show(seeds[Math.max(0, idx() - 1)]));
  next.addEventListener("click", () => show(seeds[Math.min(seeds.length - 1, idx() + 1)]));
  play.addEventListener("click", () => { if (idx() >= seeds.length - 1) playback.jump(0); else playback.jump(idx()); playback.play(); });
  pause.addEventListener("click", () => playback.pause());
  exportBtn.addEventListener("click", () => {
    const r = rows.get(selected)!;
    downloadJson(`romc-threshold-seed-${selected}.json`, {
      kind: "romc-threshold-seed-card",
      seed: selected,
      rows: [r.hi, r.lo],
      paired_difference_js_distance_truth: r.lo.js_distance_truth - r.hi.js_distance_truth,
      abc_target_js_distance: { "0.75": targetHi, "0.25": targetLo },
      source: "results/extension/per-seed.jsonl via website/public/data.json",
    }, data, ["C1", "C2", "C3", "C4"]);
  });

  const ev = document.querySelector<HTMLElement>("#evidence-list");
  if (ev) ev.replaceChildren(...data.claims.map((c) => el("li", {}, `${c.id}: ${c.text}`)));
  show(selected);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seed rows");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
