# AI Security Benchmarks

A research collection investigating security reasoning, constrained communication, privacy guarantees and exact computational evaluation of security policies.

## Research benchmarks

| Benchmark | Research question | Evidence |
| --- | --- | --- |
| [Distributed Disclosure under Partial Information](benchmarks/distributed-disclosure/) | How do communication constraints and global role decisions affect optimal, confidential evidence release across correlated histories? | 37 synthetic ledgers, three communication schedules, exact reference search, independent replay, 24 independently certified new schedule optima |
| [Transactional Authorization Consistency](benchmarks/transactional-authorization-consistency/) | How do limited communication and hidden transaction histories affect globally optimal atomic authorization decisions? | 32 held out ledgers across 96 schedule evaluations; public practice and independent checker |
| [Adaptive Privacy Filters](benchmarks/adaptive-privacy-filters/) | Can a response policy maximize legitimate utility while respecting exact worst case privacy under adaptive requests and shared mechanism settings? | 47 held out inputs; three public practice cases and exact rational checker |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/) | Can a solver distinguish valid service identities from malformed or misleading certificate names? | 184 synthetic conformance cases |

## Flagship benchmark: Distributed Disclosure under Partial Information

The benchmark jointly synthesizes shared message encodings, conditional feedback, role activation and a policy over partially observed histories. It requires evidence provenance, authorization, persistent approvals and confidentiality to hold at every reachable observation prefix while minimizing the exact weighted cost. The reference and independently implemented checker are included, as are the deterministic case generator, examples and reproducible validation artifacts.

The archived local validation records 37 of 37 reference ledgers passed and 111 of 111 schedule policies validated. Fresh verification checks all 37 input hashes, replays the eight new-case witnesses (24 schedules), and reruns four control cases (12 schedules). These are reference and policy validation results, not frontier model performance results.

## Research approach

Each benchmark defines its security property, candidate interface, evaluation cases, and evaluation methodology.

Transactional Authorization Consistency and Adaptive Privacy Filters provide original participant environments and independent public practice checkers. Their held out cases, exact targets, reference solutions and complete grading environments are retained separately for controlled evaluation. Agents receive only the participant environment; the evaluator receives the candidate adapter after the attempt. Public examples are not blind tests.

Distributed Disclosure under Partial Information and TLS DNS Identity Matching provide public research and conformance fixtures for reproducibility. Since their evaluation material is public, they are not sealed tests. Experimental model results must be reported with their methodology.

## Quick start

For Distributed Disclosure under Partial Information, use Python and NumPy:

```sh
cd benchmarks/distributed-disclosure
python -m pip install -r requirements.txt
python run.py verify
python run.py reference --case receipt-signal
```

For the isolated participant benchmarks, follow each benchmark's container instructions or replay its public examples from the repository root:

```sh
python3 benchmarks/transactional-authorization-consistency/evaluation/check_practice.py
python3 benchmarks/adaptive-privacy-filters/evaluation/check_practice.py
```

For the TLS conformance benchmark, use Node.js 18 or newer from the repository root:

```sh
node benchmarks/tls-dns-identity/benchmark.cjs selftest
node benchmarks/tls-dns-identity/benchmark.cjs baseline
```

## Related research

[Tor Measurement Analysis](https://github.com/Secure-Hes/Tor-Measurement-Analysis): empirical network science and privacy research.
