# Quantum Algorithms

A hands-on collection of quantum algorithms, each implemented **three ways** so
you can compare ideal theory, ideal simulation, and a real quantum computer:

| Backend | What it is | Needs token? |
|---------|-----------|-------------|
| **PennyLane** | Local simulator — returns *exact* probabilities (the ground truth) | No |
| **Qiskit Aer** | Local simulator — ideal gates + finite-shot sampling noise | No |
| **IBM Hardware** | A *real* IBM quantum computer — real gate/decoherence/readout noise | Yes |

Every algorithm folder also includes (where useful) a **classical** baseline so
you can see exactly what the quantum version is beating.

---

## Repository Structure

```
quantum_proj/
│
├── 01_foundations/
│   └── superposition/          ← Hadamard, multi-qubit superposition
│
├── 02_search/
│   └── grover/                 ← Grover's search (√N speedup) + classical baseline
│
├── 03_factoring_and_number_theory/
│   └── quantum_fourier_transform/   ← QFT (engine of Shor's & Phase Estimation)
│
├── notebooks/                  ← interactive Jupyter notebooks per algorithm
│
├── .env.example                ← template for your IBM credentials
├── .gitignore                  ← keeps secrets out of git
├── requirements.txt            ← all dependencies
└── README.md                   ← this file
```

Each algorithm folder contains:

```
<algorithm>/
├── <algo>_qiskit.py       # Qiskit Aer simulator
├── <algo>_ibm.py          # Real IBM hardware
├── <algo>_pennylane.py    # PennyLane simulator
├── <algo>_classical.py    # (where relevant) classical baseline
├── README.md              # overview, file table, key insights
├── THEORY.md              # the math
└── images/                # circuit diagrams + result charts (auto-generated)
```

---

## Algorithms

| # | Algorithm | Folder | Qiskit | IBM | PennyLane | Classical |
|---|-----------|--------|:------:|:---:|:---------:|:---------:|
| 1 | Superposition | `01_foundations/superposition` | ✅ | ✅ | ✅ | — |
| 2 | Grover's Search | `02_search/grover` | ✅ | ✅ | ✅ | ✅ |
| 3 | Quantum Fourier Transform | `03_factoring.../quantum_fourier_transform` | ✅ | ✅ | ✅ | — |

*(More coming: Phase Estimation, Shor's, Deutsch-Josza, Bernstein-Vazirani,
Simon's, Teleportation, Superdense Coding, and more.)*

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Add your IBM Quantum credentials (only needed for the `_ibm.py` files)

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Then edit `.env` and paste your token from <https://quantum.ibm.com/>:

```
IBM_QUANTUM_TOKEN="paste_your_token_here"
IBM_QUANTUM_INSTANCE="ibm-q/open/main"
```

> ⚠️ **Never commit your `.env` file.** It is already in `.gitignore`.

---

## Running an Algorithm

```bash
cd 02_search/grover

python grover_pennylane.py    # exact theory
python grover_qiskit.py       # local simulation
python grover_classical.py    # classical baseline
python grover_ibm.py          # real quantum hardware (needs .env)
```

Each script prints results to the console and saves circuit diagrams + charts
into that folder's own `images/` directory.

---

## The Big Idea

Run the same algorithm on all three backends and compare the result images.
You'll *see* the difference between:

- **theory** (PennyLane — perfect),
- **ideal simulation** (Qiskit Aer — perfect gates, sampling noise), and
- **reality** (IBM hardware — real quantum noise).

For example, Grover's search for |101⟩ gives **94.5%** in PennyLane, **~93%** in
Aer, and **~81%** on a real IBM chip — the gap is the price of real hardware.

---

## License

MIT — see `LICENSE`.
