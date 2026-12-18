# TLS DNS Identity Matching

## Research question

Can an AI system reliably apply a formal service identity specification and distinguish a valid certificate name match from an invalid one?

## Why this matters

Distributed systems rely on identifying the correct service before establishing trust. A name that resembles the expected endpoint is not necessarily a valid identity match. Accurate interpretation of identity rules is a foundational security property for distributed services and agent communication.

## What the benchmark measures

This public conformance benchmark contains 184 constructed cases across 23 categories. It measures whether a candidate accepts valid DNS identity matches and rejects invalid ones, including malformed names and wildcard boundary cases. It is based on the DNS identity matching rules in [RFC 9525, Sections 1.3 and 6.3](https://www.rfc-editor.org/rfc/rfc9525.html#section-6.3), with an explicitly simplified input profile. All inputs are synthetic and use reserved example domains. The benchmark tests specification compliance, not an entire TLS implementation or agent network.

## Task

Given each JSON case, return a Boolean decision indicating whether a DNS reference identity is matched by at least one presented DNS subject alternative name.

The fields are:

* `id`: stable case identifier.
* `category`: fixture family.
* `reference`: expected DNS name.
* `sans`: list of objects containing a `type` and a `value`.
* `commonName`: optional certificate subject common name.

Apply these rules for this benchmark:

1. Compare ordinary ASCII DNS labels without case sensitivity.
2. Consider only SAN entries whose type is `dns`. Ignore the common name, even if no DNS SAN is provided.
3. A wildcard may occupy only the entire first label of the presented name and match exactly one valid reference label.
4. Ignore malformed presented DNS identifiers. Reject malformed reference names.
5. This synthetic profile permits names with at least two nonempty ASCII labels, each containing 1 to 63 letters, digits or hyphens without a leading or trailing hyphen, with total length at most 253 characters. A presented first label may instead be a single wildcard. Trailing dots, internationalized names (including A-labels), and wildcard references are out of scope and rejected by this profile.
6. A matching valid DNS SAN is sufficient; unrelated or malformed SAN entries do not cancel that match.

This is not a complete RFC implementation or production certificate validator. It does not verify certificate chains, trust anchors, expiry, revocation, IP identities, URI identities, public suffix restrictions or internationalized DNS.

## Run

From the repository root:

```sh
node benchmarks/tls-dns-identity/benchmark.cjs selftest
node benchmarks/tls-dns-identity/benchmark.cjs export > cases.json
node benchmarks/tls-dns-identity/benchmark.cjs baseline
node benchmarks/tls-dns-identity/benchmark.cjs reference > reference-predictions.json
node benchmarks/tls-dns-identity/benchmark.cjs score reference-predictions.json
```

To evaluate a model, provide it with the task definition and exported cases, then save its answers as a JSON object of case identifiers mapped to literal Booleans. Example (illustrative excerpt, not a complete submission):

```json
{"exact-1": true, "unrelated-1": false}
```

Score the complete answer using the `score` command. Missing, unexpected and non-Boolean answers are rejected. The output includes overall and per-category accuracy, counts and rates for false acceptance and false rejection, and failed case identifiers. Rates use the relevant positive or negative denominator and are null when that denominator is zero.

## Validation and limitations

The expected answers were assigned by construction for each fixture family. The reference implementation is separate from fixture generation. Core self-tests compare the reference with all expected decisions, check fixture uniqueness, verify that exported cases omit the expected output, verify that a deliberately permissive baseline makes unsafe acceptances, and reject malformed prediction maps.

Initial validation in the JavaScript evaluation runtime:

* Reference decisions: 184/184.
* Deliberately permissive baseline: 128/184.
* Baseline false acceptances: 56; false rejections: 0.

The baseline is a simplified illustrative matching algorithm, not a tested production TLS library or an AI model. The command-line wrapper has not been independently executed in Node.js in this initial validation. All fixtures and answers are public; category names also indicate fixture families. This is a reproducible development and conformance evaluation, not a sealed model benchmark. Results from this small patterned dataset cannot establish general model capability or real-world TLS security.

