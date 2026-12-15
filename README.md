# AI Security Benchmarks

A research collection investigating security reasoning, constrained communication, privacy guarantees and exact computational evaluation of security policies.

## Research benchmarks

| Benchmark | Research question | Evidence |
| --- | --- | --- |
| [Distributed Disclosure under Partial Information](benchmarks/distributed-disclosure/) | How do communication constraints and global role decisions affect optimal, confidential evidence release across correlated histories? | 37 development ledgers, 111 schedule policies, 24 independently certified additional schedule optima |
| [Transactional Authorization Consistency](benchmarks/transactional-authorization-consistency/) | How do limited communication and hidden transaction histories affect globally optimal atomic authorization decisions? | 32 held out ledgers across 96 schedule evaluations; public practice and independent checker |
| [Adaptive Privacy Filters](benchmarks/adaptive-privacy-filters/) | Can a response policy maximize legitimate utility while respecting exact worst case privacy under adaptive requests and shared mechanism settings? | 47 held out inputs; three public practice cases and exact rational checker |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/) | Can a solver distinguish valid service identities from malformed or misleading certificate names? | 184 synthetic conformance cases |

## Flagship benchmark: Distributed Disclosure under Partial Information

The benchmark jointly synthesizes shared message encodings, conditional feedback, role activation and a policy over partially observed histories. It requires evidence provenance, authorization, persistent approvals and confidentiality to hold at every reachable observation prefix while minimizing the exact weighted cost. The public participant environment, independent practice checker and validation summary are included. The complete development corpus, exact targets, reference optimizer and grading infrastructure are maintained in a separate evaluator package.

The archived local validation records 37 of 37 reference ledgers passed and 111 of 111 schedule policies validated. Restructuring verified all 37 input hashes, replayed the eight archived witness policies (24 schedules), and freshly solved both public practice examples. These are reference and policy validation results, not frontier model performance results.

## Research approach

Each benchmark defines its security property, candidate interface, evaluation cases, and evaluation methodology.

Distributed Disclosure under Partial Information, Transactional Authorization Consistency and Adaptive Privacy Filters provide dedicated participant environments and independent public practice checkers. Their complete evaluator packages are maintained separately from the current public participant directories. Agents receive only the participant environment; the evaluator receives the candidate adapter after the attempt. Public examples are not blind tests.

The DDPI development corpus and reference were previously published, so those cases are not suitable for unseen evaluation. New unpublished cases are required for a blind test. TLS DNS Identity Matching remains a public conformance and reproducibility benchmark. Experimental model results must be reported with their methodology.

## Quick start

For the isolated participant benchmarks, follow each benchmark's container instructions or replay its public examples from the repository root:

```sh
python3 benchmarks/distributed-disclosure/evaluation/check_practice.py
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
