# Competitive Intelligence & RFP Workbench — Prototype Review

**Status:** UX / interaction reference  
**Evidence status:** Supplied prototype source reviewed; product claims and competitor comparisons are not independently verified here.  
**Purpose:** Capture the product-facing workflow and translate the supplied HTML/CSS/JavaScript prototype into a safe, source-aware engineering direction for the assistant.

## Visual evidence and implementation boundary

The current portfolio uses the browser battlecard engine diagram and a clearly fictional [synthetic battlecard example](../examples/competitor-battlecard-example.md) to explain the intended experience. The timestamped screenshot collection does not contain a clean, public-safe capture of a completed competitor battlecard: the closest assistant-response capture includes customer-specific commercial context, and other images show unrelated endpoint troubleshooting or profile information. Those images are intentionally excluded.

The supplied four-tab HTML/CSS/JavaScript artifact is a **front-end UX prototype** with hardcoded example content. It should be shown as a prototype, not as proof of a live AI-connected competitive intelligence system. The prototype source also has engineering caveats documented below, including the unresolved `sendPrompt()` reference and the need to render untrusted content safely.

## 1. What this prototype adds

The supplied interface is a four-part workbench for product, sales, support, and documentation teams.

| Module | User need | Prototype interaction | Intended assistant capability |
|---|---|---|---|
| Feature mapping | Find whether a product capability exists and how vendors describe similar capabilities | Search and expand feature cards | Map a requirement or competitor claim to approved product evidence and comparable terminology |
| Battlecards | Prepare for a competitor conversation | Select a competitor and inspect strengths, gaps, watch-outs, and talk tracks | Generate a source-linked, caveated comparison with human review |
| Documentation review | Improve product documentation quality | Inspect accuracy and missing-content findings with suggested fixes | Identify unsupported, ambiguous, inconsistent, or missing documentation content |
| RFP helper | Draft consistent answers to recurring procurement questions | Expand common questions and request a deeper answer | Draft requirement-specific responses grounded in product documentation and citations |

This extends the project story beyond a chat interface: it shows how the knowledge assistant can support product documentation quality, competitive research, and customer-facing RFP work.

## 2. Feature mapping — recommended data model

The supplied feature records combine a product description, competitor terminology, category, and an RFP response tip. For a reliable implementation, separate these fields and attach evidence to every factual claim.

Suggested record:

    {
      "feature_id": "endpoint.rollback",
      "feature_name": "Anti-ransomware recovery",
      "category": "Threat protection",
      "product_claim": {
        "text": "Description of the capability",
        "status": "verified",
        "evidence_refs": ["product-doc-chunk-001"],
        "scope": "edition / deployment / OS / version",
        "last_verified": "YYYY-MM-DD"
      },
      "competitor_mappings": [
        {
          "vendor": "Example vendor",
          "product": "Example product",
          "comparable_term": "Vendor's documented term",
          "assessment": "comparable",
          "evidence_refs": ["vendor-source-001"],
          "caveat": "Differences in mechanism or licensing"
        }
      ],
      "rfp_guidance": {
        "draft": "Evidence-backed response wording",
        "evidence_refs": ["product-doc-chunk-001"],
        "review_status": "draft"
      }
    }

Recommended assessment vocabulary:

- **Verified:** supported by a current, approved source for the stated product edition and scope.
- **Partially verified:** evidence supports only part of the claim or a limited configuration.
- **Not found:** no supporting evidence was found in the reviewed source set; this does not prove the capability is absent.
- **Not comparable:** the products use materially different approaches or the available evidence is insufficient for a fair comparison.
- **Needs review:** conflicting, stale, ambiguous, or commercially sensitive information requires a subject-matter expert.

Avoid treating simple yes/partial labels as definitive parity. Similar marketing terms do not prove equivalent technical behaviour, licensing, operating-system coverage, deployment requirements, or service limits.

## 3. Battlecards — evidence before positioning

The competitor selector and battlecard layout are useful UX patterns. The current static talking points should become generated outputs backed by a source registry.

Recommended battlecard structure:

1. **Customer context:** industry, environment, endpoint mix, current stack, and stated buying criteria.
2. **Competitor claim:** exact claim from the supplied page or source, with URL and capture date.
3. **Our product evidence:** exact product-document excerpts or indexed chunk references.
4. **Comparison:** comparable, partial, different approach, not found, or needs review.
5. **Commercial caveats:** edition, add-on, subscription, limits, deployment, and prerequisites.
6. **Watch-outs:** competitor strengths and scenarios where the competitor may be a better fit.
7. **Suggested talk track:** neutral, evidence-backed language; no unsupported superiority claims.
8. **Review metadata:** source freshness, reviewer, approval state, and last-verified date.

The interface should make it easy to distinguish **documented fact**, **analyst interpretation**, and **sales suggestion**. A generated battlecard should remain a draft until reviewed.

## 4. Documentation review — findings workflow

The supplied prototype presents documentation issues with an area, issue type, explanation, and suggested fix. This can become a documentation QA pipeline.

Suggested issue categories:

- Accuracy or contradiction
- Missing explanation
- Ambiguous wording
- Missing edition / OS / version scope
- Missing licensing or prerequisite detail
- Missing configuration steps
- Missing examples or troubleshooting guidance
- Security-sensitive content
- Stale or broken references

Suggested finding record:

    {
      "finding_id": "DOC-0001",
      "source_document": "sanitized-document-reference",
      "location": "section heading or page reference",
      "category": "missing_explanation",
      "severity": "medium",
      "observed_text": "Short excerpt or paraphrase",
      "reason": "Why the content is unclear or incomplete",
      "proposed_change": "Suggested correction",
      "evidence_refs": ["source-chunk-123"],
      "status": "open",
      "reviewer": null
    }

Security-sensitive findings must not reproduce exposed credentials or secrets in reports. The safe behaviour is to identify the location and issue category, redact the value, and recommend removal/rotation through the appropriate owner.

The prototype's document findings are examples supplied with the UI, not independently confirmed findings against a current product manual. Page numbers, product versions, and technical interpretations must be checked against the exact document revision before publishing.

## 5. RFP helper — move from canned answers to requirement evidence

The static question-and-answer list is a useful demonstration of the desired experience, but it should not become the source of truth. The production direction is to retrieve current approved product evidence for each question.

Recommended flow:

    User selects or enters an RFP question
      → Identify requirement and scope
      → Retrieve approved product evidence
      → Check edition / OS / version / deployment / licensing conditions
      → Draft a concise answer
      → Validate citations and unsupported claims
      → Mark evidence gaps and review flags
      → Human review for contractual or high-risk statements
      → Export approved response

Suggested response object:

    {
      "question": "Does the solution support the requested capability?",
      "answer": "Draft answer based on retrieved evidence.",
      "assessment": "Partial",
      "evidence": [
        {
          "source_id": "approved-doc-001",
          "chunk_id": "approved-doc-001:v3:0007",
          "section": "Relevant documentation section"
        }
      ],
      "conditions": ["Applies to the specified edition only"],
      "unknowns": ["The requested retention period was not found"],
      "review_required": true,
      "review_status": "pending_review"
    }

The assistant must not convert missing evidence into a confident yes or no. For contractual commitments, service levels, compliance, data residency, retention, and security certifications, route the answer for authorized human approval.

## 6. Suggested application architecture

The supplied artifact is currently a client-side interaction mockup with hardcoded arrays. A connected implementation can reuse the project's documented retrieval and workflow services.

    Workbench UI
      ├── Feature mapping search
      ├── Competitor selector / battlecard view
      ├── Documentation review queue
      └── RFP question helper
              │
              ▼
        Authenticated application API
              │
       ┌──────┼──────────────┐
       ▼      ▼              ▼
    Product  Competitor    Document QA /
    retrieval source index review service
       │      │              │
       └──────┼──────────────┘
              ▼
       Evidence and policy validator
              │
       Draft / review / approval state
              │
              ▼
         Workbench response

Possible API boundaries (illustrative; align with the actual backend before implementation):

| Operation | Purpose |
|---|---|
| GET /features?query=... | Search approved feature records |
| POST /battlecards/draft | Generate a draft competitor comparison |
| GET /documentation/findings | Retrieve documentation review findings |
| POST /documentation/findings/{id}/review | Record an authorized review decision |
| POST /rfp/answer | Draft an evidence-backed answer to a requirement |
| POST /approvals/{id} | Approve or reject a draft using authenticated reviewer identity |

These are proposed interface contracts, not claims that these exact routes currently exist.

## 7. Engineering review of the supplied front-end code

The supplied HTML/CSS/JavaScript is valuable as a functional UX reference, but it needs hardening before being connected to real data or deployed.

| Observation | Risk / limitation | Recommended change |
|---|---|---|
| Static JavaScript arrays hold all feature, competitor, review, and RFP content | Data becomes stale and cannot be governed centrally | Load versioned records from an authenticated API |
| Dynamic content is inserted through innerHTML template strings | Untrusted source text could become a cross-site scripting (XSS) vector | Use DOM text APIs or a vetted renderer; sanitize any intentionally supported rich text |
| sendPrompt is called but not defined in the supplied snippet | Ask / expand / export actions are not wired to a backend in this artifact | Implement an explicit API callback and visible loading/error states |
| Competitor and product claims have no source URLs, dates, or evidence IDs | Claims cannot be audited or refreshed | Store provenance and last-verified metadata for every claim |
| Yes/partial labels are simplistic | May imply parity despite different mechanisms, tiers, and prerequisites | Use nuanced comparison states and explicit caveats |
| Product version and scope are not consistently represented | A statement may be true only for a particular release, OS, or deployment | Require version, edition, OS, and deployment metadata |
| No authentication or role checks are shown | Review and approval actions could be exposed | Enforce identity and authorization server-side |
| No persistence is shown for review decisions | Findings and approvals may be lost on refresh | Persist workflow state and audit events |
| No visible export implementation is included | The export button is only a prompt action placeholder | Implement controlled report generation with citations and review status |
| No automated tests are included | Regressions in filtering, tab navigation, and rendering may go unnoticed | Add unit, integration, accessibility, and security tests |

### Additional front-end acceptance checks

- Search handles empty input, no matches, and special characters.
- Tab navigation works with keyboard and exposes selected state accessibly.
- Expand/collapse controls expose aria-expanded and have meaningful accessible labels.
- Dynamic text is rendered safely.
- API failures and empty states are visible and recoverable.
- Loading states prevent duplicate submissions.
- Reviewer actions require authenticated authorization and create an audit record.
- The layout remains usable on narrow screens and at browser zoom.

## 8. Data governance and source verification

The supplied data includes detailed product and competitor assertions. Before using any of those assertions in public portfolio examples, customer responses, or live battlecards:

1. Confirm the exact product and document version.
2. Verify the claim against an approved product source.
3. Verify competitor claims against current official documentation or other approved sources.
4. Record source URL, publication/update date, access date, and relevant product tier.
5. Distinguish feature availability from add-on licensing and configuration prerequisites.
6. Have a product or security subject-matter expert review high-impact claims.
7. Keep customer RFPs and internal-only documentation out of the public repository.

Do not publish the original static dataset as verified competitive intelligence. A safe public demo should use synthetic vendor/product examples or carefully sourced public facts with clear dates and citations.

## 9. How this fits the existing project

This workbench is the product-facing layer for capabilities already described elsewhere in the repository:

- The browser assistant supplies current-page context.
- The RAG layer retrieves approved product evidence.
- The competitive research path compares vendor claims with product evidence.
- The RFP workflow structures requirements and identifies evidence gaps.
- The documentation review loop turns missing or ambiguous content into a review queue.
- The feedback and approval workflow provides a governance path for corrections.

The new value is the unified workflow: **discover a claim → map it to evidence → compare fairly → draft an answer → review → reuse approved knowledge.**

## 10. Status boundary

| Item | Status represented by the supplied artifact |
|---|---|
| Four-tab workbench concept | Present in supplied prototype code |
| Static feature mapping dataset | Present in supplied prototype code |
| Static competitor battlecard dataset | Present in supplied prototype code |
| Static documentation issue examples | Present in supplied prototype code |
| Static RFP Q&A examples | Present in supplied prototype code |
| Live RAG/API integration | Not demonstrated by this snippet |
| Authenticated reviewer workflow | Not demonstrated by this snippet |
| Evidence-backed claim validation | Not demonstrated by this snippet |
| Export implementation | Not demonstrated by this snippet |
| Current factual accuracy of supplied comparisons | Requires independent verification |

This document records the supplied prototype as design and interaction evidence. It does not claim the four modules are deployed or that the embedded product/competitor statements have passed validation.

---

**Design principle:** a battlecard is not just a persuasive comparison. It is a traceable explanation of what is known, what is different, what is uncertain, and what should be reviewed before anyone makes a customer commitment.
