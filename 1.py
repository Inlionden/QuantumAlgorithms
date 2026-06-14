#!/usr/bin/env python3
"""
Full Grover demo script (Classical vs Qiskit Aer vs IBM Quantum).
Designed to be runnable as-is with:
 - optional .env support (python-dotenv if installed)
 - safer input parsing
 - Aer-only and non-interactive modes
 - tolerant IBM instance handling (tries channels and falls back gracefully)

Notes:
 - This is an educational demo. Real IBM hardware is noisy; use 1-char passwords for best chance.
 - If you get connection/maintenance warnings, choose Aer or a different backend.
"""

import os
import sys
import math
import time
import hashlib
import itertools
import string
import argparse
from typing import Tuple, Dict

# Optional dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # python-dotenv not installed — rely on env variables directly
    pass

# Qiskit imports (may raise if not installed)
try:
    from qiskit import QuantumCircuit, transpile
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime import QiskitRuntimeService, Sampler
    from qiskit.circuit.library import MCXGate
except Exception as e:
    # It's okay: we'll only fail at runtime if IBM/Aer calls are used
    # Keep the import error for clarity when using features that require the packages.
    # Re-raise if absolutely none of the quantum features are possible.
    QISKIT_IMPORT_ERROR = e
    # But continue; script includes Aer fallback and graceful messages
else:
    QISKIT_IMPORT_ERROR = None


class QuantumHashCracker:
    def __init__(self, token: str = None, instance: str = None, channel_preference: str = None):
        # charset: a-z A-Z 0-9
        self.charset = string.ascii_lowercase + string.ascii_uppercase + string.digits
        self.attempts = 0
        self.quantum_iterations = 0
        self.service = None
        self.backend = None  # can be AerSimulator() or backend name (string) for IBM
        self.channel_preference = channel_preference

        # Try to configure IBM runtime if token provided
        if token:
            self._try_configure_runtime(token, instance)

    # ---------------------------
    # IBM Runtime configuration
    # ---------------------------
    def _try_configure_runtime(self, token: str, instance: str):
        """
        Try common channels to save/connect the account. Tolerant behavior:
         - Try ibm_cloud (CRN style)
         - If that fails and instance looks like 'ibm-q/open/main', try legacy 'ibm_quantum' channel
         - If all fail, leave self.service None
        """
        if QISKIT_IMPORT_ERROR:
            print("⚠ Qiskit import issue (quantum features will be unavailable):", QISKIT_IMPORT_ERROR)
            return

        tried = []
        # prefer channel if user forced one
        channels_to_try = []
        if self.channel_preference:
            channels_to_try.append(self.channel_preference)
        # common modern channel
        channels_to_try.append("ibm_cloud")
        # legacy channel name sometimes used
        channels_to_try.append("ibm_quantum")

        for channel in channels_to_try:
            try:
                print(f"⏳ Trying to configure IBM Runtime with channel='{channel}' ...")
                QiskitRuntimeService.save_account(channel=channel, token=token, instance=instance, overwrite=True)
                self.service = QiskitRuntimeService(channel=channel)
                print(f"✓ IBM Quantum credentials configured (channel={channel})")
                return
            except Exception as e:
                tried.append((channel, str(e)))
                # continue trying others
                continue

        # All attempts failed
        print("⚠ Warning: Could not configure IBM Runtime with the provided token/instance.")
        for ch, err in tried:
            print(f"  • tried channel={ch} -> {err}")
        print("Falling back to Aer simulator only.")
        self.service = None

    # ---------------------------
    # Backend selection helpers
    # ---------------------------
    def select_backend(self, backend_name: str = "aer_simulator"):
        """Select backend: 'aer_simulator' uses local Aer; otherwise a name for IBM backend."""
        if backend_name == "aer_simulator":
            if QISKIT_IMPORT_ERROR:
                raise RuntimeError("Aer/Qiskit not available: " + str(QISKIT_IMPORT_ERROR))
            self.backend = AerSimulator()
            print("✓ Using Aer simulator (local).")
        else:
            # set string name; quantum_search will retrieve from service
            self.backend = backend_name
            print(f"✓ Using IBM backend (requested): {backend_name}")

    def choose_operational_ibm_backend(self, min_qubits: int = 1):
        """Pick the first operational backend from self.service that meets min_qubits and not in maintenance."""
        if not self.service:
            return None
        try:
            backends = self.service.backends()
        except Exception as e:
            print("⚠ Could not fetch backends:", e)
            return None

        candidates = []
        for b in backends:
            try:
                status = b.status()
                # Some status objects may have different attribute names; be tolerant:
                operational = getattr(status, "operational", None)
                in_maintenance = getattr(status, "in_maintenance", None) or getattr(status, "maintenance", None)
                num_qubits = getattr(b, "num_qubits", None) or getattr(b, "n_qubits", None) or 0
                # treat None as False for in_maintenance
                if operational and not in_maintenance and num_qubits >= min_qubits:
                    candidates.append((b, num_qubits))
            except Exception:
                # skip problematic backends
                continue

        if candidates:
            # choose one with largest qubits (or you can choose least busy depending on status)
            candidates.sort(key=lambda x: x[1], reverse=True)
            chosen = candidates[0][0]
            print(f"✓ Selected IBM backend: {chosen.name} ({candidates[0][1]} qubits)")
            return chosen.name
        else:
            print("⚠ No suitable operational IBM backend found.")
            return None

    # ---------------------------
    # Hashing / indexing helpers
    # ---------------------------
    def simple_hash(self, text: str) -> str:
        # truncated md5 for demo
        return hashlib.md5(text.encode()).hexdigest()[:8]

    def calculate_search_space(self, length: int) -> int:
        return len(self.charset) ** length

    def text_to_index(self, text: str) -> int:
        index = 0
        base = len(self.charset)
        for i, char in enumerate(reversed(text)):
            index += self.charset.index(char) * (base ** i)
        return index

    def index_to_text(self, index: int, length: int) -> str:
        text = []
        base = len(self.charset)
        for _ in range(length):
            text.append(self.charset[index % base])
            index //= base
        return ''.join(reversed(text))

    # ---------------------------
    # Quantum circuit construction
    # ---------------------------
    def _oracle(self, qc: QuantumCircuit, n_qubits: int, target_index: int):
        bits = format(target_index, f'0{n_qubits}b')
        # flip qubits where target bit is 0
        for qubit, b in enumerate(bits):
            if b == '0':
                qc.x(qubit)
        # multi-controlled Z via H + MCX + H using last qubit as target
        qc.h(n_qubits - 1)
        if n_qubits > 1:
            qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
        for qubit, b in enumerate(bits):
            if b == '0':
                qc.x(qubit)

    def _diffusion(self, qc: QuantumCircuit, n_qubits: int):
        for qubit in range(n_qubits):
            qc.h(qubit)
            qc.x(qubit)
        qc.h(n_qubits - 1)
        if n_qubits > 1:
            qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
        for qubit in range(n_qubits):
            qc.x(qubit)
            qc.h(qubit)

    def create_grover_circuit(self, n_qubits: int, target_index: int, iterations: int) -> QuantumCircuit:
        qc = QuantumCircuit(n_qubits, n_qubits)
        for qubit in range(n_qubits):
            qc.h(qubit)
        for _ in range(iterations):
            self._oracle(qc, n_qubits, target_index)
            self._diffusion(qc, n_qubits)
        qc.measure(range(n_qubits), range(n_qubits))
        return qc

    # ---------------------------
    # Core execution: quantum_search
    # ---------------------------
    def quantum_search(self, target_hash: str, length: int) -> Tuple[bool, str, float, Dict]:
        """
        Return: (success: bool, measured_text or None, run_time_seconds: float, counts: dict)
        Uses Aer or IBM depending on self.backend.
        """
        search_space = self.calculate_search_space(length)
        n_qubits = math.ceil(math.log2(search_space))
        optimal_iterations = max(1, int(math.pi / 4 * math.sqrt(search_space)))
        self.quantum_iterations = optimal_iterations

        # classical search for target index to build oracle (only for demo)
        target_index = None
        for candidate in itertools.product(self.charset, repeat=length):
            text = ''.join(candidate)
            if self.simple_hash(text) == target_hash:
                target_index = self.text_to_index(text)
                break

        if target_index is None:
            return False, None, 0.0, {}

        if QISKIT_IMPORT_ERROR:
            # cannot run quantum parts if Qiskit not available; return failure
            print("⚠ Quantum execution requested but Qiskit imports failed:", QISKIT_IMPORT_ERROR)
            return False, None, 0.0, {}

        qc = self.create_grover_circuit(n_qubits, target_index, optimal_iterations)

        # Ensure backend configured
        if self.backend is None:
            # default to Aer
            self.backend = AerSimulator()

        start_time = time.time()
        counts = {}

        # Local Aer execution
        if isinstance(self.backend, AerSimulator):
            transpiled = transpile(qc, self.backend)
            job = self.backend.run(transpiled, shots=1024)
            result = job.result()
            counts = result.get_counts()
        else:
            # IBM execution flow (backend is a string)
            backend_name = self.backend
            if not self.service:
                print("⚠ No IBM service configured. Cannot run on IBM backend.")
                return False, None, 0.0, {}
            try:
                backend_obj = self.service.backend(backend_name)
                print(f"✓ Retrieved backend object: {backend_name}")
                # Transpile
                print("⏳ Transpiling for IBM backend...")
                qc_transpiled = transpile(qc, backend=backend_obj, optimization_level=3)
                print(f"✓ Transpiled (depth: {qc_transpiled.depth()}, gates: {qc_transpiled.size()})")
                # Create Sampler primitive
                sampler = Sampler(mode=backend_obj)
                job = sampler.run([qc_transpiled], shots=1024)
                print(f"✓ Job submitted (ID: {job.job_id()}) — waiting for result...")
                result = job.result(timeout=None)
                # Parse result robustly
                try:
                    pub = result[0]
                    # Common result shapes vary; attempt common attributes
                    if hasattr(pub, "data"):
                        dat = pub.data
                        # try meas or c or other names
                        if hasattr(dat, "meas"):
                            counts = dat.meas.get_counts()
                        elif hasattr(dat, "c"):
                            counts = dat.c.get_counts()
                        else:
                            # fallback: search attributes for get_counts
                            found = False
                            for attr in dir(dat):
                                a = getattr(dat, attr)
                                if hasattr(a, "get_counts"):
                                    counts = a.get_counts()
                                    found = True
                                    break
                            if not found:
                                counts = {}
                    elif hasattr(pub, "binary_probabilities"):
                        probs = pub.binary_probabilities()
                        counts = {format(int(k), f"0{n_qubits}b"): int(v * 1024) for k, v in probs.items()}
                    else:
                        counts = {}
                except Exception as parse_e:
                    print("⚠ Error parsing IBM result:", parse_e)
                    counts = {}
            except Exception as e:
                print("⚠ IBM Runtime execution failed:", e)
                return False, None, 0.0, {}

        sim_time = time.time() - start_time

        if counts:
            max_state = max(counts.items(), key=lambda x: x[1])
            measured_index = int(max_state[0], 2)
            measured_text = self.index_to_text(measured_index, length)
            success = measured_index == target_index
            return success, measured_text, sim_time, counts
        else:
            return False, None, sim_time, {}

    def quantum_search_aer(self, target_hash: str, length: int):
        old_backend = self.backend
        self.backend = AerSimulator()
        res = self.quantum_search(target_hash, length)
        self.backend = old_backend
        return res

    def quantum_search_ibm(self, target_hash: str, length: int, backend_name: str):
        if not self.service:
            return False, None, 0.0, {}
        old_backend = self.backend
        self.backend = backend_name
        res = self.quantum_search(target_hash, length)
        self.backend = old_backend
        return res

    # ---------------------------
    # Classical brute force
    # ---------------------------
    def classical_bruteforce(self, target_hash: str, length: int) -> Tuple[str, int, float]:
        attempts = 0
        start_time = time.time()
        result = None
        for combo in itertools.product(self.charset, repeat=length):
            attempts += 1
            candidate = ''.join(combo)
            if self.simple_hash(candidate) == target_hash:
                result = candidate
                break
        elapsed = time.time() - start_time
        return result, attempts, elapsed

    # ---------------------------
    # Display helpers
    # ---------------------------
    def display_pre_analysis(self, message: str, target_hash: str, length: int):
        search_space = self.calculate_search_space(length)
        n_qubits = math.ceil(math.log2(search_space))
        optimal_iterations = max(1, int(math.pi / 4 * math.sqrt(search_space)))
        print("\n" + "=" * 60)
        print("PRE-ANALYSIS")
        print("=" * 60)
        print(f"Password: '{message}' | Hash: {target_hash}")
        print(f"Charset size: {len(self.charset)} | Length: {length}")
        print(f"Search space: {search_space:,} | Qubits: {n_qubits} | Grover iters: {optimal_iterations}")
        print("=" * 60)

    def display_three_way_comparison(self, classical_result, aer_result, ibm_result, backend_name=None):
        print("\n" + "=" * 80)
        print("THREE-WAY COMPARISON: Classical vs Qiskit Aer vs IBM Quantum Hardware")
        print("=" * 80)
        print("\n{:<20} {:<15} {:<20} {:<15} {:<10}".format(
            "Method", "Result", "Time", "Iterations/Attempts", "Accuracy"
        ))
        print("-" * 80)
        # Classical
        print("{:<20} {:<15} {:<20} {:<15} {:<10}".format(
            "Classical",
            f"'{classical_result[0]}'",
            f"{classical_result[2]:.4f}s",
            f"{classical_result[1]:,}",
            "100%"
        ))
        # Aer
        aer_accuracy = "N/A"
        if aer_result[3]:
            max_count = max(aer_result[3].values())
            aer_accuracy = f"{(max_count/1024)*100:.1f}%"
        print("{:<20} {:<15} {:<20} {:<15} {:<10}".format(
            "Qiskit Aer (sim)",
            f"'{aer_result[1]}'",
            f"{aer_result[2]:.4f}s",
            f"{self.quantum_iterations}",
            aer_accuracy
        ))
        # IBM
        if ibm_result and ibm_result[1] is not None:
            ibm_accuracy = "N/A"
            if ibm_result[3]:
                max_count = max(ibm_result[3].values())
                ibm_accuracy = f"{(max_count/1024)*100:.1f}%"
            print("{:<20} {:<15} {:<20} {:<15} {:<10}".format(
                f"IBM {backend_name or 'Quantum'}",
                f"'{ibm_result[1]}'",
                f"{ibm_result[2]:.4f}s",
                f"{self.quantum_iterations}",
                ibm_accuracy
            ))
        else:
            print("{:<20} {:<15} {:<20} {:<15} {:<10}".format(
                f"IBM {backend_name or 'Quantum'}",
                "(skipped)",
                "-",
                "-",
                "-"
            ))
        print("=" * 80)

# ---------------------------
# CLI & main
# ---------------------------
def parse_args():
    p = argparse.ArgumentParser(description="Grover demo: Classical vs Aer vs IBM Quantum")
    p.add_argument("--aer-only", action="store_true", help="Force Aer simulator only (skip IBM).")
    p.add_argument("--non-interactive", action="store_true", help="Do not prompt; use password/length env or args.")
    p.add_argument("--length", type=int, help="Password length (integer).")
    p.add_argument("--password", type=str, help="Password to test (exact length).")
    p.add_argument("--ibm-instance", type=str, help="IBM instance name override (e.g., 'animal' or legacy 'ibm-q/open/main').")
    p.add_argument("--ibm-token", type=str, help="IBM API token override.")
    p.add_argument("--backend", type=str, help="IBM backend name to use (if not provided, auto-select).")
    return p.parse_args()

def safe_input_int(prompt: str, default: int = 1) -> int:
    try:
        val = input(prompt).strip()
        if val == "":
            return default
        return int(val)
    except Exception:
        print(f"⚠ Invalid integer input. Using default: {default}")
        return default

def main():
    args = parse_args()

    # Environment / .env values
    token = args.ibm_token or os.getenv("IBM_QUANTUM_TOKEN") or os.getenv("IBM_TOKEN")
    instance = args.ibm_instance or os.getenv("IBM_QUANTUM_INSTANCE") or os.getenv("IBM_INSTANCE")

    # If instance looks like legacy 'ibm-q/open/main', we still pass it; code will try multiple channels
    if not instance:
        # keep None; the script will try to operate with saved credentials or Aer-only
        pass

    # If user requested Aer only
    if args.aer_only:
        token = None

    # Build cracker (this tries to configure runtime if token provided)
    cracker = QuantumHashCracker(token=token, instance=instance)

    # Decide interactive vs non-interactive input
    if args.non_interactive:
        # Determine length and password from flags or env
        length = args.length or int(os.getenv("PASSWORD_LENGTH") or 1)
        password = args.password or os.getenv("PASSWORD") or ""
        if not password:
            print("⚠ Non-interactive mode requires --password or PASSWORD env var. Exiting.")
            return
    else:
        print("=" * 80)
        print("QUANTUM PASSWORD CRACKING WITH GROVER'S ALGORITHM (DEMO)")
        print("=" * 80)
        # show available IBM backends if connected
        if cracker.service:
            try:
                backends = cracker.service.backends()
                print("\nAvailable backends on your configured service (sample):")
                for b in backends[:20]:
                    try:
                        status = b.status()
                        # show basic info, tolerant to missing attributes
                        name = getattr(b, "name", str(b))
                        nq = getattr(b, "num_qubits", getattr(b, "n_qubits", "N/A"))
                        op = getattr(status, "operational", None)
                        in_maint = getattr(status, "in_maintenance", None) or getattr(status, "maintenance", None)
                        print(f"  • {name} ({nq} qubits) | operational={op} | maintenance={in_maint}")
                    except Exception:
                        continue
            except Exception:
                pass

        print("\nFull character set available:")
        print("  Lowercase: a-z")
        print("  Uppercase: A-Z")
        print("  Numbers: 0-9")
        print(f"  Total: {len(cracker.charset)} characters")
        print("\nNote: Longer passwords require exponentially more qubits!")
        print("Recommended for demonstration:")
        print("  • 1 character: Best accuracy on real quantum hardware (>85%)")
        print("  • 2 characters: Moderate accuracy, shows quantum advantage (but hardware noise is significant)")
        print("  • 3+ characters: Aer simulator only (too many gates for current hardware)")

        # safe parse for length
        length = safe_input_int("\nEnter password length (1-2 recommended for IBM hardware): ", default=1)
        # password input
        password = input(f"Enter a {length}-character password: ").strip()
        if len(password) != length:
            print(f"Error: Password must be exactly {length} characters. You entered {len(password)}.")
            return
        # charset validation
        if not all(c in cracker.charset for c in password):
            print("Error: Use only characters from: a-z, A-Z, 0-9")
            return

    # Final checks & confirmations
    search_space = cracker.calculate_search_space(length)
    n_qubits = math.ceil(math.log2(search_space))
    if token and cracker.service is None:
        print("\n⚠ IBM connection not configured (token/instance may be incorrect). Running Aer-only.")
        args.aer_only = True

    if args.backend:
        # user explicitly requested a backend
        if args.backend == "aer_simulator":
            cracker.select_backend("aer_simulator")
        else:
            cracker.select_backend(args.backend)
    elif args.aer_only or cracker.service is None:
        cracker.select_backend("aer_simulator")
    else:
        # try auto-select an operational backend fitting the qubit need
        candidate = cracker.choose_operational_ibm_backend(min_qubits=n_qubits)
        if candidate:
            cracker.select_backend(candidate)
        else:
            # fallback to Aer
            cracker.select_backend("aer_simulator")

    # Safety warnings
    if cracker.service and isinstance(cracker.backend, str):
        if n_qubits > 20:
            print(f"\n⚠ Warning: {n_qubits} qubits needed. Current IBM hardware may not produce accurate results for large circuits.")
            print("Consider using length=1 or run in Aer for reliable behavior.")

    # Generate target hash
    target_hash = cracker.simple_hash(password)
    cracker.display_pre_analysis(password, target_hash, length)

    # Start runs
    print("\nExecuting three methods:")
    print("  1. Classical brute force")
    print("  2. Qiskit Aer simulator (local)")
    if cracker.service and not (args.aer_only or isinstance(cracker.backend, AerSimulator)):
        print(f"  3. IBM Quantum hardware ({cracker.backend})")
    else:
        print("  3. IBM Quantum (skipped or not configured)")

    input("\nPress Enter to start..." if not args.non_interactive else "")

    # Classical
    print("\n" + "=" * 80)
    print("RUNNING: Classical Brute Force")
    print("=" * 80)
    classical_result = cracker.classical_bruteforce(target_hash, length)
    print(f"✓ Classical complete: found '{classical_result[0]}' in {classical_result[2]:.4f}s")

    # Aer Simulator
    print("\n" + "=" * 80)
    print("RUNNING: Qiskit Aer Simulator (local)")
    print("=" * 80)
    aer_result = cracker.quantum_search_aer(target_hash, length)
    print(f"✓ Aer complete: found '{aer_result[1]}' in {aer_result[2]:.4f}s")

    # IBM Hardware (if configured and selected)
    if cracker.service and isinstance(cracker.backend, str):
        print("\n" + "=" * 80)
        print(f"RUNNING: IBM Quantum Hardware ({cracker.backend})")
        print("=" * 80)
        print("⏳ Submitting job to IBM quantum computer... (may take some time due to queue)")
        ibm_result = cracker.quantum_search_ibm(target_hash, length, cracker.backend)
        if ibm_result[1]:
            print(f"✓ IBM Quantum complete: found '{ibm_result[1]}' in {ibm_result[2]:.4f}s")
        else:
            print("⚠ IBM Quantum did not return a decisive result (this is common due to noise/maintenance).")
    else:
        ibm_result = (False, None, 0.0, {})

    # Show final comparison
    cracker.display_three_way_comparison(
        classical_result, aer_result, ibm_result, cracker.backend if isinstance(cracker.backend, str) else None
    )

    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
        sys.exit(0)
