"""Reproduce the report’s small instances and G1 state probabilities."""
import random
from experiment_common import RESULTS, SeededAer, save_json
from run_experiments import PENALTY, elimination, exact_reference, instance, run_solver
import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from chocoq.model import LinearConstrainedBinaryOptimization as LcboModel
from chocoq.problems.facility_location_problem import generate_flp
from chocoq.problems.graph_coloring_problem import generate_gcp
from chocoq.problems.k_partition_problem import generate_kpp
from chocoq.solvers.qiskit import (
    PenaltySolver,
    CyclicSolver,
    HeaSolver,
    ChocoSolver,
)
from chocoq.solvers.qiskit.circuit.circuit_components import commute_compnt


def make_custom_model():
    m = LcboModel()
    x = m.addVars(5, name="x")
    m.setObjective((x[0] + x[1]) * x[3] + x[2], "max")
    m.addConstr(x[0] + x[1] - x[2] == 0)
    m.addConstr(x[2] + x[3] - x[4] == 1)
    m.set_penalty_lambda(PENALTY)
    return m


def exp1_custom():
    print("=== EXP 1: Custom 5-var LCBO ===")
    m = make_custom_model()
    ref = exact_reference(m)
    opt_cost, opt_sol = m.optimize()
    print(f"Gurobi optimal: {opt_cost}, {opt_sol}")
    configs = [
        (PenaltySolver, 5),
        (CyclicSolver, 5),
        (HeaSolver, 5),
        (ChocoSolver, 1),
        (ChocoSolver, 2),
        (ChocoSolver, 3),
    ]
    rows = []
    for cls, layers in configs:
        r = run_solver(m, cls, layers, seed=42)
        print(
            f"  {r['solver']:14s} L={r['layers']} | SR={r['success_rate']:6.2f}% "
            f"ICR={r['in_constraints_rate']:6.2f}% ARG={r['arg']:7.4f} "
            f"depth={r['culled_depth']:4d} w={r['width']:2d} it={r['nfev']:3d} t={r['runtime_s']:.2f}s"
        )
        rows.append(r)
    return {"reference": ref, "optimal_cost": float(opt_cost), "optimal_sol": opt_sol, "rows": rows}


def exp2_benchmarks():
    print("\n=== EXP 2: HPCA 2025 Scale-1 Benchmarks (F1, G1, K1; 3 cases each) ===")
    random.seed(42)
    np.random.seed(42)
    num_cases = 3
    flp_pkgs, _ = generate_flp(num_cases, [(1, 2)], 1, 20)
    gcp_pkgs, _ = generate_gcp(num_cases, [(3, 1)])
    kpp_pkgs, _ = generate_kpp(num_cases, [(4, 2, 3)], 1, 20)

    bench_map = {
        "F1": flp_pkgs[0],
        "G1": gcp_pkgs[0],
        "K1": kpp_pkgs[0],
    }
    solvers = [
        (PenaltySolver, 5),
        (CyclicSolver, 5),
        (HeaSolver, 5),
        (ChocoSolver, 1),
    ]
    results = {}
    for name, problems in bench_map.items():
        results[name] = []
        print(f"-- Benchmark {name} (vars={len(problems[0].variables)}, constr={len(problems[0].constraints)}) --", flush=True)
        for cls, layers in solvers:
            case_rows = []
            for idx, prb in enumerate(problems):
                prb.set_penalty_lambda(PENALTY)
                r = run_solver(prb, cls, layers, seed=42+idx)
                r["case_idx"] = idx
                case_rows.append(r)
                print(f"    [{name} case {idx} {cls.__name__}] SR={r['success_rate']:.2f}% ICR={r['in_constraints_rate']:.2f}% t={r['runtime_s']:.2f}s", flush=True)
            avg = {
                "solver": cls.__name__,
                "layers": layers,
                "vars": len(problems[0].variables),
                "constraints": len(problems[0].constraints),
                "success_rate": float(np.mean([c["success_rate"] for c in case_rows])),
                "in_constraints_rate": float(np.mean([c["in_constraints_rate"] for c in case_rows])),
                "arg": float(np.mean([c["arg"] for c in case_rows])),
                "culled_depth": float(np.mean([c["culled_depth"] for c in case_rows])),
                "depth": float(np.mean([c["depth"] for c in case_rows])),
                "width": float(np.mean([c["width"] for c in case_rows])),
                "nfev": float(np.mean([c["nfev"] for c in case_rows])),
                "runtime_s": float(np.mean([c["runtime_s"] for c in case_rows])),
                "cases": case_rows,
            }
            print(
                f"  {avg['solver']:14s} L={layers} | avg SR={avg['success_rate']:6.2f}% "
                f"ICR={avg['in_constraints_rate']:6.2f}% ARG={avg['arg']:7.4f} "
                f"cdepth={avg['culled_depth']:6.1f} w={avg['width']:4.1f} it={avg['nfev']:5.1f} t={avg['runtime_s']:.2f}s"
            )
            results[name].append(avg)
    return results


def exp3_variable_elimination():
    print("\n=== EXP 3: Variable Elimination on F1 (num_frozen_qubit=0,1,2) ===")
    flp_pkgs, _ = generate_flp(1, [(1, 2)], 1, 20)
    prb = flp_pkgs[0][0]
    rows = []

    prb.set_penalty_lambda(PENALTY)
    for k in range(3):
        row = elimination(prb, k, 42)
        print(f"  frozen={k} | circuits={row['quantum_branches']} | depth={row['avg_culled_depth']}")
        rows.append(row)
    return rows


def g1_state_probabilities():
    """Record the state probabilities for the G1 example in the report."""
    beta = np.pi / 4
    model, config, _ = instance("G1", 0)
    # Recolor vertex 2 from color 2 to 3. Update slack variables for that edge.
    bridge = [0,0,0, 0,-1,1, 0,0,0, 0,1,-1]
    assert np.all(model.lin_constr_mtx[:, :-1] @ bridge == 0)
    results = {}
    for name in ("basis", "extra"):
        if name == "extra":
            model._driver_bitstr = np.vstack((model.driver_bitstr, bridge))
        ref = exact_reference(model)
        n = len(model.variables)
        qc = QuantumCircuit(n+2)
        for i in np.flatnonzero(model.get_feasible_solution()):
            qc.x(i)
        commute_compnt(qc, beta, model.driver_bitstr, [n, n+1], "constant")
        probs = Statevector.from_instruction(qc).probabilities_dict()
        opt, labels = 0.0, {}
        for bitstring, p in probs.items():
            if p < 1.e-14:
                continue
            x = np.array(list(map(int, bitstring[::-1])))
            assert not x[n:].any()
            assert np.all(model.lin_constr_mtx[:, :-1] @ x[:n] == model.lin_constr_mtx[:, -1])
            label = "".join(str(i+1) for i in np.argmax(x[:9].reshape(3,3), axis=1))
            labels[label] = float(p)
            if model.obj_func(x[:n]) == ref["best_cost"]:
                opt += float(p)
        compiled = SeededAer(1200).transpile(qc)
        results[name] = dict(reference=ref, p_opt=opt, distribution=labels,
                             depth_cx=compiled.depth(filter_function=lambda inst: inst.operation.name=="cx"))
    return dict(config=config, bridge=bridge, beta=beta, **results)

if __name__ == "__main__":
    random.seed(42)
    np.random.seed(42)
    data = {
        "exp1_custom": exp1_custom(),
        "exp2_benchmarks": exp2_benchmarks(),
        "exp3_variable_elimination": exp3_variable_elimination(),
    }
    save_json(RESULTS / "small.json", data)
    save_json(RESULTS / "g1_state_probabilities.json", g1_state_probabilities())
