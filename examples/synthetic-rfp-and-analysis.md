# Synthetic RFP Analysis Walkthrough

<badge>FICTIONAL DEMO DATA</badge>

This walkthrough shows how a requirement-level RFP assessment can be presented for review. The buyer, vendor, requirements, and evidence are fictional.

## Scenario

A fictional buyer, **Cedar Valley Finance**, is evaluating **Northstar Endpoint Suite 4.2**. The RFP contains a mix of explicit technical requirements and questions that need clarification.

The purpose of the assistant is to prepare a traceable first-pass assessment—not to approve a bid response or make a contractual commitment.

## Input: extracted requirements

| ID | RFP requirement | Type |
|---|---|---|
| R-01 | The endpoint agent must support Windows 11 and Windows 10 22H2 | Mandatory |
| R-02 | The agent must continue enforcing its last policy when disconnected from the management console | Mandatory |
| R-03 | The product must guarantee at least 30 days of offline event retention | Mandatory |
| R-04 | The management console must support custom administrator roles | Preferred |
| R-05 | The vendor must provide a documented maximum policy deployment time | Mandatory |

## Assessment vocabulary

| Verdict | Meaning |
|---|---|
| **Present** | The retrieved evidence directly supports the requirement as written |
| **Partial** | Evidence supports only part of the requirement or leaves an important condition unmet |
| **Absent** | Reviewed evidence explicitly establishes that the capability is not supported |
| **Unclear** | The available evidence is insufficient to make a reliable determination |

**Important:** “No evidence found” should normally lead to **Unclear**, not **Absent**. Absence requires affirmative evidence, not merely a failed search.

## Example assessment output

| ID | Verdict | Confidence | Evidence | Reviewer action |
|---|---|---:|---|---|
| R-01 | Present | High | NS-DOC-001 lists Windows 11 and Windows 10 22H2 for the endpoint agent | Confirm the RFP refers to the endpoint agent |
| R-02 | Present | High | NS-DOC-003 says the agent continues enforcing its last successfully received policy while offline | Confirm whether any additional offline conditions apply |
| R-03 | Unclear | High that evidence is missing | NS-DOC-003 does not specify a maximum offline retention period | Obtain an explicit vendor confirmation; do not promise 30 days |
| R-04 | Unclear | Medium | NS-DOC-004 lists built-in roles but does not describe custom role creation | Ask Product Management for confirmation |
| R-05 | Unclear | High that evidence is missing | NS-DOC-002 says policy changes are delivered on the next successful check-in but gives no guaranteed maximum time | Request an approved SLA or state that the source does not establish one |

Confidence here refers to confidence in the evidence assessment, not a probability that the product has the capability. In particular, high confidence that a source is silent is not high confidence that the product lacks the feature.

## Example structured record

The following JSON is an illustrative presentation schema, not a verified API response contract:

```json
{
  "requirement_id": "R-03",
  "requirement": "Guarantee at least 30 days of offline event retention",
  "verdict": "Unclear",
  "confidence": "High",
  "confidence_basis": "The reviewed source does not specify a retention duration",
  "evidence": [
    {
      "source_id": "NS-DOC-003",
      "section": "Agent operation / Connectivity",
      "finding": "Events are queued locally and submitted after connectivity returns"
    }
  ],
  "gap": "No maximum offline retention period is documented",
  "reviewer_action": "Request an approved product confirmation"
}
```

## Suggested processing pipeline

```mermaid
flowchart TD
    A["RFP file: PDF / DOCX / XLSX / text"] --> B["Extract text and tables"]
    B --> C["Identify individual requirements"]
    C --> D["Normalize requirement wording"]
    D --> E["Retrieve product evidence"]
    E --> F["Assess each requirement"]
    F --> G{"Evidence sufficient?"}
    G -->|Yes| H["Present / Partial / Absent"]
    G -->|No| I["Unclear"]
    H --> J["Attach source IDs and rationale"]
    I --> J
    J --> K["Human reviewer validates"]
    K --> L["Approved response matrix"]
```

## Review checklist

- [ ] Every requirement is preserved and has a stable ID.
- [ ] Compound requirements are split where separate evidence is needed.
- [ ] Each verdict is supported by source passages.
- [ ] The assessment distinguishes missing evidence from explicit non-support.
- [ ] Confidence describes evidence quality, not product capability probability.
- [ ] Mandatory gaps are highlighted for human review.
- [ ] No response is sent externally without authorized approval.

## What this example demonstrates

- Requirement-level rather than document-level analysis.
- A four-state verdict model.
- Evidence traceability and reviewer actions.
- Conservative handling of unsupported requirements.
- A clear boundary between AI-assisted analysis and approved commercial commitments.

This is a synthetic portfolio fixture, not a real customer assessment or measured model output.
