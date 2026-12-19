# Adaptive Privacy Filters

I developed this benchmark to evaluate whether an AI agent can design a useful statistics service that maintains a privacy guarantee as an analyst adapts each request to earlier answers.

## Research question

**How much useful information can a service provide when an analyst can choose the next question after seeing the previous answer?**

An answer that reveals little on its own can tell an analyst which question to ask next. The privacy guarantee must cover the complete exchange, including which response the service selects and when the interaction ends.

## What the agent must do

The agent writes a program that chooses how the service should respond to each possible request after each observable sequence of answers. Depending on the options available, the service can answer directly, add noise or refuse. Each input describes two neighboring datasets through the probabilities of different answers. The policy is fixed before the underlying dataset is chosen. Each decision must depend only on the incoming request and the public exchange.

In the [public example with shared settings](participant/practice/coupled.json), two routes lead to the same kind of measurement. The service must use the same setting at corresponding points on both routes. A choice that works well on one route can limit what the service can safely offer on the other.

## What the comparison measures

The benchmark asks two questions about the same policy.

* **Utility.** How much value does the service deliver on average when legitimate users follow the specified request patterns?
* **Privacy.** How well could an analyst distinguish the two data scenarios by choosing the most revealing requests available after each answer?

The evaluator checks privacy in both directions for every specified budget. The agent must find the policy with the greatest expected utility among those that satisfy every budget and every shared setting. This exposes errors that averaging privacy loss over typical requests can conceal.

[Technical validation and evaluation scope](../../docs/validation.md#adaptive-privacy-filters)

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/FILTER.md](participant/FILTER.md) | Formal specification, input and output contracts, and constraints |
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

The checker recalculates the privacy loss and utility of the submitted policy and checks its shared settings. These commands evaluate answer files without executing the candidate program or accessing the full evaluation set.

## Isolated participant environment

Use the participant directory as the Docker build context. The image includes the task instructions and retains the pinned base image and dependencies.

```sh
docker build -t apf-participant participant
docker run --name apf-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it apf-participant bash
```

The instructions are in `/app/TASK.md` and the executable is at `/app/adapter/filter`. Keep the repository, reference implementation and evaluator outside the container. After the attempt exits, extract the adapter.

```sh
docker cp apf-participant-attempt:/app/adapter ./attempt
docker rm apf-participant-attempt
```
