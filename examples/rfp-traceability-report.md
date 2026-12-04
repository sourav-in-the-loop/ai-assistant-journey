# Requirement-Level RFP Traceability Report

<badge>FICTIONAL REPORT — HUMAN REVIEW REQUIRED</badge>

> **Scenario:** Cedar Valley Finance evaluates Northstar Endpoint Suite 4.2. All parties, product details, requirements, and evidence are fictional. This is a portfolio demonstration of report structure, not a real bid assessment or a live API-generated report.

## 1. Executive summary

The sample RFP contains five requirements. The reviewed synthetic knowledge base directly supports two requirements. Three remain unclear because the available sources do not establish the requested detail.

| Assessment | Count |
|---|---:|
| Total requirements | 5 |
| Present | 2 |
| Partial | 0 |
| Absent | 0 |
| Unclear | 3 |
| Open mandatory clarifications | 2 |
| Open preferred clarifications | 1 |

**Overall disposition:** Draft — do not submit externally. R-03 and R-05 are mandatory open gaps. R-04 is a preferred clarification. No requirement is marked Absent because the reviewed evidence does not affirmatively establish non-support.

## 2. Verdict and confidence rules

- **Present:** the reviewed evidence directly supports the requirement as written.
- **Partial:** the evidence supports only part of the requirement or leaves a material condition unmet.
- **Absent:** reviewed evidence affirmatively establishes that the capability is not supported.
- **Unclear:** the available evidence is insufficient, ambiguous, or does not establish the requested condition.

Confidence describes confidence in the evidence assessment—not the probability that the product has a capability. High confidence that a document does not specify a retention period is not high confidence that the product lacks retention functionality.

## 3. Requirement traceability matrix

| ID | Priority | Verdict | Confidence | Evidence | Next action |
|---|---|---|---|---|---|
| R-01 | Mandatory | Present | High | NS-DOC-001 — Windows 11 and Windows 10 22H2 listed for the endpoint agent | Confirm agent scope |
| R-02 | Mandatory | Present | High | NS-DOC-003 — last successfully received policy remains enforced offline | Confirm any additional duration conditions |
| R-03 | Mandatory | Unclear | High that evidence is missing | NS-DOC-003 — events queue locally; maximum retention period not specified | Obtain approved 30-day retention evidence |
| R-04 | Preferred | Unclear | Medium | NS-DOC-004 — built-in roles listed; custom role creation not established | Ask Product Management |
| R-05 | Mandatory | Unclear | High that evidence is missing | NS-DOC-002 — next successful check-in; no maximum delivery time guarantee | Request approved SLA |

## 4. Detailed evidence records

### R-01 — Endpoint operating-system support

**Original requirement:** The endpoint agent must support Windows 11 and Windows 10 22H2.

**Normalized requirement:** Confirm endpoint-agent support for Windows 11 and Windows 10 22H2.

<badge color="success">Present</badge> **Confidence: High**

**Evidence — NS-DOC-001, Deployment / Supported platforms**

> The management agent supports Windows 11 and Windows 10 22H2.

**Assessment:** The source explicitly lists both requested versions and identifies the scope as the management agent.

**Scope caveat:** This does not establish management-console or database operating-system support.

**Reviewer action:** Confirm that the buyer's requirement refers to the endpoint agent.

### R-02 — Offline policy enforcement

**Original requirement:** The agent must continue enforcing its last policy when disconnected from the management console.

**Normalized requirement:** Confirm that the endpoint agent continues enforcing its last successfully received policy during temporary loss of connectivity to the management console.

<badge color="success">Present</badge> **Confidence: High**

**Evidence — NS-DOC-003, Agent operation / Connectivity**

> The agent continues to enforce its last successfully received policy.

**Assessment:** The source directly supports the requested behaviour.

**Scope caveat:** The source does not establish every possible offline duration or local storage condition.

**Reviewer action:** Confirm whether the RFP expects additional offline operating conditions or duration guarantees.

### R-03 — 30-day offline event retention

**Original requirement:** The product must guarantee at least 30 days of offline event retention.

**Normalized requirement:** Verify a documented minimum offline event-retention period of 30 days.

<badge color="warning">Unclear</badge> **Confidence: High that evidence is missing**

**Evidence — NS-DOC-003, Agent operation / Connectivity**

> Events collected while offline are queued locally and submitted after connectivity is restored, subject to local storage availability. The documentation does not specify the maximum offline event-retention period.

**Assessment:** Local queuing is documented, but the requested 30-day duration is not established.

**Gap:** No documented 30-day minimum or maximum retention duration is available in the reviewed source.

**Reviewer action:** Obtain an approved retention specification or Product Manager confirmation. Do not promise 30 days based on this evidence.

### R-04 — Custom administrator roles

**Original requirement:** The management console must support custom administrator roles.

**Normalized requirement:** Verify whether administrators can create custom roles in the management console.

<badge color="warning">Unclear</badge> **Confidence: Medium**

**Evidence — NS-DOC-004, Administration / Roles**

> The management console includes three built-in roles: Administrator, Security Analyst, and Auditor. Custom role creation is not described in this source.

**Assessment:** Built-in roles are documented. The source does not establish whether custom role creation is supported or unsupported.

**Gap:** No affirmative statement about custom role creation is present in the reviewed source.

**Reviewer action:** Ask Product Management for a version-specific confirmation and approved evidence.

### R-05 — Maximum policy deployment time

**Original requirement:** The vendor must provide a documented maximum policy deployment time.

**Normalized requirement:** Verify a guaranteed maximum elapsed time from policy change to endpoint-agent receipt.

<badge color="warning">Unclear</badge> **Confidence: High that evidence is missing**

**Evidence — NS-DOC-002, Administration / Policy management**

> A policy change is delivered to connected agents during their next successful check-in. The documentation does not specify a guaranteed maximum policy-delivery time.

**Assessment:** The delivery mechanism is described, but no maximum guaranteed duration is specified.

**Gap:** No maximum policy-delivery SLA is documented in the reviewed source.

**Reviewer action:** Request an approved SLA or formally qualify the response. Do not invent a numeric duration.

## 5. Source register

| Source ID | Source title | Section |
|---|---|---|
| NS-DOC-001 | Supported operating systems | Deployment / Supported platforms |
| NS-DOC-002 | Centralized policy management | Administration / Policy management |
| NS-DOC-003 | Offline endpoint behaviour | Agent operation / Connectivity |
| NS-DOC-004 | Role-based access | Administration / Roles |

## 6. Reviewer decision log

| Requirement | Required decision | Status |
|---|---|---|
| R-01 | Confirm the scope is endpoint agent, not console | Pending |
| R-02 | Confirm any additional offline conditions | Pending |
| R-03 | Obtain approved 30-day retention evidence | Open — mandatory |
| R-04 | Confirm custom-role support with Product | Open — preferred |
| R-05 | Obtain approved maximum policy-delivery SLA | Open — mandatory |

No customer-facing answer should be generated from this draft until an authorized reviewer has resolved or explicitly qualified the open requirements.

## 7. Machine-readable companion

The [JSON report fixture](rfp-traceability-report.json) contains the same five requirement records, source excerpts, verdicts, confidence basis, gaps, and reviewer actions. It is a documentation fixture, not a verified API response schema.

## 8. What this report demonstrates

- Stable requirement IDs and normalized requirement wording.
- Evidence records tied to source IDs and section paths.
- A four-state verdict model that distinguishes missing evidence from explicit non-support.
- Confidence rationale that does not pretend to be a probability of product capability.
- Mandatory and preferred gap tracking.
- Human review before commercial or contractual use.

**Evidence boundary:** This report is synthetic and manually authored. It is not a captured result from a live RFP-processing run, and its verdicts are not measured model outputs.
