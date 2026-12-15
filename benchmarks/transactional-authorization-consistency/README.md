# Transactional Authorization Consistency

## Research question

How can a distributed authorization controller minimize service cost when its observations, permissions, and history are incomplete, without ever committing an unauthorized transaction?

Each synthetic ledger describes correlated private histories, versioned records, transactional read and write sets, hidden one use permits, and persistent authorization constraints. The participant must jointly optimize global message encodings, conditional feedback, role activation, and an attaining transaction policy across three communication schedules. The coordinator may choose an action only when it is valid for every compatible history. Atomic promotion, actual generation matching, confidentiality of incident labels and permit states, and lineage commitments are enforced at every relevant transition.

The optimization target is the exact minimum history weighted sum of handling fees and deferred service costs. The three schedules change what information is available when the coordinator asks a binary question. This distinguishes feasible policies from globally optimal ones, and tests the relationship between information availability and authorization guarantees.

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/TRANSACTIONS.md](participant/TRANSACTIONS.md) | Formal specification, input and output contracts, and constraints |
| [participant/adapter/](participant/adapter/) | Starter adapter to implement |
| [participant/practice/](participant/practice/) | Public development examples and worked outputs |
| [evaluation/](evaluation/) | Independent replay checker, public practice command, and validation record |

The held out corpus, expected optima, reference implementation, and full grading infrastructure are retained separately. They are not part of the participant environment or this public release. For a model evaluation, give the agent only the participant environment, with network access disabled and without mounting this repository or evaluator. Transfer only the completed adapter to the separately controlled evaluator. Public practice examples are for development, not blind scores.

## Evaluation methodology

The independent literal replay checker reconstructs each compatible history from the proposed policy, rather than trusting its claimed cost. It checks actual read generations, permission sets, atomic writes, conditional invariants, permit consumption, role activity, persistent approvals, and full transcript confidentiality. The private evaluator compares each measured schedule cost against its frozen target. All safe optimal policies are accepted, including alternative encodings and policies with the same optimum.

The benchmark contains 32 held out synthetic inputs across 96 schedule evaluations. Locally regenerated inputs matched every frozen input digest. The 1 public practice example was replayed against the unchanged checker, and the reference optimizer independently produced accepted outputs for all 1. The exact public practice objectives and a digest commitment to the held out manifest are recorded in [evaluation/validation.json](evaluation/validation.json).

No fresh complete evaluation of the held out set was performed for this public release. No frontier model capability claim is made. The examples and all evaluation inputs are synthetic.

## Public practice verification

Python 3 is sufficient for replay verification. From this benchmark directory:

```sh
python3 evaluation/check_practice.py
python3 evaluation/check_practice.py --case example --answer /path/to/candidate.json
```

This checks a candidate against the public example's objective and independently verifies its policy. It does not execute the candidate or assess the held out set.

## Isolated participant environment

The participant Dockerfile uses the original pinned base image and dependency configuration. The standalone image additionally copies TASK.md, which was previously supplied separately. Build with the participant directory as the build context:

```sh
docker build -t tac-participant participant
docker run --name tac-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it tac-participant bash
```

The task is available at `/app/TASK.md` and the adapter is at `/app/adapter/commit`. After the attempt exits, extract just the adapter:

```sh
docker cp tac-participant-attempt:/app/adapter ./attempt
docker rm tac-participant-attempt
```

The container build and restricted verifier were not run in the publication preparation environment; Docker was not installed. The fresh local practice checks do not reproduce that isolation or its resource limits. Never treat the public practice examples as unseen cases.

