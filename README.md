# AI Security Benchmarks

This collection investigates a central research question:

> How can we establish and empirically validate security and privacy guarantees in networks of autonomous, interacting AI agents operating under partial information and delegated authority?

The benchmarks use controlled, synthetic security scenarios to study how agents reason about authorization, confidentiality and privacy when information is distributed across participants or revealed through interaction. They isolate specific security properties so that candidate policies can be checked against formal requirements and exact computational objectives. They are building blocks for studying interacting AI agents, rather than claims about the behavior of deployed agent networks.

## Research benchmarks

| Benchmark | Problem being studied | What success means |
| --- | --- | --- |
| [Distributed Disclosure under Partial Information](benchmarks/distributed-disclosure/) | A coordinator must decide what evidence can be released when different participants hold incomplete, confidential records. | Release evidence only when authorized in every compatible history, preserve confidentiality, and attain minimum disclosure and withholding cost. |
| [Transactional Authorization Consistency](benchmarks/transactional-authorization-consistency/) | An agent must decide whether a transaction can be safely committed when approvals, permissions and record versions are distributed across participants. | Preserve authorization and data consistency in every compatible history while attaining minimum service cost. |
| [Adaptive Privacy Filters](benchmarks/adaptive-privacy-filters/) | A service must answer useful analytical requests without revealing protected information to an analyst who adapts requests based on earlier responses. | Maximize legitimate utility while satisfying the exact privacy budgets for all permitted request strategies. |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/) | A system must determine whether a certificate's DNS identity matches the service it intends to contact. | Correctly accept valid matches and reject invalid matches in 184 synthetic conformance cases. |

## Flagship benchmark: Distributed Disclosure under Partial Information

This benchmark examines the security of a collective decision when no individual participant has the full picture. An evidence coordinator receives limited information from laboratories and clearance reviewers. The challenge is to design communication and decision policies that permit useful evidence releases without violating authorization or confidentiality in any history consistent with the information received. Three communication schedules expose how the timing and availability of information affect the minimum attainable cost.

The public participant environment, independent practice checker and validation summary are included. The complete development corpus, exact targets, reference optimizer and grading infrastructure are maintained in a separate evaluator package.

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
