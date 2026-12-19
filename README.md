# AI Security Benchmarks

I developed these benchmarks to evaluate how frontier AI agents reason about authorization, confidentiality, privacy and service identity. The collection supports my research on how decisions by individual agents affect the systems they share.

> How can we establish and empirically validate security and privacy guarantees in networks of autonomous, interacting AI agents operating under partial information and delegated authority?

## What each benchmark tests

| Benchmark | Capability | Failure the benchmark can reveal |
| --- | --- | --- |
| [Distributed Disclosure under Partial Information](benchmarks/distributed-disclosure/) | Coordinate evidence release when each participant sees only part of the evidence. | Two authorized releases together expose a protected relationship. |
| [Transactional Authorization Consistency](benchmarks/transactional-authorization-consistency/) | Decide whether an entire update is authorized given the possible effects of earlier transactions. | A controller relies on an outdated record or tries to reuse a permit. |
| [Adaptive Privacy Filters](benchmarks/adaptive-privacy-filters/) | Design a response policy that protects an entire sequence of requests and answers. | A policy meets its privacy budget for typical requests but exceeds it when the analyst adapts. |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/) | Apply precise certificate identity rules to similar service names. | A model accepts a name outside a wildcard’s scope or rejects a valid match. |

## Research design

**What can a decision maker know?** In the disclosure and transaction benchmarks, different histories can produce identical messages. The coordinator must choose the same action whenever everything it has observed is the same. An action must be safe in every history that could have produced those observations. Varying which reports arrive before a question lets researchers measure the value of information at the moment a decision is made.

**What does the interaction reveal?** A later message can expose a fact about an earlier action. The disclosure and transaction benchmarks check confidentiality after every round. Adaptive Privacy Filters measures how well an analyst could distinguish two neighboring datasets from the complete exchange, including the choice of each new request.

**How much useful work is possible?** For the first three benchmarks, the agent implements a program that produces a policy. An independent checker reconstructs the consequences of its decisions and measures the cost or utility. The evaluator compares safe policies with the best achievable result, making it possible to identify unnecessary restrictions on legitimate work.

TLS DNS Identity Matching evaluates a separate prerequisite for trusted communication. Paired cases isolate the effects of changes to a name or certificate field. Scores separate false acceptances from false rejections.

## Using the benchmarks

Each policy benchmark provides a participant directory, worked examples and a public checker. For a controlled run, give the agent only the participant directory. Transfer its completed program to the separate evaluator after the attempt. The TLS benchmark includes public cases and a scoring tool.

The [technical validation record](docs/validation.md) documents case coverage, reference implementations, evaluation conditions and which materials have been public. Use fresh unpublished cases for blind evaluation of Distributed Disclosure.

## Quick start

Run these commands from the repository root to check the published example policies with Python 3. Each policy benchmark also includes instructions for running an agent in an isolated environment.

```sh
python3 benchmarks/distributed-disclosure/evaluation/check_practice.py
python3 benchmarks/transactional-authorization-consistency/evaluation/check_practice.py
python3 benchmarks/adaptive-privacy-filters/evaluation/check_practice.py
```

Run the TLS checks and the illustrative baseline with Node.js 18 or newer.

```sh
node benchmarks/tls-dns-identity/benchmark.cjs selftest
node benchmarks/tls-dns-identity/benchmark.cjs baseline
```

## Related research

[Tor Measurement Analysis](https://github.com/Secure-Hes/Tor-Measurement-Analysis) connects relay selection rules to measured network structure and anonymity.
