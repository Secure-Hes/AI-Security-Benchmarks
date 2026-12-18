# Transactional Authorization Consistency

## Research question

How can a distributed authorization controller decide whether a transaction is safe to commit when it cannot fully observe the permissions, approvals and record versions on which the transaction depends?

## Why this matters

Agents can be delegated authority to change shared records, but an approval alone does not establish that a transaction is safe. The relevant permission may no longer be valid, the records may have changed, or another required approval may be missing. A system must establish that the whole transaction is authorized and consistent before committing it. Otherwise, independently reasonable actions can violate the security guarantees of the shared system.

## What the benchmark measures

Each synthetic ledger represents a set of possible private histories containing versioned records, transaction reads and writes, permits that can be used once, and persistent authorization requirements. The coordinator receives limited messages rather than direct access to the complete history. The participant designs a joint communication, role activation and transaction policy across three schedules that differ in the information available before the coordinator asks a question.

A transaction may be committed only if it is valid in every compatible history. The evaluator checks actual permissions, matching record versions, atomic updates, protected incident and permit information, and commitments from prior approvals.

Success means preserving all these security conditions while attaining the exact minimum weighted cost of handling transactions and deferring service. The benchmark distinguishes policies that are merely safe from policies that are also optimal under the communication constraints.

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

