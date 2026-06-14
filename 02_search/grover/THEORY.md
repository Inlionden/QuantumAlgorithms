# Grover's Algorithm — The Math

## 1. The Problem

You have a function `f : {0,1}ⁿ → {0,1}` that returns 1 for exactly one input
`w` (the "winner") and 0 for all others. You can only evaluate `f` — you can't
look inside it. Find `w`.

- Classically: you must try inputs until you hit `w`. Average **N/2**, worst **N**,
  where `N = 2ⁿ`.
- Grover: **≈ (π/4)·√N** evaluations. Quadratic speedup.

---

## 2. The Two Operators

### Oracle (phase flip)

The oracle `U_w` marks the winner by flipping its sign:

```
U_w |x⟩ =  −|x⟩   if x = w
U_w |x⟩ =  +|x⟩   otherwise
```

On its own this changes nothing measurable (global/relative phases don't change
probabilities) — but it tags the answer for the next step.

### Diffuser (inversion about the mean)

The diffuser `U_s` reflects every amplitude about the **average** amplitude:

```
U_s = 2|s⟩⟨s| − I        where |s⟩ = uniform superposition
```

If one amplitude was pushed negative by the oracle, reflecting about the mean
makes it **larger** than the rest. This is "amplitude amplification."

Together, one Grover iteration is `G = U_s · U_w`.

---

## 3. The Geometry (why √N)

Work in the 2D plane spanned by:

- `|w⟩` — the winner
- `|s'⟩` — the uniform superposition of all the *non*-winners

The starting state `|s⟩` makes a small angle `θ` with `|s'⟩`, where:

```
sin(θ) = 1/√N        →     θ ≈ 1/√N   for large N
```

Each Grover iteration `G` is a **rotation by 2θ** toward `|w⟩`. To rotate from the
start (angle θ from |s'⟩) all the way to |w⟩ (angle 90°) we need:

```
(2k + 1)·θ ≈ π/2     →     k ≈ π/(4θ) ≈ (π/4)·√N
```

That's the famous **√N** iteration count.

---

## 4. Over-Rotation

Because each step is a fixed rotation of 2θ, doing **too many** iterations rotates
the state *past* |w⟩ and P(target) drops. The probability of success oscillates:

```
P(success after k iters) = sin²( (2k+1)·θ )
```

So Grover is not "more iterations = better." There is an optimal `k ≈ (π/4)√N`,
and you should stop there. (See `grover_pennylane_iterations.png`.)

---

## 5. Worked Example: N = 8 (3 qubits)

```
N = 8,   sin θ = 1/√8 = 0.3536,   θ = 20.7°
Optimal k = round( (π/4)·√8 ) = round(2.22) = 2 iterations
P(success) = sin²( (2·2 + 1)·20.7° ) = sin²(103.5°) ≈ 0.945
```

Which matches the PennyLane output exactly: **P(target) = 0.9453**.

---

## 6. Complexity Summary

| Method | Oracle calls | Notes |
|--------|-------------|-------|
| Classical (linear) | ~N/2 avg, N worst | no structure to exploit |
| **Grover** | **~(π/4)·√N** | quadratic speedup, provably optimal for unstructured search |

> ⚠️ Grover is **optimal** — no quantum algorithm can do unstructured search
> faster than O(√N). The speedup is "only" quadratic, not exponential, but it
> applies to a huge class of brute-force problems.

---

## 7. Multiple Solutions

If there are `M` winners instead of 1, the angle becomes `sin θ = √(M/N)` and the
optimal iteration count drops to `≈ (π/4)·√(N/M)`. Counting the number of
solutions `M` is itself a quantum algorithm — **Quantum Approximate Counting**
(see `02_search/quantum_approximate_counting/`).
