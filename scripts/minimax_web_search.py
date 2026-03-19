#!/usr/bin/env python3
"""
MiniMax Coding Plan web search runner.

Uses the /v1/coding_plan/search endpoint.
Returns markdown-friendly output in Chinese-oriented style.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any

DEFAULT_API_HOST = "https://api.minimaxi.com"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Search the public web through MiniMax Coding Plan API.",
    )
    parser.add_argument("query", help="Search query.")
    parser.add_argument(
        "--api-host",
        default=os.getenv("MINIMAX_API_HOST", DEFAULT_API_HOST),
        help="MiniMax API host. Defaults to MINIMAX_API_HOST or %(default)s.",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("MINIMAX_API_KEY"),
        help="MiniMax API key. Defaults to MINIMAX_API_KEY.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json", "raw"),
        default="markdown",
        help="Output format. Defaults to %(default)s.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds. Defaults to %(default)s.",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Retry transient failures this many times. Defaults to %(default)s.",
    )
    parser.add_argument(
        "--retry-delay",
        type=float,
        default=1.0,
        help="Seconds between retries. Defaults to %(default)s.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the request payload and exit.",
    )
    return parser.parse_args()


def execute_search(api_host: str, api_key: str, query: str, timeout: int) -> dict[str, Any]:
    url = f"{api_host.rstrip('/')}/v1/coding_plan/search"
    payload = json.dumps({"q": query}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def is_retryable(code: int) -> bool:
    return code in (408, 429, 500, 502, 503, 504)


def normalize(response: dict[str, Any], query: str) -> dict[str, Any]:
    organic = response.get("organic") or []
    sources = []
    for item in organic:
        if not isinstance(item, dict):
            continue
        link = item.get("link") or item.get("url") or ""
        title = item.get("title") or link
        snippet = item.get("snippet") or ""
        date = item.get("date") or ""
        sources.append({"title": title, "url": link, "snippet": snippet, "date": date})

    related = []
    for r in response.get("related_searches") or []:
        if isinstance(r, dict) and r.get("query"):
            related.append(r["query"])

    return {
        "query": query,
        "title": query or "MiniMax Web Search",
        "sources": sources,
        "related": related,
        "raw": response,
    }


def print_markdown(normalized: dict[str, Any]) -> None:
    title = normalized.get("title") or "MiniMax Web Search"
    sources = normalized.get("sources") or []
    related = normalized.get("related") or []

    print(f"# {title}\n")
    print("## 搜索结果\n")
    if sources:
        for i, s in enumerate(sources, 1):
            print(f"### {i}. {s.get('title', 'Untitled')}")
            if s.get("date"):
                print(f"日期: {s['date']}")
            if s.get("snippet"):
                print(f"\n{s['snippet']}")
            if s.get("url"):
                print(f"\n链接: {s['url']}")
            print()
    else:
        print("未返回搜索结果。")

    if related:
        print("## 相关搜索\n")
        for q in related:
            print(f"- {q}")


def main() -> int:
    args = parse_args()

    if args.dry_run:
        print(json.dumps({"q": args.query}, ensure_ascii=False, indent=2))
        return 0

    if not args.api_key:
        print("MINIMAX_API_KEY is required. Set MINIMAX_API_KEY or pass --api-key.", file=sys.stderr)
        return 2

    retries_left = max(args.retries, 0)
    while True:
        try:
            response = execute_search(args.api_host, args.api_key, args.query, args.timeout)
            break
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if retries_left > 0 and is_retryable(exc.code):
                print(f"HTTP {exc.code}; retrying in {args.retry_delay:g}s ({retries_left} left).", file=sys.stderr)
                retries_left -= 1
                time.sleep(max(args.retry_delay, 0))
                continue
            print(f"HTTP {exc.code}: {body}", file=sys.stderr)
            return 1
        except urllib.error.URLError as exc:
            if retries_left > 0:
                print(f"Network error: {exc}. Retrying ({retries_left} left).", file=sys.stderr)
                retries_left -= 1
                time.sleep(max(args.retry_delay, 0))
                continue
            print(f"Network error: {exc}", file=sys.stderr)
            return 1
        except json.JSONDecodeError as exc:
            print(f"Invalid JSON response: {exc}", file=sys.stderr)
            return 1

    # Check API-level error
    base_resp = response.get("base_resp", {})
    if base_resp.get("status_code", 0) != 0:
        print(f"API error: {base_resp.get('status_msg', 'unknown')}", file=sys.stderr)
        return 1

    normalized = normalize(response, args.query)

    if args.format == "raw":
        print(json.dumps(response, ensure_ascii=False, indent=2))
    elif args.format == "json":
        print(json.dumps(normalized, ensure_ascii=False, indent=2))
    else:
        print_markdown(normalized)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
