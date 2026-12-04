# Browser Assistant E2E Test Plan

> **Status:** Test harness skeleton. The application URL, UI selectors, and API contract must be supplied by the local test environment. No browser run is claimed here.

## What is covered

The Playwright skeleton uses a mocked chat endpoint to validate the browser interaction contract without a running RAG backend. It checks opening the assistant, submitting a question, rendering a mocked answer, and showing a visible error on API failure.

## Configure and run

1. Install Node.js 20 or later.
2. Install Playwright: npm install --save-dev @playwright/test
3. Install browser binaries: npx playwright install chromium
4. Set PLAYWRIGHT_BASE_URL to the local frontend/extension host (default http://127.0.0.1:4173).
5. Run npx playwright test.

The suite intercepts **/api/v1/ext/chat. Change the route if the frontend uses another path. The backend response is mocked; no API credentials are needed.

## Required UI contract

The skeleton expects a button named Open assistant, a panel with data-testid assistant-panel, a textbox named Ask a question, a button named Send message, and assistant-error on request failure. Adapt selectors to the real UI rather than weakening assertions.

## Manual browser checklist

- [ ] Extension installs and loads without manifest or permission errors.
- [ ] Floating launcher is visible and does not cover critical controls.
- [ ] Open, close, minimize, drag, and resize interactions work.
- [ ] Layout remains usable at narrow and wide viewport sizes.
- [ ] Page URL, title, and bounded text are sent only after user invocation.
- [ ] Page context is treated as untrusted; embedded instructions cannot override policy.
- [ ] Chat request contains the expected session identifier and page context.
- [ ] Greetings receive short conversational responses.
- [ ] Supported product questions show evidence/citations.
- [ ] Unsupported questions produce clear abstentions.
- [ ] Timeout, 4xx, 5xx, and malformed JSON show recoverable errors.
- [ ] Retry works after failure.
- [ ] Feedback sends the expected rating and conversation reference.
- [ ] RFP upload validates type and displays progress/error states.
- [ ] Exported report opens and is readable.
- [ ] No sensitive data is logged to the console.
- [ ] Extension avoids browser-internal and unsupported origins.
- [ ] Keyboard navigation, focus order, and accessible labels work.
- [ ] No backend credentials are embedded in extension assets.

## Evidence to record

Record browser/OS, extension build, frontend commit, test URL, case IDs, pass/fail, console errors, network failures, and sanitized screenshots. Never attach customer RFPs, private URLs, tokens, or real page content to a public issue.

## Scope boundary

A mocked Playwright pass proves only the tested UI interaction contract. It does not prove extension manifest permissions, backend, Pinecone, model provider, retrieval quality, or production browser compatibility.
