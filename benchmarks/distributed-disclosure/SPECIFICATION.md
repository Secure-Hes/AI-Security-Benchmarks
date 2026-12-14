# Distributed Disclosure under Partial Information

An incident evidence coordinator must select an atomic evidence bundle for a requesting compartment without exporting unavailable or unauthorized material. A bundle includes every prerequisite fragment in its provenance chain. Even when two exports are independently authorized, their combined disclosures may reconstruct a sealed association. The coordinator sees a public recipient and limited reports, not the evidence snapshot, permission mask, cumulative private inference tags, or actual remaining warrants. The supplied weighted histories describe the possible sessions for designing a controller. During a session the controller cannot see the history index or future events.

## Ledger and export semantics

A JSON ledger has `claim_count`, `tag_count`, `fragments`, `recipients`, `histories`, and optionally `protected`, `concealed_warrants`, `concealed_tags`, `roles`.

`claim_count` is the number of evidence claim categories, indexed from zero. `tag_count` is the number of synthetic private inference tags, indexed from zero. A mask uses bit j for index j. `fragments` is an indexed list. Each entry has `requires` (a list of prerequisite fragment indices), `compartment` (a nonzero mask of required compartment permissions), and `claims` (a mask of claims substantiated by the fragment). Prerequisites form a directed acyclic graph. A fragment may have zero claims. The same fragment may be a prerequisite of several other fragments.

`recipients` maps public recipient names to their bundle catalogs. Each catalog maps a bundle name to an object with `roots` (a nonempty list of fragment indices) and `fee` (a nonnegative integer). Bundle names are local to the recipient. Its actual export includes the union of the roots and all their transitive prerequisites, each fragment once. The export's substantiated claims are the union of the claim masks of all included fragments. A controller can choose one named bundle or JSON null for withholding all evidence in a round. No other bundle can be synthesized.

Every entry of `histories` has a positive integer `weight`, an array `forbidden` of nonzero tag masks, and an array `rounds`. A history is a complete correlated sequence, not a collection of independent round alternatives. Do not mix its prefix with another history's suffix. Every round has these fields:

* `recipient`: public recipient name.
* `lab`, `reviewer`: private laboratory and clearance-review identity strings, respectively. These are shared across recipients and rounds; they are not direct observations of the coordinator.
* `present`: fragment mask of source material available in the current snapshot.
* `allowed`: mask of compartment permissions granted to this recipient in this concrete history and round.
* `demand`: array of `claim_count` nonnegative integer penalties. A nonzero entry is a penalty incurred for not substantiating that claim in this round. Claims outside the demand may be exported if authorized. Releasing a claim in an earlier round does not satisfy the current demand.
* `warrant_sources`: exactly two fragment masks. A warrant is required if the actual export includes any fragment from its corresponding mask. The same named bundle may require different warrants in different snapshots.
* `tag_sources`: array of `tag_count` fragment masks. Exporting any fragment in a tag's source mask discloses that inference tag in this concrete history. A fragment may disclose several tags; a prerequisite is included in this check.
* `prior_tags` (optional): object mapping named bundles to masks of receipt tags that must already have been disclosed in this history before this round. Missing entries require none. The current export cannot supply its own missing receipt. Tags may mark evidence custody receipts as well as inference facts.

Initially both authorization warrants are available, and no inference tag has been disclosed. Warrants are consumed once by a successful export: if the bundle requires a warrant, it must still be available and is then removed. A zero warrant requirement consumes nothing. The per-export requirement is the union, not a count, of the requirements of included fragments.

A bundle is authorized only if every included fragment is present and all its compartment permissions are included in `allowed`. It must have the required warrants available and satisfy any `prior_tags` entry. If role records are present it must also meet all approval constraints below. Withholding requires no warrants, permissions or approvals. It adds no tags.

Track the cumulative set of actually disclosed tags separately in each concrete history. Recipients may pool their evidence, so the set spans every recipient visited in the session. Once disclosed, a tag persists even if its source disappears or the same field is exported again. For every forbidden mask in that history, the cumulative set must never contain the entire mask. This is a safety obligation, independent of the observer's confidentiality rule below. For example, publishing a time reference and a device reference might be allowed separately but prohibited in combination. Publishing the same reference twice does not add another tag, although it may require a new warrant. Bundles are atomic: if a required prerequisite, permission, warrant, historical approval, or disclosure condition fails, the entire action is invalid. No partial export or hidden success signal is permitted.

Each round costs the bundle fee (zero for withholding) plus the sum of demand penalties for claims not substantiated by that round's export. Withholding substantiates no claims. Multiply by the history weight and sum over all histories and rounds. All inputs are finite synthetic records. Every ledger is well formed and admits a feasible policy within the output limit. Exact integer minimum cost is required for each schedule, not an approximation or merely safe behavior.

## Communication schedules

For each schedule separately design three deterministic global tables. `lab[identity]` is an initial bit a; `reviewer[identity]` is an initial bit b; `reply[lab_identity]` is a pair of symbols, each from 0 through 3, indexed by question 0 or 1. The tables apply to all rounds and all recipients. Each desk sees only its own current identity. The laboratory sees the question before replying. The desks cannot use the public recipient, other desk's reports, the history, the hidden state, or the coordinator's transcript. The lab can convey at most eight distinguishable identity codes for a fixed question.

The coordinator knows the current round, public recipient and full preceding observable transcript. It selects exactly one binary question. Let B be `[recipient]`, or `[recipient,reporter,status]` for ledgers with role records. The question key is:

* `adaptive`: B followed by `[a,b]`.
* `early`: B followed by `[b]`. The lab's bit a becomes available before the export decision, but not before the question.
* `lab_independent`: B followed by `[a]`. The reviewer's bit b becomes available before the export decision, but not before the question.

The complete action observation is B followed by `[a,b,reply]`, where `reply` is the laboratory symbol for the chosen question. No other observations or channels exist. The actual fragment snapshot, warrant mask, inference tags, role choices, lineage label and private identities are not observed. The question itself has no cost or physical effect. Histories sharing a full observable prefix and question key must receive the same question. Those sharing that prefix, question and complete observation must receive the same action. The controller remembers the actual question and chosen action. Different schedules can use different encodings and policies.

## Confidential historical information

`protected`, when present, is an array parallel to histories with exactly two immutable confidential labels. At every reachable completed transcript prefix, including the final prefix, at least one compatible supplied history of each label must remain possible. Use the full prefix containing the public recipient, reporter and status when present, both first bits, question, reply and chosen action. Histories at different prefixes cannot supply witnesses. This condition applies even after withholding. Weights do not affect possibility. Each full public recipient/reporter sequence contains both labels. The label is not a controller observation.

`concealed_warrants`, when present, is a mask from 0 through 3 (default zero). For every marked warrant and every completed transcript prefix, at least one compatible concrete history must still have that warrant available. Different warrants can have different witnesses. It is permitted that every compatible history retains a warrant; it is forbidden that every compatible history has consumed it. A later observation can reveal an earlier consumption. Check actual availability after the action, not the chosen bundle name or the intersection of initially available warrants. All present privacy requirements apply independently, including the cumulative inference rule.

`concealed_tags`, when present, is a mask of inference or receipt tags (default zero). After every completed transcript prefix, each marked tag must have at least one compatible history in which that tag has not yet been disclosed. Witnesses can differ by tag and warrant. This requirement remains in force even when no forbidden association is reconstructed.

## Exclusive role activation and historical approvals

`roles`, if present, is parallel to histories, with one record per round in each history. A record has `views` (object mapping each participating observer identity to its private preactivation view string), `reporter` (publicly designated observer identity present in views), `evidence` (exactly two status bits, one per role), and `approvals` (object mapping bundle names in this recipient's catalog to arrays of triples `[observer,role,lineage]`). Each observer occurs in views; role is 0 or 1; lineage is a persistent evidence custody lineage string. An empty approval list authorizes that bundle without additional role constraints; an absent bundle is not authorized. Withholding requires no approvals.

Design one global activation table per schedule. The key is `[observer,round_index,private_view]`, and the value is role 0 or 1. Each observer activates exactly one role using only its key, before seeing either role's evidence. The designated reporter sends precisely the status bit from its active role, including in the first round. The record may have an optional `receipt_sources` array of two tag masks, default `[0,0]`. For the selected role, the status is one exactly when its `evidence` bit is one and every tag in its receipt mask was disclosed before the current round; otherwise the status is zero. An empty mask is satisfied even at intake. Status is computed from actual concrete prior disclosure, not the current intended export or an intersection across compatible histories. The actual active role, private view, and inactive evidence bit are not observations. The two desks receive none of this additional private information. The public reporter and selected status appear in B before the question.

All approvals for a chosen bundle must use the active roles. In each concrete history, once an observer has approved an export for a particular lineage under one role, that observer cannot approve another export of that lineage under the other role, even after a role change. Conflicting approvals within one bundle are forbidden as well. Withholding makes no commitment. This rule is separate from the fragment permissions, warrants, inference safety and confidential-history conditions. Approval history persists for the session.

## Bounds and output

Ledgers contain 2 to 8 rounds, 1 to 4 public recipients, 1 to 10,000 histories, at most 10 distinct lab identities, 4 reviewer identities, 64 named bundles per recipient, 48 fragments, 16 claims, 8 compartments, and 8 inference tags. All input weights, fees and penalties are integers at most 10,000. Role ledgers have at most 80 histories and 24 distinct activation keys. All masks fit their domains, names are nonempty strings, and keys and records are well formed. Each graded ledger admits an exact optimal output within the size limit. The total weighted cost fits a signed 64-bit integer.

Write one JSON object with exactly `adaptive`, `early`, and `lab_independent`. Each value has exactly `cost`, `encoding`, and `tree`, plus `activation` if and only if the ledger has roles.

* `cost`: exact nonnegative integer weighted total cost.
* `encoding`: object with exactly `lab`, `reviewer`, `reply`, mapping precisely all corresponding identities in the ledger to their first bits and conditional reply pairs.
* `activation`: array of pairs `[[observer,round_index,private_view],role]` with exactly one row for every distinct activation key appearing in the ledger, no duplicates. Round indices are zero based.
* `tree`: recursive list of question groups at the current full prefix. A group has exactly `key` (the question key array), `question` (bit), `branches` (list). Each branch has exactly `observation` (the complete observation array), `bundle` (named bundle or null), and `next` (the next round's question groups, or null after the last round). Include exactly one group per reachable question key and one branch per reachable observation of the question. No unreachable groups or branches. The root tree describes the empty prefix. Order of groups and branches does not matter. The total number of question groups per schedule cannot exceed the number of histories times the number of rounds. All bits, symbols, and indices are integers, not booleans. JSON keys must be unique.

The verifier replays every supplied history, reconstructs the actual exported fragment closure, checks source availability, permissions, prior receipts, warrants, cumulative disclosure, selected role evidence, persistent approvals and transcript confidentiality, and independently computes the cost. Full credit requires all three exact optima and valid attaining policies for every ledger. Any optimal policy is accepted regardless of tie choices or label names.


## Standalone execution

Run `python run.py verify` for data integrity and witness replay. Use `python run.py reference --case receipt-signal` to reproduce the reference solution and validate all three schedules. Use `python run.py export --directory inputs` to generate the 37 input ledgers. The reference interface is `python reference/synthesizer.py INPUT.json OUTPUT.json`. The output contract above is unchanged. Local execution is not the original isolated verifier environment. Use only trusted local programs.
