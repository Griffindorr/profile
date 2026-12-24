"""Check study invariants and export means over instances without rerunning QAOA."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DEFAULT = ROOT / "results" / "controlled_100_L7.json"
NAMES = ("F1", "G1", "K1", "F2", "G2", "K2")
SOLVERS = ("PenaltySolver", "CyclicSolver", "HeaSolver", "ChocoSolver")
METRICS = ("success_rate", "in_constraints_rate", "culled_depth", "cx_count",
           "qubits", "nfev", "runtime_s")


def check_measurement(result, seed, shots):
    sr, icr = result["success_rate"], result["in_constraints_rate"]
    if not (0 <= sr <= icr <= 100 and result["seed"] == seed):
        raise ValueError("Invalid measurement or seed")
    for rate in (sr, icr):
        hits = rate * shots / 100
        if not math.isclose(hits, round(hits), abs_tol=1e-8):
            raise ValueError("Rate incompatible with number of shots")
    if result["solver"] == "ChocoSolver" and icr != 100:
        raise ValueError("Feasibility lost")


def attach_choco_results(filepath, study, groups):
    path = Path(filepath)
    if not path.name.startswith("controlled_"):
        return
    supplement = path.with_name(path.name.replace("controlled_", "choco_", 1))
    if not supplement.is_file():
        return

    choco = json.loads(supplement.read_text(encoding="utf-8"))
    settings = ("backend", "versions", "shots", "max_eval", "penalty", "baseline_layers")
    if any(choco[key] != study[key] for key in settings):
        raise ValueError("Supplementary Choco-Q settings do not match the main study")
    cases = {(case["bench"], case["case_idx"]): case for case in choco["cases"]}
    if len(cases) != len(choco["cases"]) or set(cases) != {
        (name, case["case_idx"]) for name, group in groups.items() for case in group
    }:
        raise ValueError("The Choco-Q supplement must contain each benchmark instance once")

    for key, group in groups.items():
        for case in group:
            added = cases[key, case["case_idx"]]
            result = added["result"]
            if any(added[field] != case[field] for field in ("config", "seed")):
                raise ValueError("Supplementary Choco-Q input does not match the main study")
            if (result["solver"], result["layers"]) != ("ChocoSolver", study["baseline_layers"]):
                raise ValueError("Invalid solver or layer count in Choco-Q supplement")
            check_measurement(result, case["seed"], study["shots"])
            if result["success_rate"] and not case["reference"]["optimal_reachable"]:
                raise ValueError("Success outside the feasible component")
            case["choco"] = [result]


def checked_groups(filepath):
    study = json.loads(Path(filepath).read_text(encoding="utf-8"))
    observed = {case["bench"] for case in study["cases"]}
    names = tuple(study.get("benchmarks", (name for name in NAMES if name in observed)))
    if not names or len(names) != len(set(names)) or set(names) != observed or not observed <= set(NAMES):
        raise ValueError("Missing or unknown benchmark groups")
    groups = {k: [] for k in names}
    for c in study["cases"]:
        groups[c["bench"]].append(c)
    count = len(next(iter(groups.values())))
    for name, group in groups.items():
        group.sort(key=lambda c: c["case_idx"])
        if [c["case_idx"] for c in group] != list(range(count)):
            raise ValueError(f"{name}: missing, duplicated or unmatched instances")
        for c in group:
            ref = c["reference"]
            if not 0 < ref["one_layer"] <= ref["connected_from_start"] <= ref["feasible"]:
                raise ValueError("Inconsistent reachable set")
            if ref["optimal_in_one_layer"] and not ref["optimal_reachable"]:
                raise ValueError("Inconsistent optimum reachability")
            match = [(k, 1) for k in SOLVERS]
            base_l = study["baseline_layers"]
            if base_l > 1:
                match.extend((k, base_l) for k in SOLVERS[:-1])
            rows = c["a"] + c["baselines"]
            if [(r["solver"], r["layers"]) for r in rows] != match:
                raise ValueError("Missing or incorrectly ordered solver rows")
            if name == "F1" and c["case_idx"] < 20:
                if [(r["solver"], r["layers"]) for r in c["b"]] != [
                        (s, l) for s in SOLVERS for l in range(1, 8)]:
                    raise ValueError("Incomplete layer sweep")
                rows.extend(c["b"])
            if name == "G1":
                extra = c["extra"]
                if extra["reference"]["connected_from_start"] != ref["feasible"]:
                    raise ValueError("Disconnected modified G1 graph")
                rows.append(extra["result"])
            for r in rows:
                check_measurement(r, c["seed"], study["shots"])
            if c["a"][-1]["success_rate"] and not ref["optimal_in_one_layer"]:
                raise ValueError("Success outside the first layer")
    attach_choco_results(filepath, study, groups)
    return study, groups


def average(rows, key):
    return mean(row[key] for row in rows)


def aggregate(groups):
    def record(name, section, rows):
        return dict(bench=name, experiment=section, solver=rows[0]["solver"],
                    layers=rows[0]["layers"], instances=len(rows),
                    zero_hits=sum(r["success_rate"] == 0 for r in rows),
                    **{key: round(average(rows, key), 8) for key in METRICS})
    for name, group in groups.items():
        for section in ("a", "baselines", "b", "choco"):
            for rows in zip(*(c[section] for c in group if section in c)):
                yield record(name, section, rows)
        if name == "G1":
            yield record(name, "extra", [c["extra"]["result"] for c in group])


def reachability(groups):
    """Count nested sets of instances for the original single-layer Choco-Q."""
    for name in groups:
        group = groups[name]
        connected = sum(c["reference"]["optimal_reachable"] for c in group)
        in_layer = sum(c["reference"]["optimal_in_one_layer"] for c in group)
        hits = sum(c["a"][-1]["success_rate"] > 0 for c in group)
        yield dict(bench=name, instances=len(group), optimum_in_component=connected,
                   optimum_on_one_layer_path=in_layer, instances_with_hit=hits,
                   disconnected=len(group)-connected, need_more_layers=connected-in_layer,
                   path_but_not_sampled=in_layer-hits)


def elimination_summary(groups):
    for name, group in groups.items():
        for items in zip(*(c["c"] for c in group if "c" in c)):
            depths = [d for row in items for d in row["sub_depths"]]
            yield dict(bench=name, frozen=items[0]["k_frozen"], instances=len(items),
                       feasible_branches=average(items, "feasible_branches"),
                       quantum_branches=average(items, "quantum_branches"),
                       mean_cx_depth_per_circuit=mean(depths) if depths else "",
                       total_cx_depth_per_instance=mean(sum(r["sub_depths"]) for r in items),
                       circuit_evaluations=average(items, "circuit_evaluations"),
                       max_qubits=max(r["max_qubits"] for r in items))


def write_table(path, entries):
    with path.open("w", newline="", encoding="utf-8") as dest:
        out = csv.DictWriter(dest, fieldnames=list(entries[0]))
        out.writeheader()
        out.writerows(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path, nargs="?", default=DEFAULT)
    args = parser.parse_args()
    study, groups = checked_groups(args.study)
    result = args.study.parent
    tables = list(aggregate(groups))
    write_table(result / "summary.csv", tables)
    write_table(result / "reachability.csv", list(reachability(groups)))
    for name, group in groups.items():
        refs = [c["reference"] for c in group]
        print(name, "instances", len(group), "reachability profile")
        print("feasible/one/connected/n_optima", *(sorted({r[k] for r in refs})
              for k in ("feasible", "one_layer", "connected_from_start", "n_optima")))
        print("optimum in one layer / ever", *(sum(r[k] for r in refs)
              for k in ("optimal_in_one_layer", "optimal_reachable")))
        if "d" in group[0]:
            print("ancilla",[(r["mcx_mode"],r["qubits"],r["culled_depth"],r["cx_count"])
                  for r in group[0]["d"]])
    write_table(result / "elimination.csv", list(elimination_summary(groups)))
    def warehouse(c):
        [[p,q]], [x,y] = c["config"][-2:]
        return "A" if p+x < q+y else "B" if p+x > q+y else "tie"
    for label in ("A","B","tie"):
        subset = [c["a"][-1] for c in groups.get("F1", ()) if warehouse(c) == label]
        if subset:
            print("F1 optimum", label, len(subset), "mean SR", average(subset, "success_rate"))
    if "G1" in groups:
        g = groups["G1"]
        delta = [c["extra"]["result"]["success_rate"]-c["a"][-1]["success_rate"] for c in g]
        print("G1 extra: improved/tied/worse", sum(x > 0 for x in delta), delta.count(0),sum(x < 0 for x in delta))
        blocked = [c for c in g if not c["reference"]["optimal_reachable"]]
        print("G1 unreachable at first / now positive", len(blocked),
              sum(c["extra"]["result"]["success_rate"] > 0 for c in blocked))
        print("G1 optimum in new first layer",sum(c["extra"]["reference"]["optimal_in_one_layer"] for c in g))
    print(f"Verified {len(study['cases'])} instances. Wrote summary.csv, reachability.csv and elimination.csv")


if __name__ == "__main__":
    main()
