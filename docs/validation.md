# Computational validation

[Benchmark overview](../README.md) · [Distributed Disclosure](#distributed-disclosure-under-partial-information) · [Transactional Authorization](#transactional-authorization-consistency) · [Adaptive Privacy Filters](#adaptive-privacy-filters) · [TLS identity matching](#tls-dns-identity-matching)

This record identifies which programs produced the reported results and what was checked for the public release. A successful reference run demonstrates that the target can be reached. A replay checker independently verifies the behavior and objective of a submitted policy. A model evaluation additionally requires a record of the model, benchmark version, tools, resource limits, attempts and outcomes.

## Distributed Disclosure under Partial Information

[Benchmark](../benchmarks/distributed-disclosure/) · [Formal specification](../benchmarks/distributed-disclosure/participant/EVIDENCE.md) · [Validation data](../benchmarks/distributed-disclosure/evaluation/validation.json)

### Method

The checker replays each complete history and reconstructs every released fragment, including all prerequisites. It checks permissions, prior receipts, warrant consumption, active roles, persistent approvals and cumulative disclosures. After each round it verifies that the transcript still admits the alternatives required to keep protected labels, warrants and receipt tags confidential. It recomputes the weighted cost and compares it with the target for each schedule. Any valid policy attaining that cost is accepted.

The reference optimizer searches the states consistent with the available information. It establishes an optimum by pairing a lower bound with a feasible policy that achieves it. For the eight additional cases, an independent implementation used sets to track custody and minimum sum factor elimination to verify the optima. Each observer must choose the same role whenever its local inputs agree. Allowing independent choices for separate pairs can give an unattainable lower cost.

### Recorded results

| Measure | Result |
| --- | ---: |
| Development ledgers | 37 |
| Ledgers passed by the reference solver in archived local runs | 37/37 |
| Schedule policies validated in archived local runs | 111/111 |
| Ledgers passed by the unmodified starter in archived runs | 0/37 |
| Schedule optima independently certified for the eight added cases | 24/24 |
| Input digests verified during restructuring | 37/37 |
| Public practice examples replayed and solved during restructuring | 2/2 |
| Archived schedule policies replayed during restructuring | 24/24 |

Two disjoint local runs covered the 37 ledgers across three schedules. The original 29 ledgers retained their earlier targets, and their policies were replayed. Independent certification covered the eight added ledgers and all three schedules for each. During restructuring, the reference solver ran on both public practice inputs. The full corpus was not rerun at that time.

**Evaluation scope.** An earlier revision published the development corpus and reference implementation. Copies may remain accessible through Git history. Use fresh unpublished inputs and a controlled protocol for a blind evaluation. The current public participant directory excludes the full corpus, target costs, reference optimizer and restricted grader.

## Transactional Authorization Consistency

[Benchmark](../benchmarks/transactional-authorization-consistency/) · [Formal specification](../benchmarks/transactional-authorization-consistency/participant/TRANSACTIONS.md) · [Validation data](../benchmarks/transactional-authorization-consistency/evaluation/validation.json)

### Method

The checker replays every compatible history. For each transaction it verifies read and write permissions, actual record generations, permit consumption and persistent role approvals. It applies writes atomically and checks the resulting state against all authorization invariants. The transcript must also preserve confidentiality of protected incident labels and permit histories after each round, including deferrals. The complete evaluator accepts any valid policy whose independently measured cost matches the target on each schedule.

### Recorded results

| Measure | Result |
| --- | ---: |
| Synthetic ledgers reserved for evaluation | 32 |
| Schedule evaluations across three schedules | 96 |
| Regenerated inputs matching recorded digests | 32/32 |
| Public practice answers replayed successfully | 1/1 |
| Public practice inputs solved by the reference optimizer | 1/1 |

The validation data records the practice objectives and the digest of the reserved input manifest. Release preparation verified the inputs and the practice example. It did not include a fresh evaluation of all 32 ledgers.

## Adaptive Privacy Filters

[Benchmark](../benchmarks/adaptive-privacy-filters/) · [Formal specification](../benchmarks/adaptive-privacy-filters/participant/FILTER.md) · [Validation data](../benchmarks/adaptive-privacy-filters/evaluation/validation.json)

### Method

The verifier reconstructs the reachable transcript tree, including branches with zero probability, and checks that every required shared setting agrees. It uses exact rational arithmetic to track the probability of each observable sequence under two neighboring data scenarios. For each supplied value of α, it computes the maximum directed hockey stick divergence in each direction over all permitted adaptive request strategies.

At each step, the analyst chooses a request and the response mechanism determines the distribution of outcomes. The verifier accounts for every outcome and allows subsequent requests to depend on it. This preserves the probability of reaching each branch. The legitimate request weights enter the expected utility calculation only. The complete evaluator accepts every policy satisfying all constraints and attaining the maximum expected utility.

### Recorded results

| Measure | Result |
| --- | ---: |
| Synthetic inputs reserved for evaluation | 47 |
| Regenerated inputs matching recorded digests | 47/47 |
| Public practice answers replayed successfully | 3/3 |
| Public practice inputs solved by the reference optimizer | 3/3 |
| Inputs passed by a separately archived candidate | 47/47 |

The validation data records the public objectives, the digest of the reserved input manifest and the SHA256 digest of the archived candidate. The archive identifies the submitted program. Its model identity and experimental conditions remain unspecified. Release preparation did not repeat the complete evaluation.

## TLS DNS Identity Matching

[Benchmark and matching rules](../benchmarks/tls-dns-identity/) · [Case generator and scoring code](../benchmarks/tls-dns-identity/benchmark.cjs)

### Method

The generator assigns expected decisions by construction across 23 categories of synthetic names. A separate reference implementation computes the decisions. The internal tests check agreement, unique case identifiers, removal of expected answers from the exported cases, rejection of malformed submissions and detection of unsafe matches in a deliberately permissive baseline.

### Recorded results

| Implementation | Correct decisions | False acceptances | False rejections |
| --- | ---: | ---: | ---: |
| Reference matcher | 184/184 | 0 | 0 |
| Illustrative permissive baseline | 128/184 | 56 | 0 |

The initial validation used a JavaScript evaluation runtime and left the Node.js command line wrapper untested in that run. The baseline is a simplified matching algorithm. The cases, category names and answers are public, so these figures describe conformance to the specified DNS matching rules on this set. They do not establish how a production TLS implementation or a frontier model performs.

## Evaluation environments

For Distributed Disclosure, Transactional Authorization and Adaptive Privacy Filters, give the agent only the participant environment. Keep network access disabled and transfer only the completed adapter to the separately controlled evaluator. The public checkers replay example answers. Full evaluation uses separate case inputs and exact targets.

Docker was unavailable during the original publication checks. Those checks did not exercise the container build, the restricted verifier or the runtime limits. The public practice cases are for development. When reporting a model run, distinguish prior exposure to those examples from performance on genuinely unseen inputs.
