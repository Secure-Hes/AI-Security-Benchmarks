# Distributed Disclosure under Partial Information

I developed DDPI to evaluate whether frontier AI agents can reason about authorization and confidentiality when several participants hold different parts of the information needed to make a decision.

## Research question

**When does receiving a report earlier let a coordinator meet an evidence request at lower cost without compromising confidentiality?**

An incident coordinator must decide which evidence to release based on limited reports from a laboratory and a clearance reviewer. A timeline and a device record may each be authorized for release. If recipients combine them, they may learn a protected fact about which device was present at an event. The coordinator must account for what earlier releases have already revealed.

## What the agent must do

The agent writes a program that chooses what each participant communicates, which question the coordinator asks the laboratory and when to release or withhold evidence. The program can examine the possible histories while designing the policy. During an interaction, the coordinator can use only the messages and actions it has observed. If two histories look identical, the policy must choose one action that is safe in both.

The [public receipt example](participant/practice/receipt.json) illustrates why the order of decisions matters. Releasing a cover document creates the receipt needed to release its appendix later. That receipt can also affect what an officer reports. The policy must therefore anticipate how its own actions change both the evidence available later and the information it will receive. When approvals are required, an officer who endorsed a release in one role cannot later approve evidence from the same chain of custody in the opposite role.

## What the comparison measures

The coordinator asks one binary question per round. Each schedule changes which initial reports it sees before asking.

| Schedule | Reports available before the question |
| --- | --- |
| `adaptive` | Both the laboratory and the clearance reviewer |
| `early` | The clearance reviewer only |
| `lab_independent` | The laboratory only |

All three schedules provide both initial reports before the release decision. Comparing the minimum costs on the same input isolates the value of **knowing a report early enough to choose a different question**.

A successful policy preserves permissions, evidence provenance and confidentiality in every possible history. It also achieves the lowest weighted sum of handling fees and penalties for claims left unsupported. This makes unnecessary withholding measurable.

[Technical validation and evaluation scope](../../docs/validation.md#distributed-disclosure-under-partial-information)

## Benchmark organization

| Component | Purpose |
| --- | --- |
| [participant/TASK.md](participant/TASK.md) | Agent task and executable interface |
| [participant/EVIDENCE.md](participant/EVIDENCE.md) | Formal specification, input and output contracts, and constraints |
| [participant/adapter/](participant/adapter/) | Starter executable to implement |
| [participant/practice/](participant/practice/) | Public practice cases and worked outputs |
| [evaluation/](evaluation/) | Public practice checker and validation record |

Give the agent only the participant directory. Run it offline and transfer only the completed adapter to the separate evaluator. The development cases and reference appeared in an earlier public revision. Use new unpublished cases for a blind evaluation.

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
docker build -t ddpi-participant participant
docker run --name ddpi-participant-attempt --network none --cap-drop ALL --security-opt no-new-privileges --cpus 2 --memory 4g -it ddpi-participant bash
```

The instructions are in `/app/TASK.md` and the executable is at `/app/adapter/export`. Keep the repository, reference implementation and evaluator outside the container. After the attempt exits, extract the adapter.

```sh
docker cp ddpi-participant-attempt:/app/adapter ./attempt
docker rm ddpi-participant-attempt
```
