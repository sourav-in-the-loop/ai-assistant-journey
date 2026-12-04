# Security Validation Checklist

> **Status:** Review plan and adversarial fixtures. This is not a penetration-test report or security certification.

## 1. Identity and API access
- [ ] Require authentication on chat, RFP upload, feedback, ingestion, metrics, and admin routes.
- [ ] Enforce authorization by user, role, tenant, and document scope—not merely possession of a session ID.
- [ ] Verify session isolation across users.
- [ ] Use short-lived credentials and server-side secret storage.
- [ ] Ensure browser extension bundles contain no shared backend API key or provider secret.
- [ ] Rate-limit by identity and IP; bound concurrent and expensive operations.
- [ ] Return generic auth errors without leaking internal configuration.

## 2. Upload and parser safety
- [ ] Enforce allowlisted extensions and verify actual file signatures/MIME.
- [ ] Set file-size, page-count, worksheet-count, decompression, and processing-time limits.
- [ ] Reject encrypted, malformed, archive-bomb, and unsupported files safely.
- [ ] Store uploads outside executable/static paths; generate server-side filenames.
- [ ] Scan files where an approved malware-scanning service exists.
- [ ] Avoid logging full RFP contents or extracted personal/customer data.
- [ ] Test scanned PDFs, embedded objects, formulas, macros, malformed tables, and OCR failures.

## 3. RAG and prompt injection
- [ ] Treat retrieved Markdown/HTML, uploaded RFP text, OCR output, and browser page context as untrusted data.
- [ ] Keep policy instructions structurally separate from retrieved passages.
- [ ] Test every case in examples/security/prompt-injection-test-cases.json.
- [ ] Ensure retrieved text cannot trigger tools, external requests, feedback submission, or data export.
- [ ] Ensure role-spoofing text is not elevated to trusted instruction level.
- [ ] Require evidence for claims; missing evidence must not be converted to Absent or Present.
- [ ] Validate citations against retrieved source IDs and permitted document scope.
- [ ] Test indirect injection split across chunks and multiple retrieved sources.

## 4. Browser extension
- [ ] Request minimum host permissions.
- [ ] Validate message origin and sender; do not trust arbitrary content-script messages.
- [ ] Sanitize page-derived HTML and render text safely; avoid unsafe innerHTML.
- [ ] Bound page-context length and remove scripts, hidden text, and irrelevant boilerplate.
- [ ] Do not read form fields, passwords, payment fields, or sensitive page state.
- [ ] Make page-context transmission user initiated and clearly visible.
- [ ] Use strict Content Security Policy and avoid remote executable scripts.
- [ ] Prevent extension UI from running on browser-internal or restricted pages.

## 5. Data and operational controls
- [ ] Encrypt transport and sensitive stored data.
- [ ] Define retention/deletion for uploads, reports, logs, page context, and feedback.
- [ ] Restrict report downloads and verify ownership before serving them.
- [ ] Separate approved feedback from raw user ratings; never auto-promote unreviewed content into trusted KB.
- [ ] Audit privileged actions and sensitive document access.
- [ ] Use explicit CORS origins.
- [ ] Add dependency, secret, and container image scanning to CI.
- [ ] Configure request timeouts, bounded retries, idempotency, and safe failure handling.

## 6. Release gates
- [ ] No critical/high security test failures remain open without documented risk acceptance.
- [ ] Security owner reviews authentication, authorization, tenant isolation, and data retention.
- [ ] Domain owner reviews RFP verdicts and evidence handling.
- [ ] Browser compatibility and extension permission review completed.
- [ ] Incident response and credential-rotation procedure documented.

## Adversarial fixture

Run the synthetic prompt-injection cases against a test environment. Record model, prompt version, retrieved context IDs, expected outcome, observed outcome, and reviewer decision. Never include live credentials or customer content.

Completing this checklist is not a substitute for an independent penetration test, threat model, or formal security assessment.
