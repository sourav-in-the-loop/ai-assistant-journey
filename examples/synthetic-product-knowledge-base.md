# Synthetic Product Knowledge Base

<badge>FICTIONAL DEMO DATA</badge>

This file is a small mock knowledge corpus for demonstrating source-grounded question answering. It is not copied from any real product documentation.

## Fictional product

**Northstar Endpoint Suite 4.2** is a fictional endpoint-management product used only in this portfolio example.

## Source NS-DOC-001 — Supported operating systems

**Section:** Deployment / Supported platforms  
**Updated:** 2026-10-15  
**Canonical URL:** `https://docs.example.invalid/northstar/supported-platforms`

The fictional Northstar Endpoint Suite 4.2 management agent supports the following desktop operating systems:

| Operating system | Supported versions |
|---|---|
| Windows | Windows 11; Windows 10 22H2 |
| macOS | macOS 14 and macOS 15 |
| Linux | Ubuntu 22.04 LTS; Ubuntu 24.04 LTS |

This table applies to the endpoint agent only. It does not describe the operating systems supported by the management console or database.

## Source NS-DOC-002 — Centralized policy management

**Section:** Administration / Policy management  
**Updated:** 2026-09-28  
**Canonical URL:** `https://docs.example.invalid/northstar/policy-management`

Administrators can create endpoint policies in the centralized management console and assign them to device groups. A policy change is delivered to connected agents during their next successful check-in.

The documentation does not specify a guaranteed maximum policy-delivery time.

## Source NS-DOC-003 — Offline endpoint behaviour

**Section:** Agent operation / Connectivity  
**Updated:** 2026-09-28  
**Canonical URL:** `https://docs.example.invalid/northstar/offline-operation`

When an endpoint temporarily loses connectivity to the management console, the agent continues to enforce its last successfully received policy. Events collected while offline are queued locally and submitted after connectivity is restored, subject to local storage availability.

The documentation does not specify the maximum offline event-retention period.

## Source NS-DOC-004 — Role-based access

**Section:** Administration / Roles  
**Updated:** 2026-08-11  
**Canonical URL:** `https://docs.example.invalid/northstar/roles`

The management console includes three built-in roles:

- **Administrator:** manages global settings, users, policies, and device groups.
- **Security Analyst:** views alerts and endpoint activity and can initiate supported response actions.
- **Auditor:** has read-only access to reports and configuration summaries.

Custom role creation is not described in this source.

## Example questions and expected evidence behaviour

| Question | Expected answer | Evidence |
|---|---|---|
| Which Windows versions are supported by the endpoint agent? | Windows 11 and Windows 10 22H2 | NS-DOC-001 |
| Does the agent keep enforcing policy while offline? | Yes, it continues using its last successfully received policy | NS-DOC-003 |
| Is a maximum offline retention period documented? | Not established by this source | NS-DOC-003 |
| Can administrators create custom roles? | The reviewed source lists built-in roles but does not establish custom-role support | NS-DOC-004 |
| Is the console supported on Ubuntu 24.04? | Cannot be concluded from the agent support table | NS-DOC-001 |

## Retrieval and grounding notes

This miniature corpus is useful for testing several common failure modes:

1. **Scope confusion:** endpoint-agent support must not be presented as management-console support.
2. **Unsupported precision:** do not invent a policy-delivery SLA or offline retention period.
3. **Negative inference:** a feature absent from a short source is not necessarily unsupported by the product.
4. **Provenance:** retain the source ID and section with each retrieved chunk.
5. **Freshness:** keep source update metadata so old evidence can be identified during review.

## Sample grounded response

**Question:** “How does the endpoint behave if it loses connectivity?”

**Answer:** “According to the fictional offline-operation documentation, the agent continues enforcing its last successfully received policy while disconnected. Events collected during the outage are queued locally and submitted after connectivity returns, subject to local storage availability. The documentation does not state a maximum offline retention period.”

**Sources:** NS-DOC-003, *Agent operation / Connectivity*.

This is an illustrative answer, not a captured response from a running deployment.
