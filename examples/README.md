# Synthetic Demo Lab

This directory contains fictional, self-contained examples for exploring the assistant's intended workflows without exposing company documentation, customer RFPs, private URLs, or credentials.

> **Important:** Every product, vendor, feature, requirement, source URL, and assessment below is fictional. These examples demonstrate the shape of the workflow; they are not evidence of product capability or a live API response.

## Demo sequence

| Example | What it demonstrates |
|---|---|
| [Synthetic product knowledge base](synthetic-product-knowledge-base.md) | Source-aware facts, metadata, and evidence boundaries |
| [Synthetic RFP analysis](synthetic-rfp-and-analysis.md) | Requirement extraction, verdicts, confidence, evidence, and reviewer action |\n| [Requirement-level RFP walkthrough](synthetic-rfp-analysis-walkthrough.md) | A complete fictional assessment with five requirements, reviewer actions, and an approval boundary |
| [Competitor battlecard](competitor-battlecard-example.md) | Page-claim extraction, comparable product evidence, and careful caveats |

## Evaluation fixtures

Two complementary retrieval fixtures are available: the original [retrieval smoke tests](evaluation/retrieval-smoke-tests.json) and the [synthetic product-knowledge smoke tests](evaluation/synthetic-product-knowledge-smoke-tests.json). They define expected source IDs, answer behaviour, and failure modes such as unsupported precision, scope confusion, and treating missing evidence as proof of absence. They are test-design fixtures, not measured benchmarks.

## Suggested walkthrough

1. Start with the fictional product knowledge base and ask a question that can be answered directly from a source.
2. Ask a question whose answer is not present. The expected behaviour is to say that the reviewed sources do not establish the answer.
3. Review the RFP example and inspect how each requirement is assessed independently.
4. Review the battlecard and notice that a competitor's claim is not treated as proof that the competing product lacks the capability.
6. Use the examples as fixtures when designing repeatable evaluation cases.

## Evaluation ideas

- Can a reviewer trace every factual statement to a source ID?
- Does the assistant preserve distinctions such as supported, partially supported, and unclear?
- Does it abstain when the knowledge base contains no evidence?
- Does it avoid treating missing evidence as proof of absence?
- Does it keep customer commitments and commercial decisions with a human reviewer?

## Example data contract

A useful evidence record should retain, at minimum:

- `source_id`: stable identifier for the source record.
- `source_type`: for example, published documentation or approved internal reference.
- `title`: human-readable source title.
- `canonical_url`: source URL when one exists and is safe to expose.
- `section`: heading or section path.
- `content`: extracted text used for retrieval.
- `updated_at`: source freshness timestamp, when available.

The exact runtime schema should be taken from the current backend implementation. This page describes a documentation-friendly conceptual contract, not a claim that every field is currently enforced by the API.
