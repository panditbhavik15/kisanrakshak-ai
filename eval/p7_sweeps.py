"""Phase 7 sweeps."""

from __future__ import annotations
import os, json, csv, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PY = sys.executable

def run_one(scenario, out, extra=None):
    extra = extra or []
    subprocess.run([PY, "-m", "sim.p7_runner", "--scenario", scenario, "--out", out] + extra, check=True)

def main():
    base = "eval/outputs/phase7"
    os.makedirs(base, exist_ok=True)
    rows = []

    # epsilon sweep
    epsilons = [0.1, 1.0, 10.0]
    eps_outs = []
    for eps in epsilons:
        out = os.path.join(base, "sweeps", "eps_{}".format(eps))
        os.makedirs(out, exist_ok=True)
        run_one("p7_typical", out, ["--dp-epsilon", str(eps)])
        # read last round total
        import csv as _csv
        rr = list(_csv.DictReader(open(os.path.join(out, "rounds.csv"))))
        last = rr[-1]
        rows.append({"sweep": "epsilon", "value": eps, "clients_participated": last["clients_participated"], "clients_skipped": last["clients_skipped"], "aggregated_total_decisions": last["aggregated_total_decisions"]})
        eps_outs.append((eps, out))

    # n_clients sweep
    for nc in [2, 4, 8]:
        out = os.path.join(base, "sweeps", "nclients_{}".format(nc))
        os.makedirs(out, exist_ok=True)
        run_one("p7_typical", out, ["--n-clients", str(nc)])
        rr = list(_csv.DictReader(open(os.path.join(out, "rounds.csv"))))
        last = rr[-1]
        rows.append({"sweep": "n_clients", "value": nc, "clients_participated": last["clients_participated"], "clients_skipped": last["clients_skipped"], "aggregated_total_decisions": last["aggregated_total_decisions"]})

    # failure rate sweep
    for fr in [0.0, 0.1, 0.3]:
        out = os.path.join(base, "sweeps", "fail_{}".format(fr))
        os.makedirs(out, exist_ok=True)
        run_one("p7_failure_heavy", out, ["--failure-drop", str(fr)])
        rr = list(_csv.DictReader(open(os.path.join(out, "rounds.csv"))))
        last = rr[-1]
        rows.append({"sweep": "failure_rate", "value": fr, "clients_participated": last["clients_participated"], "clients_skipped": last["clients_skipped"], "aggregated_total_decisions": last["aggregated_total_decisions"]})

    sweep_dir = os.path.join(base, "sweeps")
    os.makedirs(sweep_dir, exist_ok=True)
    with open(os.path.join(sweep_dir, "sweeps.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(sweep_dir, "sweeps.json"), "w", encoding="utf-8") as f:
        json.dump({"NOTE": "illustrative, synthetic", "rows": rows}, f, indent=2)

    # figures
    fig_dir = os.path.join(base, "figures")
    os.makedirs(fig_dir, exist_ok=True)
    # epsilon figure
    xs = [r["value"] for r in rows if r["sweep"] == "epsilon"]
    ys = [float(r["aggregated_total_decisions"]) for r in rows if r["sweep"] == "epsilon"]
    plt.figure()
    plt.plot(xs, ys, marker="o")
    plt.xlabel("epsilon (illustrative)")
    plt.ylabel("aggregated_total_decisions")
    plt.title("Epsilon sweep (illustrative, synthetic)")
    plt.savefig(os.path.join(fig_dir, "epsilon_sweep.png"))
    plt.close()

    # n_clients figure
    xs = [r["value"] for r in rows if r["sweep"] == "n_clients"]
    ys = [float(r["aggregated_total_decisions"]) for r in rows if r["sweep"] == "n_clients"]
    plt.figure()
    plt.plot(xs, ys, marker="o")
    plt.xlabel("n_clients")
    plt.ylabel("aggregated_total_decisions")
    plt.title("n_clients sweep (illustrative, synthetic)")
    plt.savefig(os.path.join(fig_dir, "nclients_sweep.png"))
    plt.close()

    # failure rate figure
    xs = [r["value"] for r in rows if r["sweep"] == "failure_rate"]
    ys = [float(r["clients_skipped"]) for r in rows if r["sweep"] == "failure_rate"]
    plt.figure()
    plt.plot(xs, ys, marker="o")
    plt.xlabel("failure_rate")
    plt.ylabel("clients_skipped")
    plt.title("failure_rate sweep (illustrative, synthetic)")
    plt.savefig(os.path.join(fig_dir, "failure_rate_sweep.png"))
    plt.close()

    # README
    with open(os.path.join(sweep_dir, "README.txt"), "w", encoding="utf-8") as f:
        f.write("Reproduction: python -m eval.p7_sweeps\n")
    print("done")


if __name__ == "__main__":
    main()
PY