---
name: minimax-web-search
description: Use when you need fresh web results through MiniMax Coding Plan Search API, especially for today's news, recent updates, fact checks, or Chinese-language search workflows powered by MINIMAX_API_KEY.
metadata:
  openclaw:
    requires:
      env:
        - MINIMAX_API_KEY
      anyBins:
        - python3
    primaryEnv: MINIMAX_API_KEY
    homepage: "https://platform.minimaxi.com"
---

# MiniMax Web Search

## Overview

Use this skill when the task needs up-to-date public web information through MiniMax Coding Plan Search API. The bundled script wraps the `/v1/coding_plan/search` endpoint, defaults to Chinese-friendly output, and is suitable for repeatable automation or local agent workflows.

Default markdown output is stabilized into two sections:

- search results (title, snippet, date, link)
- related searches

## When to Use

- The user asks for today's news, recent updates, current public coverage, or live fact checks.
- You want fresh web results routed through MiniMax with `MINIMAX_API_KEY`.
- You need a reusable local command for scripts, cron jobs, or other skills.
- The answer should prefer Chinese output, explicit dates, and source links.
- You need to compare or verify public web information before answering.

## When Not to Use

- `MINIMAX_API_KEY` is missing.
- The task is static and does not need current web information.
- You need browser automation, authenticated sessions, or site-specific interaction rather than search.

## Quick Start

1. Confirm `MINIMAX_API_KEY` is set.
2. Run the bundled script.
3. Summarize the returned results with explicit dates and source links.

Basic usage:

```bash
python3 scripts/minimax_web_search.py "今天有什么热点新闻"
```

English query:

```bash
python3 scripts/minimax_web_search.py "latest AI news today"
```

Structured JSON output:

```bash
python3 scripts/minimax_web_search.py "最新半导体政策" --format json
```

Dry run without network:

```bash
python3 scripts/minimax_web_search.py "今天的新能源汽车新闻" --dry-run
```

## Core Workflow

1. Rewrite the user request into a direct search question when needed. Prefer explicit entities, topics, and time windows. Aim for 3-5 keywords.
2. Run `scripts/minimax_web_search.py`.
3. If the script returns enough signal, summarize in Chinese unless the user asked for another language.
4. For relative-time prompts such as "today" or "recently", write absolute dates in the final answer.
5. If results are thin, try rephrasing with different keywords.

## Output Requirements

- Prefer concise summaries with links.
- Default markdown output should be stable and easy to scan: results then related searches.
- Preserve uncertainty when the search result is thin or conflicting.
- If sources are present, include them.
- Convert relative date language into explicit dates whenever possible.
- If the API result is insufficient, say so instead of inventing facts.

## Environment

- `MINIMAX_API_KEY`: Required. Your MiniMax platform API key.
- `MINIMAX_API_HOST`: Optional. Defaults to `https://api.minimaxi.com`. Use `https://api.minimax.io` for overseas.

## Files

- `scripts/minimax_web_search.py`: MiniMax Coding Plan search runner with retry, dry-run, and multiple output formats.
