#!/usr/bin/env python3
"""Auto-research case study: inverse thresholds for a PyChrono pendulum.

The experiment asks a small inverse-design question with an analytic baseline:
what initial tangential speed makes a distance-constrained pendulum reach a
specified height or clear the top?  The script runs PyChrono simulations,
searches the minimum speed with bisection, and exports paper-ready artifacts.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

import pychrono.core as chrono


@dataclass(frozen=True)
class PendulumConfig:
    length: float = 1.0
    mass: float = 1.0
    gravity: float = 9.81
    radius: float = 0.045
    duration: float = 8.0
    step: float = 1.0e-3
    top_y_tol: float = 1.0e-3
    clear_angle_margin: float = 0.02
    bisection_tol: float = 2.0e-4
    bisection_iters: int = 28


@dataclass
class SimSummary:
    v0: float
    max_y: float
    max_theta: float
    final_x: float
    final_y: float
    final_speed: float
    max_length_error: float
    energy_drift: float
    crossed_horizontal: bool
    reached_top_neighborhood: bool
    cleared_top_margin: bool


@dataclass
class ThresholdResult:
    target: str
    predicate: str
    pychrono_threshold: float
    analytic_reference: float
    abs_error: float
    rel_error_percent: float
    witness_below: float
    witness_above: float
    max_y_at_threshold: float
    max_theta_at_threshold: float
    max_length_error: float
    energy_drift: float


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(x, y, z)


def build_system(config: PendulumConfig, v0: float):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -config.gravity, 0.0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    bob = chrono.ChBodyEasySphere(config.radius, 1000.0, True, False)
    bob.SetName("inverse-threshold pendulum bob")
    bob.SetMass(config.mass)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(0.0, -config.length, 0.0))
    bob.SetPosDt(vec(v0, 0.0, 0.0))
    bob.GetVisualShape(0).SetColor(chrono.ChColor(0.90, 0.15, 0.10))
    system.AddBody(bob)

    distance = chrono.ChLinkDistance()
    distance.SetName("fixed-length distance constraint")
    distance.Initialize(
        bob,
        ground,
        True,
        vec(0.0, 0.0, 0.0),
        vec(0.0, 0.0, 0.0),
        False,
        config.length,
    )
    system.AddLink(distance)
    return system, bob, distance


def total_energy(config: PendulumConfig, bob) -> float:
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    speed2 = vel.x * vel.x + vel.y * vel.y + vel.z * vel.z
    return 0.5 * config.mass * speed2 + config.mass * config.gravity * pos.y


def raw_angle_from_down(config: PendulumConfig, bob) -> float:
    pos = bob.GetPos()
    return math.atan2(pos.x, -pos.y)


def unwrap_angle(raw: float, prev_raw: float, prev_unwrapped: float) -> float:
    delta = raw - prev_raw
    if delta > math.pi:
        delta -= 2.0 * math.pi
    elif delta < -math.pi:
        delta += 2.0 * math.pi
    return prev_unwrapped + delta


def simulate(config: PendulumConfig, v0: float) -> SimSummary:
    system, bob, distance = build_system(config, v0)
    initial_energy = total_energy(config, bob)

    raw = raw_angle_from_down(config, bob)
    unwrapped = raw
    max_theta = unwrapped
    max_y = bob.GetPos().y
    max_length_error = abs(distance.GetCurrentDistance() - config.length)

    n_steps = int(math.ceil(config.duration / config.step))
    for _ in range(n_steps):
        prev_raw = raw
        prev_unwrapped = unwrapped
        system.DoStepDynamics(config.step)
        raw = raw_angle_from_down(config, bob)
        unwrapped = unwrap_angle(raw, prev_raw, prev_unwrapped)

        pos = bob.GetPos()
        max_y = max(max_y, pos.y)
        max_theta = max(max_theta, unwrapped)
        max_length_error = max(
            max_length_error, abs(distance.GetCurrentDistance() - config.length)
        )

    final_energy = total_energy(config, bob)
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    final_speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)

    return SimSummary(
        v0=v0,
        max_y=max_y,
        max_theta=max_theta,
        final_x=pos.x,
        final_y=pos.y,
        final_speed=final_speed,
        max_length_error=max_length_error,
        energy_drift=final_energy - initial_energy,
        crossed_horizontal=max_y >= 0.0,
        reached_top_neighborhood=max_y >= config.length - config.top_y_tol,
        cleared_top_margin=max_theta >= math.pi + config.clear_angle_margin,
    )


def find_threshold(
    config: PendulumConfig,
    predicate: Callable[[SimSummary], bool],
    high_hint: float,
) -> tuple[float, SimSummary, SimSummary]:
    lo = 0.0
    hi = high_hint
    below = simulate(config, lo)
    above = simulate(config, hi)

    while not predicate(above):
        hi *= 1.4
        above = simulate(config, hi)
        if hi > 100.0:
            raise RuntimeError("Could not bracket threshold below 100 m/s")

    for _ in range(config.bisection_iters):
        mid = 0.5 * (lo + hi)
        summary = simulate(config, mid)
        if predicate(summary):
            hi = mid
            above = summary
        else:
            lo = mid
            below = summary
        if hi - lo <= config.bisection_tol:
            break

    return hi, below, above


def analytic_for_height(config: PendulumConfig, target_y: float) -> float:
    height_gain = target_y + config.length
    return math.sqrt(max(0.0, 2.0 * config.gravity * height_gain))


def run_experiment(config: PendulumConfig) -> list[ThresholdResult]:
    horizontal_ref = math.sqrt(2.0 * config.gravity * config.length)
    top_ref = 2.0 * math.sqrt(config.gravity * config.length)
    top_neighborhood_y = config.length - config.top_y_tol
    top_neighborhood_ref = analytic_for_height(config, top_neighborhood_y)

    specs = [
        (
            "Reach horizontal",
            "max_y >= 0",
            lambda s: s.crossed_horizontal,
            horizontal_ref,
            horizontal_ref * 1.15,
        ),
        (
            "Reach top neighborhood",
            f"max_y >= L - {config.top_y_tol:g}",
            lambda s: s.reached_top_neighborhood,
            top_neighborhood_ref,
            top_ref * 1.05,
        ),
        (
            "Clear top in finite time",
            f"max_theta >= pi + {config.clear_angle_margin:g}",
            lambda s: s.cleared_top_margin,
            top_ref,
            top_ref * 1.08,
        ),
    ]

    results: list[ThresholdResult] = []
    for target, predicate_text, predicate, analytic_ref, high_hint in specs:
        threshold, below, above = find_threshold(config, predicate, high_hint)
        results.append(
            ThresholdResult(
                target=target,
                predicate=predicate_text,
                pychrono_threshold=threshold,
                analytic_reference=analytic_ref,
                abs_error=threshold - analytic_ref,
                rel_error_percent=100.0 * (threshold - analytic_ref) / analytic_ref,
                witness_below=below.v0,
                witness_above=above.v0,
                max_y_at_threshold=above.max_y,
                max_theta_at_threshold=above.max_theta,
                max_length_error=above.max_length_error,
                energy_drift=above.energy_drift,
            )
        )
    return results


def write_json(path: Path, config: PendulumConfig, results: list[ThresholdResult]) -> None:
    payload = {
        "config": asdict(config),
        "results": [asdict(r) for r in results],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_csv(path: Path, results: list[ThresholdResult]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(results[0]).keys()))
        writer.writeheader()
        for row in results:
            writer.writerow(asdict(row))


def write_latex_table(path: Path, results: list[ThresholdResult]) -> None:
    def latex_predicate(predicate: str) -> str:
        if predicate == "max_y >= 0":
            return "\\texttt{max\\_y} $\\ge 0$"
        if predicate.startswith("max_y >= L -"):
            return "\\texttt{max\\_y} $\\ge L - 10^{-3}$"
        if predicate.startswith("max_theta >= pi +"):
            return "\\texttt{max\\_theta} $\\ge \\pi + 0.02$"
        return predicate.replace("_", "\\_")

    lines = [
        "\\begin{tabularx}{\\linewidth}{@{}L{0.20\\linewidth}L{0.25\\linewidth}rrrr@{}}",
        "\\toprule",
        "Auto-research target & Operational predicate & PyChrono $v_0$ & Analytic $v_0$ & Error & Length err. \\\\",
        "\\midrule",
    ]
    for r in results:
        lines.append(
            f"{r.target} & {latex_predicate(r.predicate)} & "
            f"{r.pychrono_threshold:.4f} & {r.analytic_reference:.4f} & "
            f"{r.abs_error:+.4f} & {r.max_length_error:.1e} \\\\"
        )
    lines.extend(["\\bottomrule", "\\end{tabularx}", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def write_markdown_record(
    path: Path, config: PendulumConfig, results: list[ThresholdResult]
) -> None:
    lines = [
        "# Pendulum Inverse Auto-Research Record",
        "",
        "## Research Question",
        "",
        "For a one-meter distance-constrained PyChrono pendulum released from the bottom, "
        "what is the minimum initial tangential speed required to reach horizontal, "
        "approach the top, or clear the top within a finite simulation window?",
        "",
        "## Analytic Baseline",
        "",
        "- Horizontal: `sqrt(2 g L)`.",
        "- Top separatrix for a rigid/distance pendulum: `2 sqrt(g L)`.",
        "- The finite-time clear-top predicate uses a small angle margin, so its searched "
        "threshold is expected to be slightly above the separatrix.",
        "",
        "## Protocol",
        "",
        f"- L={config.length}, m={config.mass}, g={config.gravity}.",
        f"- PyChrono step={config.step}, duration={config.duration}.",
        f"- Top neighborhood tolerance={config.top_y_tol}.",
        f"- Clear-top angle margin={config.clear_angle_margin} rad.",
        f"- Bisection tolerance={config.bisection_tol}.",
        "",
        "## Results",
        "",
        "| target | predicate | PyChrono v0 | analytic v0 | error | max length error |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r.target} | `{r.predicate}` | {r.pychrono_threshold:.6f} | "
            f"{r.analytic_reference:.6f} | {r.abs_error:+.6f} | "
            f"{r.max_length_error:.3e} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The horizontal and top-neighborhood thresholds recover the energy baseline "
            "closely.  The finite-time clear-top threshold is intentionally higher than "
            "the separatrix because the predicate requires crossing past the unstable top "
            "by a nonzero angle within the fixed simulation duration.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def write_plot(path_pdf: Path, path_svg: Path, results: list[ThresholdResult]) -> None:
    """Write a dependency-free vector chart as PDF and SVG.

    The chrono conda environment used for PyChrono validation does not include
    matplotlib.  This small writer keeps the experiment self-contained while
    still producing a publication-ready vector artifact.
    """

    analytic = [r.analytic_reference for r in results]
    pychrono = [r.pychrono_threshold for r in results]
    errors = [r.abs_error for r in results]
    short_labels = ["H", "Top", "Clear"]
    max_v = max(max(analytic), max(pychrono)) * 1.12
    max_err = max(abs(e) for e in errors) * 1.55

    width = 612.0
    height = 250.0
    left = {"x": 50.0, "y": 58.0, "w": 315.0, "h": 150.0}
    right = {"x": 420.0, "y": 58.0, "w": 140.0, "h": 150.0}

    blue = (0.298, 0.471, 0.659)
    orange = (0.961, 0.522, 0.098)
    green = (0.329, 0.643, 0.294)
    dark = (0.12, 0.15, 0.18)
    grid = (0.82, 0.86, 0.88)

    def esc(text: str) -> str:
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def rgb(color: tuple[float, float, float]) -> str:
        return f"{color[0]:.3f} {color[1]:.3f} {color[2]:.3f}"

    cmds: list[str] = []

    def line(x1: float, y1: float, x2: float, y2: float, color=dark, w=0.8) -> None:
        cmds.append(f"{rgb(color)} RG {w:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def rect(x: float, y: float, w: float, h: float, color) -> None:
        cmds.append(f"{rgb(color)} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")

    def text(x: float, y: float, value: str, size=8, color=dark) -> None:
        cmds.append(f"{rgb(color)} rg BT /F1 {size:.1f} Tf {x:.2f} {y:.2f} Td ({esc(value)}) Tj ET")

    text(50, 226, "Auto-research inverse pendulum thresholds", 12)
    text(50, 214, "Analytic energy baselines compared with PyChrono bisection search", 8)

    # Left panel: analytic versus PyChrono thresholds.
    text(left["x"], 204, "Minimum initial speed", 9)
    for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
        y = left["y"] + frac * left["h"]
        value = frac * max_v
        line(left["x"], y, left["x"] + left["w"], y, grid, 0.4)
        text(left["x"] - 34, y - 3, f"{value:.1f}", 7)
    line(left["x"], left["y"], left["x"], left["y"] + left["h"], dark, 0.8)
    line(left["x"], left["y"], left["x"] + left["w"], left["y"], dark, 0.8)

    group = left["w"] / 3.0
    bar_w = 18.0
    for i, r in enumerate(results):
        cx = left["x"] + group * i + group * 0.52
        ha = analytic[i] / max_v * left["h"]
        hp = pychrono[i] / max_v * left["h"]
        rect(cx - bar_w - 3, left["y"], bar_w, ha, blue)
        rect(cx + 3, left["y"], bar_w, hp, orange)
        text(cx - 17, left["y"] - 14, short_labels[i], 8)
        text(cx - 28, left["y"] + max(ha, hp) + 5, f"{r.pychrono_threshold:.3f}", 7)

    rect(left["x"] + 184, 202, 7, 7, blue)
    text(left["x"] + 195, 201, "analytic", 7)
    rect(left["x"] + 240, 202, 7, 7, orange)
    text(left["x"] + 251, 201, "PyChrono", 7)
    text(left["x"] - 38, left["y"] + 76, "m/s", 7)

    # Right panel: search bias.
    text(right["x"], 204, "Search bias", 9)
    zero_y = right["y"] + right["h"] / 2.0
    for frac in [-1.0, -0.5, 0.0, 0.5, 1.0]:
        y = zero_y + frac * right["h"] / 2.0
        line(right["x"], y, right["x"] + right["w"], y, grid, 0.4)
    line(right["x"], zero_y, right["x"] + right["w"], zero_y, dark, 0.8)
    line(right["x"], right["y"], right["x"], right["y"] + right["h"], dark, 0.8)
    for i, err in enumerate(errors):
        cx = right["x"] + 28 + i * 42
        h = err / max_err * right["h"] / 2.0
        y = zero_y if h >= 0 else zero_y + h
        rect(cx - 8, y, 16, abs(h), green)
        text(cx - 13, right["y"] - 14, short_labels[i], 8)
        text(cx - 19, y + abs(h) + 5, f"{err:+.1e}", 7)
    text(right["x"], 35, "PyChrono - analytic (m/s)", 7)
    text(right["x"] + 12, 182, "clear uses finite-time margin", 7)

    _write_simple_pdf(path_pdf, width, height, "\n".join(cmds))
    _write_svg(path_svg, width, height, results, max_v, max_err)


def _write_simple_pdf(path: Path, width: float, height: float, content: str) -> None:
    content_bytes = content.encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width:.0f} {height:.0f}] "
            f"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ).encode("latin-1"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content_bytes)).encode("latin-1") + b" >>\nstream\n"
        + content_bytes
        + b"\nendstream",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{i} 0 obj\n".encode("latin-1"))
        out.extend(obj)
        out.extend(b"\nendobj\n")
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    out.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
    )
    path.write_bytes(bytes(out))


def _write_svg(
    path: Path,
    width: float,
    height: float,
    results: list[ThresholdResult],
    max_v: float,
    max_err: float,
) -> None:
    def y_pdf_to_svg(y: float) -> float:
        return height - y

    left = {"x": 50.0, "y": 58.0, "w": 315.0, "h": 150.0}
    right = {"x": 420.0, "y": 58.0, "w": 140.0, "h": 150.0}
    short_labels = ["H", "Top", "Clear"]
    blue = "#4C78A8"
    orange = "#F58518"
    green = "#54A24B"
    dark = "#1F2933"
    grid = "#D1D9DE"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="50" y="{y_pdf_to_svg(226):.1f}" font-family="Helvetica" font-size="12" fill="{dark}">Auto-research inverse pendulum thresholds</text>',
        f'<text x="50" y="{y_pdf_to_svg(214):.1f}" font-family="Helvetica" font-size="8" fill="{dark}">Analytic energy baselines compared with PyChrono bisection search</text>',
    ]
    # Use the PDF coordinates as the source of truth and flip y for SVG.
    for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
        y = left["y"] + frac * left["h"]
        parts.append(f'<line x1="{left["x"]}" y1="{y_pdf_to_svg(y)}" x2="{left["x"] + left["w"]}" y2="{y_pdf_to_svg(y)}" stroke="{grid}" stroke-width="0.4"/>')
    parts.append(f'<line x1="{left["x"]}" y1="{y_pdf_to_svg(left["y"])}" x2="{left["x"]}" y2="{y_pdf_to_svg(left["y"] + left["h"])}" stroke="{dark}" stroke-width="0.8"/>')
    parts.append(f'<line x1="{left["x"]}" y1="{y_pdf_to_svg(left["y"])}" x2="{left["x"] + left["w"]}" y2="{y_pdf_to_svg(left["y"])}" stroke="{dark}" stroke-width="0.8"/>')

    group = left["w"] / 3.0
    bar_w = 18.0
    for i, r in enumerate(results):
        cx = left["x"] + group * i + group * 0.52
        ha = r.analytic_reference / max_v * left["h"]
        hp = r.pychrono_threshold / max_v * left["h"]
        parts.append(f'<rect x="{cx - bar_w - 3:.1f}" y="{y_pdf_to_svg(left["y"] + ha):.1f}" width="{bar_w}" height="{ha:.1f}" fill="{blue}"/>')
        parts.append(f'<rect x="{cx + 3:.1f}" y="{y_pdf_to_svg(left["y"] + hp):.1f}" width="{bar_w}" height="{hp:.1f}" fill="{orange}"/>')
        parts.append(f'<text x="{cx - 17:.1f}" y="{y_pdf_to_svg(left["y"] - 14):.1f}" font-family="Helvetica" font-size="8" fill="{dark}">{short_labels[i]}</text>')

    zero_y = right["y"] + right["h"] / 2.0
    for frac in [-1.0, -0.5, 0.0, 0.5, 1.0]:
        y = zero_y + frac * right["h"] / 2.0
        parts.append(f'<line x1="{right["x"]}" y1="{y_pdf_to_svg(y)}" x2="{right["x"] + right["w"]}" y2="{y_pdf_to_svg(y)}" stroke="{grid}" stroke-width="0.4"/>')
    parts.append(f'<line x1="{right["x"]}" y1="{y_pdf_to_svg(zero_y)}" x2="{right["x"] + right["w"]}" y2="{y_pdf_to_svg(zero_y)}" stroke="{dark}" stroke-width="0.8"/>')
    for i, r in enumerate(results):
        err = r.abs_error
        cx = right["x"] + 28 + i * 42
        h = err / max_err * right["h"] / 2.0
        y = zero_y if h >= 0 else zero_y + h
        parts.append(f'<rect x="{cx - 8:.1f}" y="{y_pdf_to_svg(y + abs(h)):.1f}" width="16" height="{abs(h):.1f}" fill="{green}"/>')
        parts.append(f'<text x="{cx - 13:.1f}" y="{y_pdf_to_svg(right["y"] - 14):.1f}" font-family="Helvetica" font-size="8" fill="{dark}">{short_labels[i]}</text>')
    parts.append("</svg>\n")
    path.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="auto_research/pendulum_inverse/results")
    parser.add_argument("--paper-dir", default="paper/chrono-agentic-simbench-latex")
    parser.add_argument("--duration", type=float, default=8.0)
    parser.add_argument("--step", type=float, default=1.0e-3)
    parser.add_argument("--top-y-tol", type=float, default=1.0e-3)
    parser.add_argument("--clear-angle-margin", type=float, default=0.02)
    parser.add_argument("--no-vis", action="store_true", help="Accepted for verifier compatibility; this experiment is headless.")
    args = parser.parse_args()

    config = PendulumConfig(
        duration=args.duration,
        step=args.step,
        top_y_tol=args.top_y_tol,
        clear_angle_margin=args.clear_angle_margin,
    )
    results = run_experiment(config)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_json(out_dir / "pendulum_inverse_results.json", config, results)
    write_csv(out_dir / "pendulum_inverse_results.csv", results)
    write_markdown_record(out_dir / "experiment_record.md", config, results)

    paper_dir = Path(args.paper_dir)
    write_latex_table(paper_dir / "tables" / "auto_research_pendulum.tex", results)
    write_plot(
        paper_dir / "figures" / "auto_research_pendulum_thresholds.pdf",
        paper_dir / "figures" / "auto_research_pendulum_thresholds.svg",
        results,
    )

    print("Pendulum inverse auto-research completed")
    for r in results:
        print(
            f"{r.target}: pychrono={r.pychrono_threshold:.6f} "
            f"analytic={r.analytic_reference:.6f} error={r.abs_error:+.6f} "
            f"length_err={r.max_length_error:.3e}"
        )


if __name__ == "__main__":
    main()
