# Distributed Disclosure under Partial Information

## Research question

How can participants with incomplete information jointly decide what evidence may be released while guaranteeing authorization and confidentiality, and how does the communication schedule affect the cost of a safe decision?

## Why this matters

In a distributed system, the participant deciding whether to release evidence may not know all the facts that determine whether release is permitted. Other participants may hold those facts, but sharing them in full could itself violate confidentiality. A correct decision therefore depends on both the information exchanged and the policy used to interpret that information. This is directly relevant to AI agents that communicate and act under delegated responsibilities.

## What the benchmark measures

The synthetic system consists of an evidence coordinator, laboratories and clearance reviewers. The coordinator must choose evidence bundles using limited messages from the other participants. A valid policy must respect the origin of evidence, actual permissions, expiring warrants that can be used once, shared role activation, persistent approvals and cumulative confidentiality. It must satisfy these requirements in every hidden history compatible with the messages received, rather than only in the history that appears most likely.

The participant designs a joint policy for communication, conditional replies, role activation and evidence release. Each of three communication schedules gives the coordinator different information before it asks a question: both initial bits (`adaptive`), only the reviewer bit (`early`), or only the laboratory bit (`lab_independent`).

Success requires a complete policy and the exact minimum weighted cost of handling evidence and leaving claims unsubstantiated, not simply a proposed objective value. Authorization and confidentiality are checked throughout the interaction. Comparing the three schedules isolates the influence of information availability on the cost of secure coordination.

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
