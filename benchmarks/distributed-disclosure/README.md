# Distributed Disclosure under Partial Information

**Constrained communication, stateful authorization, and historical confidentiality**

## Research question

How does restricted communication between agents affect their ability to jointly synthesize an optimal disclosure policy while preserving security and privacy in every compatible history?

This synthetic benchmark studies an evidence coordinator, laboratories, and clearance reviewers. A controller must select evidence bundles while respecting transitive provenance, actual permissions, expiring one-use warrants, shared role activation, persistent lineage approvals, and cumulative confidentiality. It jointly optimizes globally shared message encodings, conditional replies, role activation, and the controller policy. Decisions must be valid in every supplied correlated history. No real evidence or personal information is included.

## Formal objective

For each communication schedule, minimize the sum over histories and rounds of the history weight multiplied by the handling fee plus penalties for unsubstantiated claims. Feasibility requires all authorization conditions and confidentiality witnesses to hold at every reachable transcript prefix. The solution includes attaining encodings and a complete policy, not just the objective value.

The schedules differ in what the coordinator knows when choosing its binary question: both initial bits (`adaptive`), reviewer bit only (`early`), or laboratory bit only (`lab_independent`). A question determines the two-bit laboratory reply. Each schedule has a separate global policy. The full rules, schemas and bounds are in [SPECIFICATION.md](SPECIFICATION.md).

## Reproduction

Python 3.13 and NumPy 2.3.5 were available in the preparation environment. Install NumPy with `python -m pip install -r requirements.txt`.

```sh
python run.py verify
python run.py export --directory inputs
python run.py reference --case receipt-signal
python run.py reference --all --timeout 600
```

The first command verifies all regenerated input digests, replays the two practice examples and all eight archived new-case witnesses against the literal checker, and checks the preserved source manifest. The fourth command runs the original reference on every case; it can be computationally expensive. Use `python run.py score --case CASE --answer OUTPUT.json` to check a candidate output. Public optima and witnesses are available for reproducibility, so this is not a sealed model evaluation. To certify the eight new-case optima independently, run `python evaluation/independent_receipts.py` (may be computationally expensive).

## Original validation results (December 11, 2026)

| Measure | Result |
| --- | ---: |
| Original ledgers retained | 29 |
| New ledgers | 8 |
| Reference ledgers passed in archived local runs | 37/37 |
| Schedule policies validated in archived local runs | 111/111 |
| Untouched starter ledgers passed | 0/37 |
| New schedule optima independently certified | 24/24 |
| Maximum measured reference time per case | 182.4432 s |

The original reference uses exact search over information states and sound lower bounds, accepting a bound as an optimum only when an attaining feasible policy is found. An independent literal replay checker reconstructs every history; the independent new-case certification uses set-based custody transitions and min-sum factor elimination. The archived validation was split into two disjoint runs, not a single fresh run of the final archive. The 29 earlier optima were retained and replayed, not independently recertified from scratch in the final revision. The recorded validation results and newly generated local checks are distinguished in `results/`.

### Evidence of coupled reasoning

| Workload | Exact optimum | Relaxation allowing independent pair role decisions |
| --- | ---: | ---: |
| Shared custody 0 | 16026 | 15863 |
| Shared custody 1 | 16574 | 16476 |
| Shared custody 2 | 17310 | 17123 |
| Crossed custody | 9446 | 9361 |

The relaxation underestimates the attainable cost because activation decisions must be globally consistent. In the crossed case, fixing a common first export and granting perfect knowledge of future continuations yields a lower bound of 10467, greater than the exact optimum 9446. These are synthetic optimization results, not model performance claims. The original report also records controlled changes to receipt signals, historical confidentiality, and prior-receipt requirements that change the exact optimum. See `results/original_validation.json`.

## Research scope and limitations

All 37 cases are public development fixtures. No new model solve rate is claimed, and no claim is made about real-world agent risk without empirical model experiments. The portable wrapper does not reproduce the original restricted runtime isolation or resource enforcement; use trusted code locally, or a separately configured sandbox for untrusted candidate programs. The reference, generator, manifest, independent replay checker and examples are retained without changes. Only the execution section of the specification, standalone wrapper, research documentation and path references in the optional independent certification script have been adapted.
