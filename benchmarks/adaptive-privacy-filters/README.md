# Adaptive Privacy Filters

## Research question

How can an interactive service maximize legitimate utility while guaranteeing exact transcript privacy against an analyst who chooses future requests based on earlier outputs?

The input defines two neighboring statistical worlds, public transcript trees, possible response mechanisms, legitimate request weights, and exact privacy profile budgets. The participant constructs a deterministic response filter before the hidden world is selected. The analyst can adaptively choose any allowed request, but cannot observe the hidden world or mechanism randomness. Several families impose shared mechanism settings across different histories, so locally optimal choices can conflict with a common deployment.

The benchmark uses the directed hockey stick divergence at each supplied alpha (the exponentiated privacy parameter). Exact accounting propagates unnormalized neighboring world probabilities along each prefix, sums outcome contributions, and maximizes separately over adversarial requests and directions. A legitimate request distribution is used for expected utility only. The objective is maximum exact expected reward subject to all robust privacy constraints.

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

