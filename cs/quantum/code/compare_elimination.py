"""Repeat the one-layer Choco-Q study while fixing one variable (Table II, note 1)."""
import argparse
import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from statistics import mean
import time

from run_experiments import elimination, init_worker, instance, save_json, np
from summarize_results import DEFAULT, checked_groups, write_table


def run_frozen(c):
    model, config, seed = instance(c["bench"], c["case_idx"])
    if (json.loads(json.dumps(config)) != c["config"] or seed != c["seed"] or
            model.best_cost != c["reference"]["best_cost"]):
        raise ValueError("Not the same benchmark instance as in the main study")
    counts = np.count_nonzero(model.driver_bitstr, axis=0)
    frozen_idx = int(np.argsort(counts)[-1])
    # Existing sub-study rows have the same seed and the same one-variable protocol.
    row = c["c"][1] if "c" in c else elimination(model, 1, seed)
    if row["k_frozen"] != 1 or not 1 <= len(row["branch_success"]) <= 2:
        raise AssertionError(row)
    return dict(bench=c["bench"], case_idx=c["case_idx"], seed=seed,
                frozen_idx=frozen_idx, occurrences=int(counts[frozen_idx]), **row)


def summarize(study, groups, rows):
    output = []
    for name, group in groups.items():
        subset = [r for r in rows if r["bench"] == name]
        if [r["case_idx"] for r in subset] != [c["case_idx"] for c in group]:
            raise ValueError("Mismatched branches")
        depth = [d for r in subset for d in r["sub_depths"]]
        output.append(dict(bench=name, instances=len(subset),
            sr_no_freeze=mean(c["a"][-1]["success_rate"] for c in group),
            mean_branch_sr=mean(mean(r["branch_success"]) for r in subset),
            max_branch_sr=mean(max(r["branch_success"]) for r in subset),
            zero_hits=sum(max(r["branch_success"]) == 0 for r in subset),
            mean_feasible_branches=mean(r["feasible_branches"] for r in subset),
            mean_quantum_branches=mean(r["quantum_branches"] for r in subset),
            cx_depth_no_freeze=mean(c["a"][-1]["culled_depth"] for c in group),
            cx_depth_per_circuit=mean(depth) if depth else "",
            cx_depth_sum_per_instance=mean(sum(r["sub_depths"]) for r in subset),
            batches_no_freeze=mean(c["a"][-1]["nfev"] + 1 for c in group),
            batches_one_freeze=mean(r["circuit_evaluations"] for r in subset)))
    write_table(study.parent / "one_frozen.csv",output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=DEFAULT)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    study, groups = checked_groups(args.study)
    now = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp.get_context("spawn"),
                             initializer=init_worker) as pool:
        futures = [pool.submit(run_frozen, c) for c in reversed(study["cases"])]
        rows = []
        for future in as_completed(futures):
            rows.append(future.result())
            if len(rows) % 10 == 0:
                print(f"{len(rows)}/{len(futures)}  {time.perf_counter()-now:.1f}s",flush=True)
    rows.sort(key=lambda r: (r["bench"],r["case_idx"]))
    save_json(args.study.parent / "one_frozen.json",
              dict(source=args.study.name, workers=args.workers, cases=rows))
    summarize(args.study, groups, rows)


if __name__ == "__main__":
    main()
