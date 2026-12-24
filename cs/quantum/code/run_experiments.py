"""Run the four controlled CPU studies. Preserve hgx_results.json as historical data."""
import argparse
import multiprocessing as mp
import os
import platform
import random
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from importlib.metadata import version
from pathlib import Path

from experiment_common import RESULTS, SeededAer, save_json
import numpy as np
from chocoq.problems.facility_location_problem import generate_flp
from chocoq.problems.graph_coloring_problem import generate_gcp
from chocoq.problems.k_partition_problem import generate_kpp
from chocoq.solvers.optimizers import CobylaOptimizer
from chocoq.solvers.qiskit import ChocoSolver, CyclicSolver, HeaSolver, PenaltySolver
from chocoq.solvers.technology.eliminate import Eliminate_variables

# Stable seeds, ordered independently of Python's randomized hash().
BENCHMARKS = {
    "F1": (generate_flp, (1, 2), 100, 1100),
    "G1": (generate_gcp, (3, 1), 100, 1200),
    "K1": (generate_kpp, (4, 2, 3), 100, 1300),
    "F2": (generate_flp, (2, 3), 100, 1400),
    "G2": (generate_gcp, (3, 2), 100, 1600),
    "K2": (generate_kpp, (6, 3, 5), 100, 1500),
}
SOLVERS = [PenaltySolver, CyclicSolver, HeaSolver, ChocoSolver]
SHOTS, MAX_EVAL, PENALTY = 1024, 120, 10
METRICS = ["depth", "width", "culled_depth", "num_two_qubit_gates"]


def instance(bench, index):
    generator, shape, size, seed = BENCHMARKS[bench]
    random.seed(seed)
    # Generate the entire series in order. Repeated calls with size=1 would
    # always pick the first GCP edge set and the first KPP block allocation.
    if not 0 <= index < size:
        raise ValueError("Index outside the fixed 100-case series")
    batches, configs = generator(index + 1, [shape])
    model = batches[0][index]
    model.set_penalty_lambda(PENALTY)
    return model, configs[0][index], seed + index


def exact_reference(model):
    """Enumerate binary assignments in small batches, independently of Gurobi."""
    n = len(model.variables)
    matrix = np.asarray(model.lin_constr_mtx, dtype=np.int64)
    directions = model.driver_bitstr
    if not np.isin(directions, [-1, 0, 1]).all() or np.any(matrix[:, :-1] @ directions.astype(int).T):
        raise ValueError("Invalid driver move")
    values = {}
    for start in range(0, 1 << n, 8192):
        indices = np.arange(start, min(1 << n, start + 8192))
        bits = (indices[:, None] >> np.arange(n - 1, -1, -1)) & 1
        valid = np.all(bits @ matrix[:, :-1].T == matrix[:, -1], axis=1)
        for x in bits[valid]:
            # No penalty, and include the constant part of the objective.
            values[tuple(x)] = sum(coeff * int(np.prod([x[model.var_idx(v)] for v in term]))
                                    for term, coeff in model.objective.terms.items())
    best = (max if model.obj_sense == "max" else min)(values.values())
    if not np.isclose(best, model.best_cost) or any(model.obj_func(x) != y for x, y in values.items()):
        raise AssertionError("Enumeration, Gurobi or the scoring function disagree")
    optima = {x for x, y in values.items() if y == best}
    start = tuple(map(int, model.get_feasible_solution()))
    if start not in values:
        raise ValueError("Infeasible initial state")
    # Consider a move and its inverse, allowing the amplitude to stay put.
    # This is a reachability bound. It does not model destructive interference.
    def layer(states):
        for u in directions.astype(int):
            states = states | {tuple(x + sign * u) for x in states for sign in (-1, 1)
                               if tuple(x + sign * u) in values}
        return states
    first = reached = layer({start})
    while (expanded := layer(reached)) != reached:
        reached = expanded
    return {
        "best_cost": best, "sense": model.obj_sense, "feasible": len(values),
        "n_optima": len(optima), "one_layer": len(first),
        "optimal_in_one_layer": bool(first & optima),
        "connected_from_start": len(reached), "optimal_reachable": bool(reached & optima),
    }


def run_solver(model, cls, layers, seed, max_eval=MAX_EVAL, shots=SHOTS):
    np.random.seed(seed)
    provider = SeededAer(seed)
    solver = cls(prb_model=model, optimizer=CobylaOptimizer(max_iter=max_eval),
                 provider=provider, num_layers=layers, shots=shots)
    depth, width, cx_depth, cx_count = solver.circuit_analyze(METRICS)
    start = time.perf_counter()
    solver.solve()
    seconds = time.perf_counter() - start
    sr, icr, arg, nfev = solver.evaluation()
    if provider.calls != nfev + 1 or not 0 <= sr <= icr <= 100:
        raise AssertionError("Inconsistent evaluation count or probabilities")
    if cls is ChocoSolver and icr != 100:
        raise AssertionError("Feasibility lost in an ideal circuit")
    return dict(solver=cls.__name__, layers=layers, seed=seed, vars=len(model.variables),
                constraints=len(model.constraints), depth=depth, width=width,
                qubits=solver.circuit.inference_circuit.num_qubits,
                culled_depth=cx_depth, cx_count=cx_count, success_rate=sr,
                in_constraints_rate=icr, arg=arg, nfev=nfev, runtime_s=seconds)


def elimination(model, k, seed):
    # Compare the full solve including circuit construction. At k=0 keep
    # the original solver, without recomputing a different driver basis.
    np.random.seed(seed)
    _ = model.best_cost
    provider = SeededAer(seed)
    start = time.perf_counter()
    if k == 0:
        s = ChocoSolver(prb_model=model, optimizer=CobylaOptimizer(max_iter=MAX_EVAL),
                        provider=provider, num_layers=1, shots=SHOTS)
        depths = s.circuit_analyze(["culled_depth"])
        s.solve()
        p, feasible, _, _ = s.evaluation()
        probs, icrs = [p], [feasible]
    else:
        e = Eliminate_variables(prb_model=model, solver=ChocoSolver,
                                optimizer=CobylaOptimizer(max_iter=MAX_EVAL),
                                provider=provider, num_layers=1, shots=SHOTS,
                                num_frozen_qubit=k)
        probs, icrs, _, _ = e.solve()
        depths = e.circuit_analyze
    elapsed = time.perf_counter() - start
    if not probs or min(icrs) != 100 or len(depths) > len(probs) or len(probs) > 2**k:
        raise AssertionError("Invalid elimination branch")
    return dict(k_frozen=k, vars=len(model.variables), feasible_branches=len(probs),
                quantum_branches=len(depths), max_qubits=len(model.variables)-k+2 if depths else 0,
                avg_culled_depth=float(np.mean(depths)) if depths else 0.0,
                branch_success=probs, sub_depths=depths, runtime_s=elapsed,
                circuit_evaluations=provider.calls)


def analyze_mcx_modes(model, seed):
    rows = []
    for mode in ("constant", "linear"):
        solver = ChocoSolver(prb_model=model, optimizer=CobylaOptimizer(max_iter=1),
                             provider=SeededAer(seed), num_layers=1, shots=SHOTS, mcx_mode=mode)
        depth, width, cx_depth, cx_count = solver.circuit_analyze(METRICS)
        rows.append(dict(mcx_mode=mode, depth=depth, width=width,
                         qubits=solver.circuit.inference_circuit.num_qubits,
                         culled_depth=cx_depth, cx_count=cx_count))
    return rows


def run_case(job):
    bench, index, baseline_layers = job
    model, config, seed = instance(bench, index)
    ref = exact_reference(model)
    case = dict(bench=bench, case_idx=index, seed=seed, config=config, reference=ref)
    case["a"] = [run_solver(model, cls, 1, seed) for cls in SOLVERS]
    case["baselines"] = ([run_solver(model, cls, baseline_layers, seed) for cls in SOLVERS[:-1]]
                         if baseline_layers != 1 else [])
    if case["a"][-1]["success_rate"] > 0 and not ref["optimal_in_one_layer"]:
        raise AssertionError("Success outside the one-layer reachable set")
    if bench == "F1" and index < 20:
        case["b"] = [next((r for r in case["a"] + case["baselines"] if r["solver"] == cls.__name__
                            and r["layers"] == layer), None) or run_solver(model, cls, layer, seed)
                     for cls in SOLVERS for layer in range(1, 8)]
    if bench in ("F1", "K1", "F2", "G2") and index < 10:
        case["c"] = [elimination(model, k, seed) for k in range(4)]
    if index == 0:
        case["d"] = analyze_mcx_modes(model, seed)
    if bench == "G1":
        # Append one direction without looking at color costs or an optimal state.
        _, end = model.pairs_adjacent[0]
        bridge = np.zeros(12, dtype=int)
        bridge[3*end+1:3*end+3] = [-1, 1]
        bridge[10:12] = [1, -1]
        model._driver_bitstr = np.vstack((model.driver_bitstr, bridge))
        new_ref = exact_reference(model)
        if new_ref["connected_from_start"] != new_ref["feasible"]:
            raise AssertionError("The additional G1 direction did not connect all states")
        case["extra"] = dict(bridge=bridge, reference=new_ref,
                             result=run_solver(model, ChocoSolver, 1, seed))
    return case


def init_worker():
    import gurobipy as gp
    gp.setParam("OutputFlag", 0)
    gp.setParam("Threads", 1)


def run_choco_case(job):
    bench, index, layers = job
    model, config, seed = instance(bench, index)
    result = run_solver(model, ChocoSolver, layers, seed)
    return dict(bench=bench, case_idx=index, seed=seed, config=config, result=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--baseline-layers", type=int, default=7)
    parser.add_argument("--cases", type=int, default=100)
    parser.add_argument("--benchmarks", nargs="+", choices=tuple(BENCHMARKS), help="Run only the named benchmark groups")
    parser.add_argument("--choco-only", action="store_true",
                        help="Run only Choco-Q at --baseline-layers on the same instances")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.cases <= 100:
        parser.error("specify between 1 and 100 cases per benchmark")
    if min(args.workers, args.baseline_layers) < 1:
        parser.error("workers and baseline layers must be positive")
    selected = tuple(dict.fromkeys(args.benchmarks or BENCHMARKS))
    suffix = "_" + "_".join(selected) if args.benchmarks else ""
    prefix = "choco" if args.choco_only else "controlled"
    output = args.output or RESULTS / f"{prefix}_{args.cases}_L{args.baseline_layers}{suffix}.json"
    run = run_choco_case if args.choco_only else run_case
    jobs = [(name, i, args.baseline_layers) for i in range(args.cases) for name in selected]
    start = time.perf_counter()
    cases = {}
    failures = []
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp.get_context("spawn"), initializer=init_worker) as pool:
        futures = {pool.submit(run, job): job for job in reversed(jobs)}
        for future in as_completed(futures):
            job = futures[future]
            try:
                cases[job] = future.result()
            except Exception as exc:
                failures.append((job, repr(exc)))
                print("FAILED", job, repr(exc), flush=True)
                continue
            print(f"{len(cases):2}/{len(jobs)}  {job[:2]}  {time.perf_counter()-start:.1f}s", flush=True)
    if failures:
        save_json(output.with_suffix(".partial.json"), dict(failed=failures, cases=list(cases.values())))
        raise RuntimeError(f"{len(failures)} incomplete jobs. No final result written.")
    save_json(output, dict(
        backend="CPU AerSimulator(statevector)", workers=args.workers,
        platform=platform.platform(), python=platform.python_version(), logical_cpus=os.cpu_count(),
        versions={p: version(p) for p in ("qiskit", "qiskit-aer", "gurobipy", "scipy", "numpy")},
        shots=SHOTS, max_eval=MAX_EVAL, penalty=PENALTY, baseline_layers=args.baseline_layers,
        wall_seconds=time.perf_counter()-start, benchmarks=selected, cases=[cases[j] for j in jobs],
    ))


if __name__ == "__main__":
    main()
