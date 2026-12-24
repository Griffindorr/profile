"""Compile the LaTeX diagrams, and regenerate plots from the HGX study."""
import argparse
import os
from pathlib import Path
import re
from shutil import copy2
from subprocess import run, PIPE, STDOUT
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "graphs_related"
TEX = WORK / "tex"
FIGURES = {
    "three_cbo_models": "Feasible decisions and objective values for facility location, graph coloring and K-partition",
    "constraint_mixing_spaces": "Number of bit strings satisfying constraints enforced by the three mixers, on a logarithmic scale",
    "note3_transfer_tree": "Single-direction operators: check matching flips before opposite flips",
    "note4_hamiltonian_tree": "Local Hamiltonians: four cases and the four products of directed flips",
    "circuit_chocoq_ansatz": "One objective layer and two ordered local mixers",
    "circuit_decomposition_flow": "Conversion, two conditional phases and inverse conversion",
    "circuit_mcphase_decomp": "Four controls in two groups and one phase ancilla",
    "variable_elimination_demo": "Fixing the second variable of a four-bit problem",
    "basis_reachability": "Two feasible components and a missing move between them",
    "g1_connectivity": "Two components of the G1 feasible graph and an additional move",
}


def responsive_tree(svg):
    """Stack the two panels in a portrait viewport, reusing the original paths."""
    x, y, w, h = map(float, ET.fromstring(svg).get("viewBox").split())
    # The divider in note4_hamiltonian_tree.tex is at 2/3 of the source width.
    # Crop only the narrow blank space containing the dotted divider.
    gap = 0.04 * w
    pw = 0.656 * w
    ph = h * w / pw
    rw = 0.330 * w
    right_width = rw * w / pw
    right_x = x + (w - right_width) / 2
    py = y + gap + ph
    content = f"""
</g></defs>
<style>
@media (min-aspect-ratio: 2/3) and (max-aspect-ratio: 5/7) {{
  #landscape {{ display: none }}
  #portrait {{ display: inline }}
}}
</style>
<use id="landscape" xlink:href="#tree-panels"/>
<g id="portrait" display="none">
<rect x="{x}" y="{y}" width="{w}" height="{2*ph+gap}" fill="white"/>
<svg x="{x}" y="{y}" width="{w}" height="{ph}" viewBox="{x} {y} {pw} {h}" overflow="hidden">
<use xlink:href="#tree-panels"/>
</svg>
<svg x="{right_x}" y="{py}" width="{right_width}" height="{ph}" viewBox="{x+w-rw} {y} {rw} {h}" overflow="hidden">
<use xlink:href="#tree-panels"/>
</svg>
</g>
</svg>"""
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" ', 1)
    svg = svg.replace("</defs>", '<g id="tree-panels">', 1)
    return svg.replace("</svg>", content, 1)


def responsive_triptych(svg, pad):
    """Stack three equal 6 cm panels on phones without duplicating the artwork."""
    x, y, w, h = map(float, ET.fromstring(svg).get("viewBox").split())
    # The white bounding rectangle in the TeX file is 18 cm by 3.62 cm.
    panel = (w - 2 * pad) / 3
    height = h - 2 * pad
    inset = panel / 180  # omit the two dotted separators
    crop = panel - 2 * inset
    scale = w / crop
    step = scale * (height + pad)
    stacked = [f'<rect x="{x}" y="{y}" width="{w}" height="{1.91*w}" fill="white"/>']
    for i in range(3):
        left = x + pad + i * panel + inset
        stacked.append(
            f'<svg x="{x}" y="{y + pad + i * step}" width="{w}" height="{scale * height}" '
            f'viewBox="{left} {y+pad} {crop} {height}" overflow="hidden">'
            '<use xlink:href="#spaces"/></svg>')
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMinYMin meet" ', 1)
    svg = svg.replace("</defs>", '<g id="spaces">', 1)
    return svg.replace("</svg>", """</g></defs>
<style>
@media (min-aspect-ratio: 1/2) and (max-aspect-ratio: 11/20) {
  #wide { display: none }
  #stacked { display: inline }
}
</style>
<use id="wide" xlink:href="#spaces"/>
<g id="stacked" display="none">""" + "".join(stacked) + "</g></svg>", 1)


def compile_svg(name):
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        cmd = ["latex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape",
               f"-output-directory={directory}", f"{name}.tex"]
        convert = ["dvisvgm", "--no-fonts", "--exact-bbox"]
        for lib in [os.getenv("LIBGS"), "/opt/homebrew/lib/libgs.dylib", "/usr/local/lib/libgs.dylib"]:
            if lib and Path(lib).is_file():
                convert.append(f"--libgs={lib}")
                break
        svg = tmp / f"{name}.svg"
        convert.extend(["-o", str(svg), str(svg.with_suffix(".dvi"))])
        for command in (cmd, convert):
            result = run(command, cwd=TEX, stdout=PIPE, stderr=STDOUT, text=True)
            if result.returncode:
                raise RuntimeError(f"{name}\n{result.stdout[-2400:]}")
        # Match the white page in the paper also in MkDocs dark mode.
        data = svg.read_text(encoding="utf-8")
        root = ET.fromstring(data)
        # dvisvgm's exact box can touch line endpoints. Leave a small print
        # margin so frames and control wires survive thumbnail clipping.
        pad = 4.0
        x0, y0, w0, h0 = map(float, root.attrib["viewBox"].split())
        x, y, width, height = [f"{v:.6f}" for v in
                               (x0-pad, y0-pad, w0+2*pad, h0+2*pad)]
        for attr, value in {"width": width+"pt", "height": height+"pt",
                            "viewBox": f"{x} {y} {width} {height}"}.items():
            data = data.replace(root.attrib[attr], value, 1)
        background = (f'<title>{FIGURES[name]}</title>\n'
                      f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="white"/>')
        data = re.sub(r"<defs>", background+"\n<defs>", data, count=1)
        if "<title>" not in data:
            raise ValueError("Missing SVG definitions")
        if name == "note4_hamiltonian_tree":
            data = responsive_tree(data)
        elif name in ("three_cbo_models", "constraint_mixing_spaces"):
            data = responsive_triptych(data, pad)
        output = WORK / svg.name
        output.write_text(data, encoding="utf-8")
        return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, help="Optional report graph_related directory")
    parser.add_argument("--tex-only", action="store_true")
    parser.add_argument("--plots-only", action="store_true")
    parser.add_argument("--study", type=Path, default=ROOT / "results" / "controlled_100_L7.json")
    args = parser.parse_args()
    if args.tex_only and args.plots_only:
        parser.error("Choose at most one subset")
    outputs = [] if args.plots_only else [compile_svg(n) for n in FIGURES]
    if not args.tex_only:
        from plot_hgx_results import plot_study
        # The original F1 layer sweep remains available as supplementary data.
        outputs.extend(p for p in plot_study(args.study, WORK) if p.name != "exp_layer_sweep.svg")
    for path in outputs:
        ET.parse(path)
        if args.dest and args.dest.resolve() != WORK:
            args.dest.mkdir(parents=True, exist_ok=True)
            copy2(path, args.dest / path.name)
        print(path.name)


if __name__ == "__main__":
    main()
