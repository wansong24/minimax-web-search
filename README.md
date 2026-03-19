# MiniMax Web Search Skill

基于 [MiniMax Coding Plan](https://platform.minimaxi.com) 搜索 API 的 [OpenClaw](https://docs.openclaw.ai) 搜索技能。

## 功能

- 调用 MiniMax `/v1/coding_plan/search` 端点进行实时网页搜索
- 支持 markdown、JSON、raw 三种输出格式
- 内置重试机制和超时控制
- 支持 dry-run 模式（不发送网络请求）
- 中文友好输出

## 前置条件

- Python 3.10+
- MiniMax Coding Plan Token（[申请地址](https://platform.minimaxi.com)）

## 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `MINIMAX_API_KEY` | 是 | MiniMax 平台 API Key |
| `MINIMAX_API_HOST` | 否 | API 地址，默认 `https://api.minimaxi.com`，海外用 `https://api.minimax.io` |

## 使用方法

### 基本搜索

```bash
python3 scripts/minimax_web_search.py "今天有什么热点新闻"
```

### JSON 输出

```bash
python3 scripts/minimax_web_search.py "最新AI新闻" --format json
```

### Dry Run

```bash
python3 scripts/minimax_web_search.py "测试查询" --dry-run
```

### 完整参数

```
usage: minimax_web_search.py [-h] [--api-host API_HOST] [--api-key API_KEY]
                              [--format {markdown,json,raw}] [--timeout TIMEOUT]
                              [--retries RETRIES] [--retry-delay RETRY_DELAY]
                              [--dry-run]
                              query
```

## 在 OpenClaw 中使用

1. 将本目录放入 `~/.openclaw/workspace/skills/minimax-web-search/`
2. 在 `~/.openclaw/.env` 中添加：
   ```
   MINIMAX_API_KEY=你的key
   MINIMAX_API_HOST=https://api.minimaxi.com
   ```
3. 智能体会自动识别并调用此技能进行网页搜索

## 版本

- `2026.03.19` — 初始版本

## 许可

MIT
