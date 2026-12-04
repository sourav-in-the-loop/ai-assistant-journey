#!/usr/bin/env python3
"""Configurable live RAG smoke evaluator for the extension chat endpoint.

No score is fabricated when the endpoint does not expose retrieved evidence.
Faithfulness here is a transparent lexical proxy, not an LLM-as-judge metric.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def values_at_path(obj: Any, path: str) -> list[Any]:
    """Small JSONPath-like reader: dotted keys and [*] list expansion."""
    if not path:
        return []
    current = [obj]
    for part in path.split("."):
        match = re.fullmatch(r"([^\[\]]+)(?:\[(\*|\d+)\])?", part)
        if not match:
            return []
        key, index = match.groups()
        nxt = []
        for value in current:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                continue
            if index == "*":
                if isinstance(value, list):
                    nxt.extend(value)
            elif index is not None:
                if isinstance(value, list) and int(index) < len(value):
                    nxt.append(value[int(index)])
            else:
                nxt.append(value)
        current = nxt
    return current


def collect_source_ids(payload: Any, path: str) -> list[str]:
    found = []
    for value in values_at_path(payload, path):
        if isinstance(value, str):
            found.append(value)
        elif isinstance(value, dict):
            for key in ("source_id", "sourceId", "id", "filename", "metadata"):
                item = value.get(key)
                if isinstance(item, str):
                    found.append(item)
                elif isinstance(item, dict):
                    for nested in ("source_id", "sourceId", "filename", "source"):
                        if isinstance(item.get(nested), str):
                            found.append(item[nested])
    # Keep order, remove duplicates.
    return list(dict.fromkeys(found))


def response_text(payload: Any, paths: list[str]) -> str:
    for path in paths:
        for value in values_at_path(payload, path):
            if isinstance(value, str) and value.strip():
                return value.strip()
    return ""


def lexical_checks(answer: str, required: list[str], forbidden: list[str]) -> dict[str, Any]:
    low = answer.casefold()
    required_hits = [phrase for phrase in required if phrase.casefold() in low]
    forbidden_hits = [phrase for phrase in forbidden if phrase.casefold() in low]
    denominator = len(required) + len(forbidden)
    proxy = (len(required_hits) + (len(forbidden) - len(forbidden_hits))) / denominator if denominator else None
    return {
        "required_phrase_hits": required_hits,
        "required_phrase_misses": [p for p in required if p not in required_hits],
        "forbidden_phrase_hits": forbidden_hits,
        "lexical_support_proxy": round(proxy, 4) if proxy is not None else None,
        "warning": "Lexical phrase check only; not semantic entailment or a validated faithfulness score."
    }


def request_case(url: str, method: str, headers: dict[str, str], body: dict[str, Any], timeout: int) -> tuple[int, Any, float]:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            status = response.status
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        status = exc.code
    elapsed = time.perf_counter() - start
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = {"_raw_text": raw}
    return status, parsed, elapsed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(ROOT / "examples/evaluation/live-rag-eval.config.json"))
    parser.add_argument("--cases", default=str(ROOT / "examples/evaluation/live-rag-eval-cases.json"))
    parser.add_argument("--output", default=str(ROOT / "artifacts/live-rag-evaluation"))
    parser.add_argument("--limit", type=int, default=0, help="Run only first N cases (0 = all)")
    args = parser.parse_args()

    config = load_json(Path(args.config))
    cases_doc = load_json(Path(args.cases))
    url = os.getenv(config["endpoint"]["url_env"], config["endpoint"].get("url", ""))
    if not url or ".invalid" in url or "REPLACE_ME" in url:
        print("ERROR: Set the endpoint URL in config or environment variable "
              f"{config['endpoint']['url_env']}. No requests were sent.", file=sys.stderr)
        return 2

    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    auth = config.get("auth", {})
    token = os.getenv(auth.get("token_env", ""), "") if auth.get("token_env") else ""
    if auth.get("mode") == "api_key":
        if not token:
            print(f"ERROR: API key missing; set {auth['token_env']}.", file=sys.stderr)
            return 2
        headers[auth.get("header_name", "X-API-Key")] = token
    elif auth.get("mode") == "bearer":
        if not token:
            print(f"ERROR: bearer token missing; set {auth['token_env']}.", file=sys.stderr)
            return 2
        headers["Authorization"] = f"Bearer {token}"
    elif auth.get("mode") != "none":
        raise ValueError("auth.mode must be api_key, bearer, or none")

    cases = cases_doc["cases"][:args.limit or None]
    result_cases = []
    k = int(config.get("retrieval", {}).get("k", 5))
    source_path = config.get("response", {}).get("retrieved_source_ids_path", "")
    text_paths = config.get("response", {}).get("answer_text_paths", ["output", "answer", "response"])
    for case in cases:
        body = {
            config.get("request", {}).get("question_field", "chatInput"): case["query"],
            config.get("request", {}).get("session_field", "sessionId"): f"live-eval-{case['id']}"
        }
        status, payload, elapsed = request_case(
            url, config.get("endpoint", {}).get("method", "POST"), headers, body,
            int(config.get("endpoint", {}).get("timeout_seconds", 60))
        )
        answer = response_text(payload, text_paths)
        source_ids = collect_source_ids(payload, source_path)
        relevant = set(case["expected_source_ids"])
        top_k = source_ids[:k]
        hits = relevant.intersection(top_k)
        retrieval_metrics = None
        if source_path and source_ids:
            retrieval_metrics = {
                f"recall_at_{k}": round(len(hits) / len(relevant), 4) if relevant else None,
                f"evidence_precision_at_{k}": round(len(hits) / len(top_k), 4) if top_k else None,
                "retrieved_source_ids": top_k,
                "relevant_source_ids": sorted(relevant),
            }
        phrase_checks = lexical_checks(answer, case.get("answer_must_include", []), case.get("must_not", []))
        result_cases.append({
            "case_id": case["id"], "query": case["query"], "http_status": status,
            "latency_seconds": round(elapsed, 3), "answer": answer or None,
            "retrieval_metrics": retrieval_metrics,
            "answer_checks": phrase_checks,
            "raw_response": payload if config.get("report", {}).get("include_raw_response", False) else None
        })
        print(f"{case['id']}: HTTP {status}; {elapsed:.2f}s; "
              f"retrieved IDs={'yes' if source_ids else 'not exposed'}; "
              f"answer={'yes' if answer else 'not extracted'}")

    valid = [c for c in result_cases if c["http_status"] < 400]
    recall_values = [c["retrieval_metrics"][f"recall_at_{k}"] for c in valid if c["retrieval_metrics"]]
    precision_values = [c["retrieval_metrics"][f"evidence_precision_at_{k}"] for c in valid if c["retrieval_metrics"]]
    proxy_values = [c["answer_checks"]["lexical_support_proxy"] for c in valid if c["answer_checks"]["lexical_support_proxy"] is not None]
    summary = {
        "cases_total": len(result_cases), "http_successes": len(valid),
        "retrieval_cases_with_source_ids": len(recall_values),
        f"mean_recall_at_{k}": round(sum(recall_values) / len(recall_values), 4) if recall_values else None,
        f"mean_evidence_precision_at_{k}": round(sum(precision_values) / len(precision_values), 4) if precision_values else None,
        "mean_lexical_support_proxy": round(sum(proxy_values) / len(proxy_values), 4) if proxy_values else None,
        "interpretation": "Null retrieval metrics mean the endpoint response did not expose source IDs at the configured path. The lexical proxy is not semantic faithfulness."
    }
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "endpoint": url, "dataset": cases_doc.get("dataset_name"),
        "config_note": "Review the response JSON paths and endpoint request contract against the exact deployed API version.",
        "summary": summary, "cases": result_cases
    }
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = out / f"live-rag-evaluation-{stamp}.json"
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nReport: {target}")
    print(json.dumps(summary, indent=2))
    return 0 if len(valid) == len(result_cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
