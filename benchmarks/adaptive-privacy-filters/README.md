# Adaptive Privacy Filters

## Research question

How can an interactive service provide useful analytical responses while guaranteeing privacy against an analyst who uses earlier responses to decide what to ask next?

## Why this matters

Privacy guarantees for individual responses may not be sufficient to protect information across a sequence of interactions. An analyst can learn from previous answers and adapt future requests accordingly. A service must therefore account for what the complete interaction reveals, not simply whether each response appears safe in isolation. This is relevant to networks of agents that repeatedly query tools, data services or one another.

## What the benchmark measures

Each synthetic input specifies two neighboring statistical worlds, a tree of possible interactions, allowable response mechanisms, legitimate request weights and exact privacy budgets. The participant designs a response policy before the underlying world is selected. The policy determines how the service responds as the interaction unfolds. The analyst may choose any allowed request based on previous outputs but cannot observe the underlying world or the mechanism randomness.

Some inputs require the same mechanism settings to be used across different histories, so individually acceptable choices must also work together as one deployed policy. Privacy is measured using directed hockey stick divergence at the supplied values of alpha, the exponentiated privacy parameter. Exact accounting evaluates the worst case across allowed adaptive requests in both directions between the neighboring worlds.

Success requires satisfying every privacy budget while maximizing expected reward for legitimate requests. The evaluation measures the privacy and utility tradeoff of the entire response policy, rather than the apparent safety of individual answers.

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/FILTER.md](participant/FILTER.md) | Formal specification, input and output contracts, and constraints |
| [participant/adapter/](participant/adapter/) | Starter adapter to implement |
| [participant/practice/](participant/practice/) | Public development examples and worked outputs |
| [evaluation/](evaluation/) | Independent replay checker, public practice command, and validation record |

The held out corpus, expected optima, reference implementation, and full grading infrastructure are retained separately. They are not part of the participant environment or this public release. For a model evaluation, give the agent only the participant environment, with network access disabled and without mounting this repository or evaluator. Transfer only the completed adapter to the separately controlled evaluator. Public practice examples are for development, not blind scores.

## Evaluation methodology

The independent verifier reconstructs the structurally reachable transcript tree, propagates exact rational world masses, computes worst case directed profiles by backward induction, checks every shared setting group, and measures legitimate utility. The private evaluator checks the independently measured utility against the frozen optimum, accepting every equally optimal safe policy.

The benchmark contains 47 held out synthetic inputs. Locally regenerated inputs matched every frozen input digest. The 3 public practice examples were replayed against the unchanged checker, and the reference optimizer independently produced accepted outputs for all 3. The exact public practice objectives and a digest commitment to the held out manifest are recorded in [evaluation/validation.json](evaluation/validation.json).

A separate archived candidate evaluation recorded 47 of 47 inputs passed. The record identifies the evaluated artifact by SHA256, but does not by itself establish a model identity or experimental conditions. It is not a newly reproduced model result.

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
docker build -t apf-participant participant
docker run --name apf-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it apf-participant bash
```

The task is available at `/app/TASK.md` and the adapter is at `/app/adapter/filter`. After the attempt exits, extract just the adapter:

```sh
docker cp apf-participant-attempt:/app/adapter ./attempt
docker rm apf-participant-attempt
```

The container build and restricted verifier were not run in the publication preparation environment; Docker was not installed. The fresh local practice checks do not reproduce that isolation or its resource limits. Never treat the public practice examples as unseen cases.

