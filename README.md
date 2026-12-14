# AI Security Benchmarks

A research collection investigating security reasoning, constrained communication, privacy guarantees and exact computational evaluation of security policies.

## Research benchmarks

| Benchmark | Research question | Evidence |
| --- | --- | --- |
| [Distributed Disclosure under Partial Information](benchmarks/distributed-disclosure/) | How do communication constraints and global role decisions affect optimal, confidential evidence release across correlated histories? | 37 synthetic ledgers, three communication schedules, exact reference search, independent replay, 24 independently certified new schedule optima |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/) | Can a solver distinguish valid service identities from malformed or misleading certificate names? | 184 synthetic conformance cases |

## Flagship benchmark: Distributed Disclosure under Partial Information

The benchmark jointly synthesizes shared message encodings, conditional feedback, role activation and a policy over partially observed histories. It requires evidence provenance, authorization, persistent approvals and confidentiality to hold at every reachable observation prefix while minimizing the exact weighted cost. The reference and independently implemented checker are included, as are the deterministic case generator, examples and reproducible validation artifacts.

The archived local validation records 37 of 37 reference ledgers passed and 111 of 111 schedule policies validated. Fresh verification checks all 37 input hashes, replays the eight new-case witnesses (24 schedules), and reruns four control cases (12 schedules). These are reference and policy validation results, not frontier model performance results.

## Research approach

Each benchmark defines its security property, candidate interface, deterministic evaluation cases, reference implementation and evaluation methodology. Public fixtures and reference solutions support reproducibility; model evaluation on these fixtures is not a sealed test. Experimental model results must be reported with their methodology.

## Quick start

For Distributed Disclosure under Partial Information, use Python and NumPy:

```sh
cd benchmarks/distributed-disclosure
python -m pip install -r requirements.txt
python run.py verify
python run.py reference --case receipt-signal
```

For the TLS conformance benchmark, use Node.js 18 or newer from the repository root:

```sh
node benchmarks/tls-dns-identity/benchmark.cjs selftest
node benchmarks/tls-dns-identity/benchmark.cjs baseline
```

## Related research

[Tor Measurement Analysis](https://github.com/Secure-Hes/Tor-Measurement-Analysis): empirical network science and privacy research.
