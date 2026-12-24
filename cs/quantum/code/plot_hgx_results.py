"""Render the report figures from a verified study. No solver is imported."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator
from summarize_results import (
    DEFAULT, SOLVERS, aggregate, checked_groups, elimination_summary, reachability,
)

# The line symbols and bar order also distinguish series in grayscale.
STYLES = (
    ("Penalty", "#b7bdc4", "#59616d", "s", "--"),
    ("Cyclic", "#ff922e", "#d46700", "^", "-."),
    ("HEA", "#627684", "#354654", "D", ":"),
    ("Choco-Q", "#1f77b4", "#1468a4", "o", "-"),
)
RC = {
    "font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 12.5,
    "svg.fonttype": "path", "svg.hashsalt": "chocoq-hpca-2025",
    "axes.linewidth": .65, "axes.axisbelow": True, "axes.spines.top": False,
    "axes.spines.right": False, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": .65, "ytick.major.width": .65, "figure.facecolor": "white",
    "grid.color": "#a5a8ab", "grid.linestyle": (0, (2, 3)), "grid.linewidth": .48,
}


def axes_pair():
    fig, (left, right) = plt.subplots(1, 2, figsize=(8.5, 2.78))
    fig.subplots_adjust(left=.06, right=.987, bottom=.21, top=.78, wspace=.225)
    for ax in (left, right):
        ax.grid(axis="y")
    return fig, left, right


def label(ax, letter, title):
    ax.set_xlabel(r"$\mathbf{(" + letter + ")}$  " + title, labelpad=6, fontsize=13)


def finish(fig, first_ax, target, desc, legend_cols=4):
    if legend_cols:
        handles, labels = first_ax.get_legend_handles_labels()
        fig.legend(handles, labels, ncol=legend_cols, loc="upper center", frameon=False, handlelength=1.7,
                   borderaxespad=.12, labelspacing=.3, handletextpad=.5, columnspacing=1.9)
    fig.savefig(target, format="svg", facecolor="white", bbox_inches="tight", pad_inches=.08,
                metadata={"Date": None, "Title": desc, "Creator": "Choco-Q project"})
    plt.close(fig)
    return target


def plot_deeper_baselines(data, names, depth, outdir):
    fig, axes = plt.subplots(2, 2, figsize=(8.5, 4.75))
    fig.subplots_adjust(left=.075, right=.976, bottom=.105, top=.862, wspace=.22, hspace=.54)
    series = [
        ("baselines", solver, depth, name, color, marker)
        for solver, (name, _, color, marker, _) in zip(SOLVERS[:-1], STYLES[:-1])
    ]
    name, _, color, marker, _ = STYLES[-1]
    series.append(("a", SOLVERS[-1], 1, name, color, marker))
    if ("choco", names[0], SOLVERS[-1], depth) in data:
        series.append(("choco", SOLVERS[-1], depth, name, color, "P"))

    spacing = .66 / (len(series) - 1)
    metrics = (
        ("success_rate", "a", "Mean success rate (%)"),
        ("in_constraints_rate", "b", "Mean in-constraints rate (%)"),
        ("coverage", "c", "Instances with at least one hit (%)"),
        ("culled_depth", "d", "Mean CX depth"),
    )
    for ax, (key, letter, title) in zip(axes.flat, metrics):
        for i, (section, solver, layers, name, color, marker) in enumerate(series):
            rows = [data[section, bench, solver, layers] for bench in names]
            if key == "coverage":
                values = [100 * (r["instances"] - r["zero_hits"]) / r["instances"] for r in rows]
            else:
                values = [r[key] for r in rows]
            y = [j - .33 + i * spacing for j in range(len(names))]
            ax.scatter(values, y, color=color, marker=marker, s=20, label=f"{name} ({layers}L)")
        if key in ("success_rate", "in_constraints_rate"):
            ax.set_xscale("symlog", linthresh=.001)
            ax.set_xlim(-.00012, 138)
            ax.set_xticks([0, .001, .01, .1, 1, 10, 100],
                          ["0", "0.001", "0.01", "0.1", "1", "10", "100"])
        elif key == "coverage":
            ax.set_xlim(-3, 105)
            ax.set_xticks([0, 25, 50, 75, 100])
        else:
            ax.set_xlim(left=0)
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        ax.set_yticks(range(len(names)), names)
        ax.set_ylim(len(names) - .48, -.48)
        ax.tick_params(labelsize=10.5)
        ax.grid(axis="x")
        label(ax, letter, title)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=len(series), loc="upper center", frameon=False,
               bbox_to_anchor=(.5, .983), borderaxespad=0, handlelength=1.35,
               handletextpad=.42, columnspacing=1.45)
    target = outdir / "exp_deeper_baselines.svg"
    fig.savefig(target, format="svg", facecolor="white",
                metadata={"Date": None, "Title": "Benchmark results by solver and layer count",
                          "Creator": "Choco-Q project"})
    plt.close(fig)
    stack_baselines_for_mobile(target)
    return target


def stack_baselines_for_mobile(path):
    svg = path.read_text(encoding="utf-8")
    _, _, width, height = map(float, ET.fromstring(svg).get("viewBox").split())
    column = .51 * width
    legend_height, midline = .11 * height, .55 * height
    panels = [f'<svg width="{width}" height="{legend_height}" '
              f'viewBox="0 0 {width} {legend_height}"><use xlink:href="#figure_1"/></svg>']
    y = legend_height
    for start, stop in ((legend_height, midline), (midline, height)):
        panel_height = (stop - start) / .51
        for x in (0, column):
            panels.append(
                f'<svg y="{y}" width="{width}" height="{panel_height}" '
                f'viewBox="{x} {start} {column} {stop-start}" overflow="hidden">'
                '<use xlink:href="#figure_1"/></svg>'
            )
            y += panel_height
    portrait = f"""
<style>
@media (min-aspect-ratio: 48/100) and (max-aspect-ratio: 52/100) {{
  #landscape {{ display: none }}
  #portrait {{ display: inline }}
}}
</style>
<use id="landscape" xlink:href="#figure_1"/>
<g id="portrait" display="none">
  <rect width="{width}" height="{y}" fill="white"/>
  {"".join(panels)}
</g>
"""
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" ', 1)
    svg = svg.replace('<g id="figure_1">', '<defs><g id="figure_1">', 1)
    path.write_text(svg.replace("</svg>", "</defs>" + portrait + "</svg>", 1), encoding="utf-8")


def plot_reachability(rows, outdir):
    fig, ax = plt.subplots(figsize=(7.8, 3.35))
    fig.subplots_adjust(left=.09, right=.97, top=.76, bottom=.20)
    names = [row["bench"] for row in rows]
    totals = [0] * len(rows)
    categories = (
        ("instances_with_hit", "Sampled an optimum", "#1f77b4", "white"),
        ("path_but_not_sampled", "One-layer path, no hit", "#aad0e4", "#192633"),
        ("need_more_layers", "Path requires more layers", "#ffd5a1", "#192633"),
        ("disconnected", "No path", "#d7dce1", "#192633"),
    )
    for key, title, color, ink in categories:
        counts = [row[key] for row in rows]
        ax.barh(names, counts, left=totals, height=.60, color=color, label=title,
                edgecolor="#111111", linewidth=.48)
        for i, (left, count) in enumerate(zip(totals, counts)):
            if count > 0:
                ax.text(left + count/2, i, str(count), ha="center", va="center",
                        color=ink, fontsize=11.5)
        totals = [left + count for left, count in zip(totals, counts)]
    ax.invert_yaxis()
    ax.set_xlim(0, max(totals))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.set_xlabel("Number of instances")
    ax.grid(axis="x")
    return finish(fig, ax, outdir / "exp_reachability.svg",
                  "Reachability and sampling outcomes for one-layer Choco-Q", legend_cols=2)


def plot_elimination(rows, outdir):
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.8, 2.72))
    names = tuple(dict.fromkeys(row["bench"] for row in rows))
    fig.subplots_adjust(left=.085, right=.98, bottom=.26, top=.84 if len(names) > 1 else .96, wspace=.24)
    x = sorted({row["frozen"] for row in rows})
    width = .33 if len(names) > 1 else .60
    for ax, key, color, heading in (
        (left, "mean_cx_depth_per_circuit", "#1f77b4", "CX depth per circuit"),
        (right, "circuit_evaluations", "#ff922e", "Sampling batches per instance"),
    ):
        maximum = 0
        for i, name in enumerate(names):
            keep = [row for row in rows if row["bench"] == name and row[key] != ""]
            values = [row[key] for row in keep]
            offset = (i - (len(names) - 1) / 2) * (width + .028)
            palette = ("#1f77b4", "#ff922e")
            bars = ax.bar([row["frozen"] + offset for row in keep], values, width=width,
                          color=palette[i] if len(names) > 1 else color, label=name,
                          edgecolor="#111111", linewidth=.48)
            labels = [f"{value:.2f}".rstrip("0").rstrip(".") if ax is left else f"{value:.1f}" for value in values]
            ax.bar_label(bars, labels=labels, padding=3, fontsize=10 if len(names) > 1 else 11.5)
            maximum = max(maximum, max(values, default=0))
        ax.set_ylim(0, maximum * 1.22 or 1)
        if len(names) > 1:
            ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), frameon=False, ncol=2, fontsize=10.5)
        ax.set_xticks(x, [f"$h={value}$" for value in x])
        ax.grid(axis="y")
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        label(ax, "a" if ax is left else "b", heading)
    target = finish(fig, left, outdir / "exp_elimination_tradeoff.svg",
                    "CX depth and sampling costs as more variables are fixed", legend_cols=0)
    stack_elimination_for_mobile(target)
    return target


def stack_elimination_for_mobile(path):
    svg = path.read_text(encoding="utf-8")
    _, _, width, height = map(float, ET.fromstring(svg).get("viewBox").split())
    half = width / 2
    stacked = []
    for i in range(2):
        stacked.append(
            f'<svg y="{i*2*height}" width="{width}" height="{2*height}" '
            f'viewBox="{i*half} 0 {half} {height}">'
            '<use xlink:href="#elimination-panels"/></svg>'
        )
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" ', 1)
    svg = svg.replace("</defs>", '<g id="elimination-panels">', 1)
    content = f"""
</g></defs>
<style>
@media (min-aspect-ratio: 7/10) and (max-aspect-ratio: 3/4) {{
  #landscape {{ display: none }}
  #portrait {{ display: inline }}
}}
</style>
<use id="landscape" xlink:href="#elimination-panels"/>
<g id="portrait" display="none">
  <rect width="{width}" height="{4*height}" fill="white"/>
  {"".join(stacked)}
</g></svg>"""
    path.write_text(svg.replace("</svg>", content, 1), encoding="utf-8")


def stack_for_mobile(path):
    """Reuse both axes and their shared legend in the report's portrait viewport."""
    svg = path.read_text(encoding="utf-8")
    width = float(ET.fromstring(svg).get("viewBox").split()[2])
    # Only the report's mobile CSS requests this aspect ratio. Keep the
    # original landscape artwork for print and standalone SVG viewers.
    portrait = f"""
<style>
@media (min-aspect-ratio: 5/6) and (max-aspect-ratio: 6/7) {{
  #figure_1 {{ display: none }}
  #stacked {{ display: inline }}
}}
</style>
<g id="stacked" display="none">
  <rect width="{width}" height="{1.18*width}" fill="white"/>
  <use xlink:href="#legend_1" transform="translate({-.25*width},4) scale(1.50)"/>
  <use xlink:href="#axes_1" transform="translate({.018*width},{-.065*width}) scale(2)"/>
  <use xlink:href="#axes_2" transform="translate({-1.018*width},{.495*width}) scale(2)"/>
</g>"""
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" ', 1)
    path.write_text(svg.replace("</svg>", portrait + "\n</svg>"), encoding="utf-8")


def plot_study(path, outdir):
    study, groups = checked_groups(path)
    names = tuple(groups)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    data = {(r["experiment"], r["bench"], r["solver"], r["layers"]): r for r in aggregate(groups)}
    files = []
    with plt.rc_context(RC):
        fig, left, right = axes_pair()
        for ax, key in [(left, "success_rate"), (right, "in_constraints_rate")]:
            for i, (s, (name, color, *_)) in enumerate(zip(SOLVERS, STYLES)):
                x = [b + (i-1.5)*.19 for b in range(len(names))]
                y = [data["a", b, s, 1][key] for b in names]
                ax.bar(x, y, width=.182, color=color, label=name, edgecolor="#111111", linewidth=.48)
            ax.set_xticks(range(len(names)), names)
            ax.set_xlim(-.56, len(names)-.44)
            ax.set_ylim(0, 105)
            ax.set_yticks([0, 25, 50, 75, 100])
        label(left, "a", "Success rate (%)")
        label(right, "b", "In-constraints rate (%)")
        files.append(finish(fig, left, outdir / "exp_benchmark_comparison.svg",
                            f"One layer per method, {len(names)} benchmark groups"))
        if "F1" in groups:
            fig, left, right = axes_pair()
            for ax, key in [(left, "success_rate"), (right, "culled_depth")]:
                for s, (name, _, color, marker, linestyle) in zip(SOLVERS, STYLES):
                    x = list(range(1, 8))
                    y = [data["b", "F1", s, k][key] for k in x]
                    ax.plot(x, y, color=color, marker=marker, linestyle=linestyle, linewidth=1.45,
                            markersize=5.4, label=name, markeredgewidth=1.0,
                            markerfacecolor=color if s == "ChocoSolver" else "white")
                ax.set_xticks(range(1, 8))
                ax.set_xlim(.75, 7.25)
                ax.set_ylim(bottom=0)
                ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            label(left, "a", r"Success rate (%) vs. layers $L$")
            label(right, "b", r"CX depth vs. layers $L$")
            files.append(finish(fig, left, outdir / "exp_layer_sweep.svg",
                                "F1: success rate and two-qubit depth for one to seven layers"))
        depth = study["baseline_layers"]
        if depth > 1:
            files.append(plot_deeper_baselines(data, names, depth, outdir))
            fig, left, right = axes_pair()
            series = [
                ("a", "CyclicSolver", 1, "Cyclic, 1 layer", "#ffdaa8"),
                ("baselines", "CyclicSolver", depth, f"Cyclic, {depth} layers", STYLES[1][1]),
                ("a", "ChocoSolver", 1, "Choco-Q, 1 layer", STYLES[3][1]),
            ]
            for i, (section, solver, layers, title, color) in enumerate(series):
                rows = [data[section, b, solver, layers] for b in names]
                x = [b + (i-1)*.24 for b in range(len(names))]
                coverage = [100 * (r["instances"] - r["zero_hits"]) / r["instances"] for r in rows]
                for ax, y in [(left, coverage), (right, [r["success_rate"] for r in rows])]:
                    ax.bar(x, y, width=.23, color=color, label=title, edgecolor="#111111", linewidth=.48)
            for ax in (left, right):
                ax.set_xticks(range(len(names)), names)
                ax.set_xlim(-.56, len(names)-.44)
                ax.set_ylim(0, 105)
                ax.set_yticks([0, 25, 50, 75, 100])
            label(left, "a", "Instances with at least one hit (%)")
            label(right, "b", "Mean success rate (%)")
            files.append(finish(fig, left, outdir / "exp_hit_comparison.svg",
                                "Instances with at least one optimum versus mean success rate"))
            stack_for_mobile(files[-1])
        files.append(plot_reachability(list(reachability(groups)), outdir))
        frozen_selected = [row for row in elimination_summary(groups) if row["bench"] in ("F2", "G2")]
        if frozen_selected:
            files.append(plot_elimination(frozen_selected, outdir))
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=DEFAULT)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent/"graphs_related")
    args = parser.parse_args()
    for out in plot_study(args.study, args.outdir):
        print(out)
