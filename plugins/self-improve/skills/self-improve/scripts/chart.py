"""Draw evidence as a self-contained HTML page.

  chart.py REPORT.json OUT.html           a run.py report's benchmark stage (from
                                          paired_gate.py or the same sample lines):
                                          every sample, reference against candidate
  chart.py --search RESULTS.json OUT.html search.py --out results: every candidate's
                                          paired improvements, the noise band, the
                                          winner, and the candidates the check rejected
"""
import html
import json
from pathlib import Path
import re
import statistics
import sys

SAMPLE = re.compile(r"^(\d+) (?:(ref-a|ref-b|cand) )?(.+?):? (?:ready )?([\d.]+) (\S+?)(?:,|$)")
METRIC = re.compile(r"^Metric: (.+?) \((.+?)\)", re.M)
PAGE = """<!doctype html><meta charset="utf-8"><title>%(title)s</title>
<style>
:root{--ref:var(--chart-1,#3b7dd8);--cand:var(--chart-2,#d9822b)}
body{font-family:var(--font-sans,system-ui,sans-serif);color:var(--foreground,#1a1a1a);margin:0}
h1{font-size:15px;margin:0 0 2px}p{margin:0;color:var(--muted-foreground,#6b6b6b);font-size:12px}
.tiles{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.tile{flex:1 1 130px;border:1px solid var(--border,#ddd);border-radius:var(--radius,8px);padding:10px 12px}
.tile b{display:block;font-size:20px;font-weight:600}.tile span{font-size:12px;color:var(--muted-foreground,#6b6b6b)}
svg{width:100%%;height:auto;display:block}svg text{fill:var(--foreground,#1a1a1a);font-size:12px}
svg .dim{fill:var(--muted-foreground,#6b6b6b);font-size:11px}
.legend{display:flex;gap:16px;font-size:12px;margin-top:4px}.legend i{display:inline-block;width:9px;height:9px;border-radius:50%%;margin-right:5px}
#tip{position:fixed;pointer-events:none;background:var(--popover,#fff);color:var(--popover-foreground,#111);border:1px solid var(--border,#ccc);border-radius:6px;padding:4px 8px;font-size:12px;display:none}
circle:hover{stroke:var(--foreground,#111);stroke-width:1.5}
</style>
<h1>%(title)s</h1><p>%(subtitle)s</p>
<div class="tiles">%(tiles)s</div>
%(svg)s
<div class="legend"><span><i style="background:var(--ref)"></i>%(ref)s (reference)</span><span><i style="background:var(--cand)"></i>%(cand)s (candidate)</span><span>│ median</span></div>
<div id="tip"></div>
<script>
const tip=document.getElementById("tip");
document.querySelectorAll("circle").forEach(c=>{
  c.addEventListener("mousemove",e=>{tip.textContent=c.dataset.tip;tip.style.display="block";
    tip.style.left=Math.min(e.clientX+12,innerWidth-tip.offsetWidth-4)+"px";tip.style.top=e.clientY+12+"px"});
  c.addEventListener("mouseleave",()=>tip.style.display="none")});
</script>
"""


def search_chart(results_path, out_path):
    results = json.loads(Path(results_path).read_text())
    metric = results["metric"]
    noise = results["noise_floor_percent"]
    rows = results["ranking"][:15]
    winner = (results.get("winner") or {}).get("values")
    values = [g for r in rows for g in r["samples"] if g is not None] + [noise, -noise, 0]
    low, high = min(values), max(values)
    pad = (high - low) * 0.08 or 1
    low, high = low - pad, high + pad
    width, left, right, row = 700, 230, 688, 26
    x = lambda v: left + (right - left) * (v - low) / (high - low)
    height = 40 + row * len(rows) + 40
    base = 30 + row * len(rows)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Paired improvement '
             f'of every screened candidate against the reference">',
             f'<rect x="{x(-noise):.1f}" y="20" width="{x(noise) - x(-noise):.1f}" '
             f'height="{base - 16}" fill="var(--muted,#eee)"/>',
             f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="20" y2="{base + 4}" '
             f'stroke="var(--muted-foreground,#888)" stroke-width="1"/>']
    step = next(m * 10 ** e for e in range(-3, 6) for m in (1, 2, 5) if (high - low) / (m * 10 ** e) <= 8)
    tick = step * (int(low / step) - 1)
    while tick <= high:
        if tick >= low:
            parts.append(f'<text class="dim" x="{x(tick):.1f}" y="{base + 18}" '
                         f'text-anchor="middle">{tick:g}%</text>')
        tick += step
    parts.append(f'<text class="dim" x="{right}" y="{base + 34}" text-anchor="end">paired '
                 f'improvement over the reference, better to the right; shaded band is the '
                 f'noise floor ±{noise:.1f}%</text>')
    for i, r in enumerate(rows):
        y = 32 + i * row
        is_winner = r["values"] == winner
        color = "var(--cand)" if is_winner else "var(--ref)"
        name = ", ".join(f"{k}={v if not isinstance(v, list) else '+'.join(map(str, v)) or '∅'}"
                         for k, v in r["values"].items())
        weight = ' font-weight="600"' if is_winner else ""
        parts.append(f'<text x="{left - 8}" y="{y + 4}" text-anchor="end"{weight}>'
                     f'{html.escape(name[:34])}</text>')
        for j, g in enumerate(r["samples"]):
            if g is None:
                continue
            tip = html.escape(f"{name}: sample {j + 1}, {g:+.2f}%", quote=True)
            parts.append(f'<circle cx="{x(g):.1f}" cy="{y + ((j * 5) % 11) - 5}" r="3.5" '
                         f'fill="{color}" fill-opacity="0.75" data-tip="{tip}"/>')
        m = r["median_improvement_percent"]
        if m != float("-inf"):
            parts.append(f'<line x1="{x(m):.1f}" x2="{x(m):.1f}" y1="{y - 9}" y2="{y + 9}" '
                         f'stroke="var(--foreground,#111)" stroke-width="2"/>')
    parts.append("</svg>")
    rejected = results.get("rejected_by_check") or []
    best = rows[0]["median_improvement_percent"] if rows else 0
    tiles = [(f"{len(results['ranking'])}", "candidates screened"),
             (f"{len(rejected)}", "rejected by the behavior check"),
             (f"{best:.1f}%", "best screened improvement (biased upward)"),
             (f"{noise:.1f}%", "noise floor (reference vs itself)"),
             ("none" if not winner else ", ".join(f"{k}={v if not isinstance(v, list) else '+'.join(map(str, v)) or '∅'}"
                                                 for k, v in winner.items()),
              "winner, to confirm with paired_gate.py")]
    legend = (f'<span><i style="background:var(--cand)"></i>winner</span>'
              f'<span><i style="background:var(--ref)"></i>other candidates</span><span>│ median</span>')
    note = "".join(f"<p>rejected by check: {html.escape(json.dumps(v))}</p>" for v in rejected)
    page = PAGE.split('<div class="legend">')[0] + f'<div class="legend">{legend}</div>{note}' + \
        '<div id="tip"></div>' + PAGE.split('<div id="tip"></div>')[1]
    Path(out_path).write_text(page % {
        "title": html.escape(f"Search: {metric['label']} ({results['strategy']})"),
        "subtitle": html.escape(f"{metric['direction']} {metric['unit']} is better; "
                                f"each dot is one round's paired improvement"),
        "tiles": "".join(f'<div class="tile"><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>'
                         for v, k in tiles),
        "svg": "".join(parts)})


def main():
    if sys.argv[1:2] == ["--search"]:
        return search_chart(*sys.argv[2:])
    report_path, out_path = sys.argv[1:]
    report = json.loads(Path(report_path).read_text())
    bench = next((c for c in report["checks"] if c["stage"] == "benchmark"), None)
    if bench is None:
        sys.exit("report has no benchmark stage")
    text = bench["output"]
    series = {}
    for line in text.splitlines():
        if m := SAMPLE.match(line):
            series.setdefault(m[3], []).append((int(m[1]), float(m[4])))
    if len(series) != 2:
        sys.exit(f"expected two variants, found {list(series)}")
    # The candidate is the variant in the "cand" slot, or the second positional image.
    names = list(series)
    cand = next((m[3] for line in text.splitlines()
                 if (m := SAMPLE.match(line)) and m[2] == "cand"), None)
    if cand is None:
        order = re.findall(r"^(.+?): median", text, re.M)
        cand = order[1] if len(order) > 1 else names[1]
    ref = next(n for n in names if n != cand)
    metric = METRIC.search(text)
    label, unit = (metric[1], metric[2]) if metric else ("metric", "ms")
    med = {n: statistics.median(ms for _, ms in series[n]) for n in names}

    def find(pattern, default="n/a"):
        m = re.search(pattern, text)
        return m[1] if m else default

    accepted = bench["exit"] == 0
    tiles = [(f"{med[ref]:.0f} → {med[cand]:.0f} {unit}", f"median {label}"),
             (find(r"median paired improvement (-?[\d.]+%)"), "median paired improvement"),
             (find(r"Candidate won (\d+/\d+)"), "pairs won by candidate"),
             (find(r"noise floor ([\d.]+%)"), "noise floor (reference vs itself)")]
    for m in re.finditer(r"^Guard (\S+): reference ([\d.]+), candidate ([\d.]+), "
                         r"([+-][\d.]+)% worse", text, re.M):
        tiles.append((f"{float(m[2]):.4g} → {float(m[3]):.4g}", f"guard {m[1]} ({m[4]}% worse)"))
    tiles.append(("Accepted" if accepted else "Rejected", "gate verdict"))

    width, left, right, row = 700, 12, 688, 62
    top = max(ms for n in names for _, ms in series[n])
    step = next(m * 10 ** e for e in range(-3, 12) for m in (1, 2, 5) if top / (m * 10 ** e) <= 8)
    limit = step * (int(top / step) + 1)
    x = lambda ms: left + (right - left) * ms / limit
    parts = [f'<svg viewBox="0 0 {width} {2 * row + 70}" role="img" aria-label="{html.escape(label)} '
             f'for every sample, {html.escape(ref)} against {html.escape(cand)}">']
    base = 2 * row + 30
    for tick in (step * k for k in range(int(limit / step) + 1)):
        parts.append(f'<line x1="{x(tick):.1f}" x2="{x(tick):.1f}" y1="8" y2="{base}" '
                     f'stroke="var(--border,#ddd)" stroke-width="1"/>'
                     f'<text class="dim" x="{x(tick):.1f}" y="{base + 14}" text-anchor="middle">{tick:g}</text>')
    parts.append(f'<text class="dim" x="{right}" y="{base + 32}" text-anchor="end">'
                 f'{html.escape(label)} ({html.escape(unit)}); one dot per sample</text>')
    for i, (name, color) in enumerate(((ref, "--ref"), (cand, "--cand"))):
        mid = 46 + i * row
        for j, (round_, ms) in enumerate(series[name]):
            y = mid + ((j * 7) % 21) - 10
            tip = html.escape(f"{name}, round {round_}: {ms:.1f} {unit}", quote=True)
            parts.append(f'<circle cx="{x(ms):.1f}" cy="{y}" r="4.5" fill="var({color})" '
                         f'fill-opacity="0.8" stroke="var(--background,#fff)" stroke-width="1" '
                         f'data-tip="{tip}"/>')
        mx = x(med[name])
        anchor, dx = ("end", -6) if mx > width * 0.8 else ("start", 6)
        parts.append(f'<line x1="{mx:.1f}" x2="{mx:.1f}" y1="{mid - 20}" y2="{mid + 20}" '
                     f'stroke="var(--foreground,#111)" stroke-width="2"/>'
                     f'<text x="{mx + dx:.1f}" y="{mid - 22}" text-anchor="{anchor}">'
                     f'{html.escape(name)} · {med[name]:.0f} {html.escape(unit)}</text>')
    parts.append("</svg>")
    Path(out_path).write_text(PAGE % {
        "title": html.escape(report["target"]),
        "subtitle": html.escape(f"revision {report.get('revision') or 'unrecorded'}; "
                                f"{len(series[cand])} candidate samples, {len(series[ref])} reference samples"),
        "tiles": "".join(f'<div class="tile"><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>'
                         for v, k in tiles),
        "svg": "".join(parts), "ref": html.escape(ref), "cand": html.escape(cand)})


if __name__ == "__main__":
    main()
