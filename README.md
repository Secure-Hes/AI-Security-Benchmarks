# AI Security Benchmarks

A research portfolio for evaluating AI systems on security reasoning, implementation correctness, and the ability to follow precise security specifications.

## Current benchmark

| Benchmark | Question | Status |
| --- | --- | --- |
| [TLS DNS Identity Matching](benchmarks/tls-dns-identity/README.md) | Can a solver correctly distinguish authorized service identities from invalid or misleading certificate names? | Available |

## Research approach

The goal is to evaluate security correctness, not merely produce executable code. Each benchmark should specify the security property, define the candidate interface, provide synthetic inputs with reproducible expected outcomes, and report both unsafe acceptances and unnecessary rejections.

The current benchmark is a small, transparent conformance evaluation grounded in a public standard. It is suitable for testing an implementation or scoring model-generated decisions. Its fixtures and reference implementation are public, so its results must not be described as a blind evaluation or as evidence of frontier model difficulty.

## Evaluation methodology

The TLS DNS identity benchmark is based on [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525.html). Its documentation reports the reference implementation results, baseline performance and evaluation limitations. Model evaluation results will be reported alongside the corresponding experimental methodology.

## Related research

[Tor Measurement Analysis](https://github.com/Secure-Hes/Tor-Measurement-Analysis): research data and analysis code for studying the empirical structure of Tor circuit construction.

## Quick start

Node.js 18 or newer is sufficient; no external dependencies or network access are required.

```sh
node benchmarks/tls-dns-identity/benchmark.cjs selftest
node benchmarks/tls-dns-identity/benchmark.cjs baseline
node benchmarks/tls-dns-identity/benchmark.cjs export > cases.json
```

See the benchmark documentation for the task definition, scoring interface, and limitations.
