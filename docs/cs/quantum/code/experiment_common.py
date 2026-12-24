"""Shared, local experiment settings. No cloud account or network is needed."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
if (ROOT / "Choco-Q" / "chocoq").is_dir():
    sys.path.insert(0, str(ROOT / "Choco-Q"))
if (ROOT / "license" / "gurobi.lic").is_file():
    os.environ.setdefault("GRB_LICENSE_FILE", str(ROOT / "license" / "gurobi.lic"))
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "RAYON_NUM_THREADS"):
    os.environ.setdefault(name, "1")

import numpy as np
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from chocoq.solvers.qiskit.provider.provider import CORE_BASIS_GATES, Provider


class SeededAer(Provider):
    """Use the same gate basis and one deterministic stream of shots per run."""

    def __init__(self, seed):
        super().__init__()
        self.seed = seed
        self.calls = 0
        self.backend = AerSimulator(max_parallel_threads=1)
        self.pass_manager = generate_preset_pass_manager(
            optimization_level=2, basis_gates=CORE_BASIS_GATES, seed_transpiler=seed
        )

    def get_counts(self, qc, shots):
        self.calls += 1
        result = self.backend.run(
            qc, shots=shots, method="statevector", seed_simulator=self.seed + self.calls
        ).result()
        counts = result.get_counts()
        if sum(counts.values()) != shots:
            raise RuntimeError("Simulator returned an unexpected number of shots")
        return counts


def save_json(path, data):
    """Write only complete JSON. Historical inputs are kept outside results/."""
    def encode(x):
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, np.generic):
            return x.item()
        raise TypeError(type(x).__name__)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, default=encode, ensure_ascii=False, indent=2,
                              allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    print(f"Saved {path}")
