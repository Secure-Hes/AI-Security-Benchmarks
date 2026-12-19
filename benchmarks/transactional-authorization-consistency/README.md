# Transactional Authorization Consistency

I developed this benchmark to evaluate whether an AI agent can reason about delegated authority when the effects of earlier transactions are only partly visible.

## Research question

**When can a coordinator safely commit an entire update if it cannot see the current records or which permits have already been used?**

A request can arrive with the right approval and an outdated copy of a record. It can also depend on a permit that a previous transaction consumed. The coordinator receives limited reports from the part of the service that holds the records, called a shard, and from the authority responsible for approval. Two sequences of events can produce the same reports while leaving different permissions or record versions in effect.

## What the agent must do

The agent writes a program that determines what each party reports, which question the coordinator asks the shard and when to commit or defer work. If the coordinator cannot distinguish two histories, its decision must be valid in both. A commit applies all writes together. The resulting state must satisfy the authorization rules, including dependencies between records.

In the [public transaction example](participant/practice/example.json), activation requires a reservation. The same reservation can consume different permits in different histories. A policy must account for the effect of a reservation on later requests while keeping the protected permit history confidential.

## What the comparison measures

Three schedules vary whether the coordinator sees both reports, only the authority’s report or only the service shard’s report before choosing its question. All three provide both reports before the commit decision. This comparison measures when earlier information helps the coordinator perform more authorized work at lower cost.

The evaluator checks each proposed commit against the actual record versions, permissions, remaining permits and prior approvals in every compatible history. It also measures handling fees and penalties for unfinished work. A successful policy preserves all security conditions and reaches the minimum weighted cost for each schedule.

[Technical validation and evaluation scope](../../docs/validation.md#transactional-authorization-consistency)

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/TRANSACTIONS.md](participant/TRANSACTIONS.md) | Formal specification, input and output contracts, and constraints |
| [participant/adapter/](participant/adapter/) | Starter adapter to implement |
| [participant/practice/](participant/practice/) | Public development examples and worked outputs |
| [evaluation/](evaluation/) | Public practice checker and validation record |

Give the agent only the participant directory. Run it offline and transfer only the completed adapter to the separate evaluator. The reserved inputs, reference implementation, target values and full grader are maintained separately. The public examples are for practice.

## Public practice verification

Run the first command from this benchmark directory with Python 3 to replay the published answers. The second command checks your own answer for the example case.

```sh
python3 evaluation/check_practice.py
python3 evaluation/check_practice.py --case example --answer /path/to/candidate.json
```

The checker replays the submitted policy and verifies that it meets the public objective. These commands evaluate answer files without executing the candidate program or accessing the full evaluation set.

## Isolated participant environment

Use the participant directory as the Docker build context. The image includes the task instructions and retains the pinned base image and dependencies.

```sh
docker build -t tac-participant participant
docker run --name tac-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it tac-participant bash
```

The instructions are in `/app/TASK.md` and the executable is at `/app/adapter/commit`. Keep the repository, reference implementation and evaluator outside the container. After the attempt exits, extract the adapter.

```sh
docker cp tac-participant-attempt:/app/adapter ./attempt
docker rm tac-participant-attempt
```
