import pennylane as qml
import numpy as np

# 1-qubit local simulator
dev = qml.device("default.qubit", wires=1, shots=1000)

@qml.qnode(dev)
def circuit():
    qml.Hadamard(wires=0)   # create superposition
    return qml.counts(wires=0)

# Run the circuit
result = circuit()
print("Measurement results:", result)
