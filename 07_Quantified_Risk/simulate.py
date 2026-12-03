"""FAIR-style Monte Carlo over assumed inputs. A model, not a measurement.

Per simulated year and per risk:
  loss event frequency = threat event frequency x vulnerability (both PERT draws)
  number of events     = Poisson(loss event frequency)
  loss per event       = sum of primary PERT draws
                         + (with probability p) sum of secondary PERT draws
  annual loss          = sum of the event losses
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent


def load_assumptions(path=HERE / "assumptions.yaml"):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def pert(rng, bounds, size):
    low, mode, high = bounds
    if not 0 <= low <= mode <= high or low == high:
        raise ValueError(f"Invalid PERT range: {bounds}")
    alpha = 1 + 4 * (mode - low) / (high - low)
    beta = 1 + 4 * (high - mode) / (high - low)
    return low + (high - low) * rng.beta(alpha, beta, size)


def simulate_risk(rng, risk, iterations):
    probability = risk["secondary"]["probability"]
    if not 0 <= probability <= 1 or risk["vulnerability"]["range"][2] > 1:
        raise ValueError(f"{risk['id']}: probabilities must be between 0 and 1")
    frequency = (pert(rng, risk["tef"]["range"], iterations)
                 * pert(rng, risk["vulnerability"]["range"], iterations))
    counts = rng.poisson(frequency)
    events = int(counts.sum())
    losses = sum(pert(rng, c["range"], events) for c in risk["primary"])
    secondary = sum(pert(rng, c["range"], events) for c in risk["secondary"]["components"])
    losses = losses + secondary * (rng.random(events) < probability)
    years = np.repeat(np.arange(iterations), counts)
    return np.bincount(years, weights=losses, minlength=iterations), counts


def run(assumptions, seed=None, iterations=None):
    seed = assumptions["meta"]["seed"] if seed is None else seed
    iterations = iterations or assumptions["meta"]["iterations"]
    streams = np.random.SeedSequence(seed).spawn(len(assumptions["risks"]))
    annual, counts = {}, {}
    for risk, stream in zip(assumptions["risks"], streams):
        rng = np.random.default_rng(stream)
        annual[risk["id"]], counts[risk["id"]] = simulate_risk(rng, risk, iterations)
    return annual, counts


def summarise(assumptions, annual):
    names = {r["id"]: r["name"] for r in assumptions["risks"]}
    # Portfolio assumes the five risks are independent.
    series = dict(annual, PORTFOLIO=sum(annual.values()))
    rows = []
    for risk_id, losses in series.items():
        hit = losses[losses > 0]
        rows.append({
            "risk_id": risk_id,
            "name": names.get(risk_id, "All five (assumed independent)"),
            "prob_any_loss": f"{(losses > 0).mean():.4f}",
            "mean_annual_loss_ngn_m": f"{losses.mean():.2f}",
            "p95_annual_loss_ngn_m": f"{np.percentile(losses, 95):.2f}",
            "p99_annual_loss_ngn_m": f"{np.percentile(losses, 99):.2f}",
            "median_loss_if_any_ngn_m": f"{np.median(hit) if hit.size else 0:.2f}",
        })
    return rows


def exceedance(annual, points=80):
    series = dict(annual, PORTFOLIO=sum(annual.values()))
    top = max(s.max() for s in series.values())
    thresholds = np.geomspace(0.5, top, points)
    rows = []
    for threshold in thresholds:
        row = {"loss_ngn_m": f"{threshold:.3f}"}
        for risk_id, losses in series.items():
            row[risk_id] = f"{(losses >= threshold).mean():.5f}"
        rows.append(row)
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def plot(path, assumptions, curve):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = [float(r["loss_ngn_m"]) for r in curve]
    labels = {r["id"]: f"{r['id']}  {r['name']}" for r in assumptions["risks"]}
    labels["PORTFOLIO"] = "All five combined"
    styles = {"R1": ("#257de0", "-"), "R2": ("#f47230", "--"), "R3": ("#00b894", "-."),
              "R4": ("#f2a600", "-"), "R5": ("#ee7fac", "--"), "PORTFOLIO": ("#191919", ":")}
    figure, axis = plt.subplots(figsize=(10, 6), dpi=160)
    for key, (colour, line) in styles.items():
        y = [float(r[key]) * 100 for r in curve]
        axis.plot(x, y, color=colour, linestyle=line, linewidth=2, label=labels[key])
    axis.axhline(5, color="#999999", linewidth=0.8)
    axis.text(0.55, 5.8, "5% line: loss at this height is the 95th percentile",
              color="#666666", fontsize=8)
    axis.set_xscale("log")
    axis.set_xlim(0.5, 1000)
    axis.set_ylim(bottom=0)
    axis.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_xlabel("Annual loss, NGN millions (log scale)")
    axis.set_ylabel("Chance of losing at least this much in a year (%)")
    axis.set_title("Loss exceedance curves: MODEL WITH ASSUMED INPUTS, not measured data",
                   fontsize=11)
    axis.grid(True, color="#eeeeee")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(frameon=False, fontsize=8)
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(HERE / "results"))
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args(argv)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    assumptions = load_assumptions()
    annual, _ = run(assumptions)
    summary, curve = summarise(assumptions, annual), exceedance(annual)
    write_csv(output / "risk_summary.csv", summary)
    write_csv(output / "loss_exceedance_curve.csv", curve)
    if not args.no_plot:
        plot(output / "loss_exceedance_curve.png", assumptions, curve)
    meta = assumptions["meta"]
    print(f"ASSUMED-INPUT MODEL | seed={meta['seed']} iterations={meta['iterations']} | NGN millions")
    print(f"{'Risk':<10}{'P(loss)':>9}{'Mean':>9}{'P95':>9}{'P99':>9}")
    for r in summary:
        print(f"{r['risk_id']:<10}{float(r['prob_any_loss']):>9.1%}{r['mean_annual_loss_ngn_m']:>9}"
              f"{r['p95_annual_loss_ngn_m']:>9}{r['p99_annual_loss_ngn_m']:>9}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
