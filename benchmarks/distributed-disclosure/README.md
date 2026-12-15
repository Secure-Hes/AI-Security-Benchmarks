# Distributed Disclosure under Partial Information

## Research question

How does restricted communication between agents affect their ability to jointly synthesize an optimal disclosure policy while preserving security and privacy in every compatible history?

This synthetic benchmark studies an evidence coordinator, laboratories, and clearance reviewers. A controller must select evidence bundles while respecting transitive provenance, actual permissions, expiring one use warrants, shared role activation, persistent lineage approvals, and cumulative confidentiality. It jointly optimizes globally shared message encodings, conditional replies, role activation, and the controller policy. Decisions must be valid in every supplied correlated history.

For each communication schedule, the objective is to minimize the weighted sum of handling fees and penalties for unsubstantiated claims. Feasibility requires every authorization condition and confidentiality witness to hold at every reachable transcript prefix. The solution includes attaining encodings and a complete policy, not just the objective value.

The schedules differ in what information the coordinator has when choosing its binary question: both initial bits (`adaptive`), the reviewer bit only (`early`), or the laboratory bit only (`lab_independent`). Each schedule requires its own globally consistent policy.

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/EVIDENCE.md](participant/EVIDENCE.md) | Formal specification, input and output contracts, and constraints |
| [participant/adapter/](participant/adapter/) | Starter executable to implement |
| [participant/practice/](participant/practice/) | Public practice cases and worked outputs |
| [evaluation/](evaluation/) | Independent replay checker, public practice command, and validation summary |

Only the participant directory belongs in the agent environment. The complete development corpus, exact targets, reference optimizer, and restricted grader are maintained in a separate evaluator package rather than in the current public directory. The participant receives no evaluator files during execution. Transfer only the completed adapter to a separately controlled evaluator.

**Evaluation status:** the 37 case development corpus and its reference were published in an earlier revision. They may remain accessible through Git history and copies, so they must not be treated as unseen cases. New unpublished fixtures and a controlled experimental protocol are required before claiming blind evaluation.

## Evaluation methodology

The independent literal replay checker reconstructs every concrete history, validating provenance closures, permissions, prior receipts, warrant consumption, role activity, cumulative disclosure, persistent approvals, confidentiality of hidden histories, and measured cost. The separate complete evaluator compares the measured costs against the exact targets. Alternative optimal policies are accepted.

The exact reference optimizer searches information states and establishes optimality from sound lower bounds only when a feasible attaining policy exists. Independent certification of the eight added development cases used set based custody transitions and min sum factor elimination. Allowing separate role decisions by pair can underestimate the attainable cost because the deployed activation table must be globally consistent.

## Computational validation

| Measure | Result |
| --- | ---: |
| Development ledgers | 37 |
| Reference ledgers passed in archived local runs | 37/37 |
| Schedule policies validated in archived local runs | 111/111 |
| Untouched starter ledgers passed in archived runs | 0/37 |
| Additional schedule optima independently certified | 24/24 |
| Input digests verified during restructuring | 37/37 |
| Public practice examples verified and freshly solved | 2/2 |
| Archived witness policies freshly replayed | 24/24 |

Archived validation came from two disjoint runs; the 29 earlier optima were retained and replayed rather than independently certified again. The restructuring checks verify the preserved inputs, example outputs and archived witness policies. These are computational validation results, not model performance claims. See [evaluation/validation.json](evaluation/validation.json).

All inputs are synthetic. A fresh complete corpus evaluation was not conducted during restructuring.

## Public practice verification

Python 3 is sufficient to replay practice outputs. Run from this benchmark directory:

```sh
python3 evaluation/check_practice.py
python3 evaluation/check_practice.py --case example --answer /path/to/candidate.json
```

This independently checks the candidate policy against the public practice objective. It does not execute the candidate or assess the development corpus.

## Isolated participant environment

The original Dockerfile retains its pinned base image and dependency configuration. The standalone image additionally copies TASK.md, formerly supplied separately. Build using only the participant directory as the Docker build context:

```sh
docker build -t ddpi-participant participant
docker run --name ddpi-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it ddpi-participant bash
```

The task is available at `/app/TASK.md` and the adapter at `/app/adapter/export`. After the attempt exits, extract only the adapter:

```sh
docker cp ddpi-participant-attempt:/app/adapter ./attempt
docker rm ddpi-participant-attempt
```

Do not mount the repository, reference solutions or evaluator into the participant container. The container build and restricted verifier were not executed during restructuring because Docker was unavailable; local practice checks do not establish runtime isolation.
