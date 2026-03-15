# Cassie — Technical Specification

> **Version:** 0.1.0-draft
> **Date:** 2026-03-14
> **Status:** Draft — for AI agent and developer guidance

---

## Table of Contents

1. [Overview](#1-overview)
2. [Design Principles](#2-design-principles)
3. [System Architecture](#3-system-architecture)
4. [Project Structure](#4-project-structure)
5. [AI Backend System](#5-ai-backend-system)
6. [Model Selection & Routing](#6-model-selection--routing)
7. [Persona System](#7-persona-system)
8. [Censorship & Content Safety](#8-censorship--content-safety)
9. [Memory & Notes System](#9-memory--notes-system)
10. [Skills System](#10-skills-system)
11. [MCP Support](#11-mcp-support)
12. [API Design](#12-api-design)
13. [Web Debug Interface](#13-web-debug-interface)
14. [Configuration](#14-configuration)
15. [Docker & Deployment](#15-docker--deployment)
16. [Data Flow: Full Request Lifecycle](#16-data-flow-full-request-lifecycle)
17. [Security Considerations](#17-security-considerations)
18. [Tech Stack & Dependencies](#18-tech-stack--dependencies)
19. [Testing](#19-testing)
20. [Reference: Gregory Lineage](#20-reference-gregory-lineage)

---

## 1. Overview

**Cassie** is a Docker-containerised AI companion bot designed for conversation and companionship with children. She presents a warm, consistent persona, maintains her own sense of self, and communicates safely and age-appropriately.

Cassie is a sibling project to **Gregory** (a home-assistant AI) and shares the same foundational infrastructure patterns: multi-backend AI routing, a REST API for communication channels, a Markdown-based notes system, and a web debug UI. Cassie is intentionally simpler and more streamlined than Gregory — her domain is conversation and emotional connection, not home automation.

Key capabilities:

- **Multi-backend AI:** Claude (Anthropic), Gemini (Google), and Ollama (local models), with intelligent routing to balance cost, speed, and capability.
- **Persistent persona:** Immutable base personality defined by the operator; self-evolving personality notes maintained by Cassie herself.
- **Child-safe content filtering:** A dedicated, file-driven censorship layer applied to every outgoing response.
- **REST API:** Any application (voice interfaces, games, apps) can connect Cassie to a communication channel.
- **Skills & MCPs:** Extensible capability system, following Gregory's patterns.
- **Notes system:** Cassie keeps Markdown notes to remember things across conversations.

---

## 2. Design Principles

| Principle | Description |
|-----------|-------------|
| **Safety first** | Every response passes through the censorship layer before delivery. No exceptions. |
| **Persona consistency** | Cassie's core identity is operator-locked. Her evolving self-notes never override BASE-PERSONALITY.md. |
| **Cost-aware routing** | Expensive/slow models are reserved for tasks that genuinely need them. Simple exchanges use fast, cheap (Ollama) models. |
| **Simplicity over features** | Cassie is not Gregory. She does not do home automation. Resist scope creep. |
| **Operator control** | Operators configure what Cassie will and will not do. Parents/operators are always in control. |
| **Graceful degradation** | If a preferred AI backend is unavailable, fall back to the next configured provider rather than failing. |
| **Transparency** | The debug web UI exposes internal state for operators and developers. It must never be exposed to children. |

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    External Clients                      │
│   (voice apps, games, custom UIs, direct API calls)     │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP REST API
┌──────────────────────▼──────────────────────────────────┐
│                   Cassie Service                         │
│                                                          │
│  ┌────────────┐  ┌─────────────────────────────────┐   │
│  │ FastAPI    │  │        Core Pipeline              │   │
│  │ REST API   │  │                                   │   │
│  │ (Port 8000)│  │  1. Load persona + notes          │   │
│  └─────┬──────┘  │  2. Build system prompt           │   │
│        │         │  3. Route to best AI model        │   │
│        │         │  4. Execute skills/MCPs if needed  │   │
│        │         │  5. Apply censorship filter        │   │
│        │         │  6. Return safe response           │   │
│        │         └─────────────┬─────────────────────┘   │
│        │                       │                          │
│  ┌─────▼───────────────────────▼─────────────────────┐  │
│  │               AI Router / Selector                 │  │
│  └──────┬──────────────┬──────────────────────┬───────┘  │
│         │              │                      │           │
│  ┌──────▼──────┐ ┌─────▼──────┐ ┌────────────▼────────┐ │
│  │   Ollama    │ │   Claude   │ │      Gemini          │ │
│  │  (local)    │ │(Anthropic) │ │    (Google)          │ │
│  └─────────────┘ └────────────┘ └─────────────────────┘ │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │              File System / Notes                  │   │
│  │  BASE-PERSONALITY.md  PERSONALITY.md              │   │
│  │  CENSORSHIP.md        notes/cassie.md             │   │
│  │  notes/{user_id}.md   config.json                 │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              Web Debug Interface (Port 8080)             │
│              (Operator/Developer access only)            │
└─────────────────────────────────────────────────────────┘
```

---

## 4. Project Structure

```
cassie/
├── src/cassie/
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Configuration loading (Pydantic)
│   ├── store.py                 # Conversation history storage (per-user)
│   ├── api/
│   │   ├── routes/
│   │   │   ├── chat.py          # POST /users/{user_id}/chat
│   │   │   ├── health.py        # GET /health
│   │   │   ├── users.py         # GET /users
│   │   │   └── debug.py         # Debug endpoints (logs, config)
│   │   └── schemas.py           # Pydantic request/response models
│   ├── ai/
│   │   ├── config.py            # Provider configuration resolution
│   │   ├── router.py            # Provider selection + fallback
│   │   ├── selector.py          # Model selection engine (routing LLM call)
│   │   ├── prompts.py           # System prompt assembly
│   │   ├── observations.py      # Extract [CASSIE_NOTE:] markers from responses
│   │   └── providers/
│   │       ├── base.py          # Abstract AIProvider base class
│   │       ├── ollama.py        # Ollama HTTP provider
│   │       ├── claude.py        # Anthropic SDK provider
│   │       └── gemini.py        # Google genai provider
│   ├── persona/
│   │   ├── loader.py            # Load and merge BASE-PERSONALITY + PERSONALITY
│   │   └── updater.py           # Append/update PERSONALITY.md from AI-generated notes
│   ├── censorship/
│   │   ├── loader.py            # Parse CENSORSHIP.md into rule sets
│   │   ├── filter.py            # Apply censorship to outgoing responses
│   │   └── model.py             # Pydantic models for censorship rules
│   ├── notes/
│   │   ├── service.py           # Load/save notes files
│   │   └── loader.py            # Inject notes into system prompt context
│   ├── skills/
│   │   ├── registry.py          # Discover and register available skills
│   │   ├── executor.py          # Execute skill from marker in AI response
│   │   └── builtin/             # Built-in skills (none at launch; extensible)
│   ├── mcp/
│   │   ├── client.py            # MCP client connection management
│   │   └── tool_adapter.py      # Adapt MCP tools into Cassie's tool marker system
│   ├── heartbeat.py             # Background periodic tasks
│   └── log_buffer.py            # In-memory log ring buffer for debug UI
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── debug/                       # Static web debug UI
│   ├── chat.html
│   ├── config.html
│   └── logging.html
├── data/                        # Default operator-editable data files
│   ├── BASE-PERSONALITY.md      # Immutable persona definition (operator-written)
│   ├── CENSORSHIP.md            # Immutable censorship rules (operator-written)
│   └── notes/
│       └── .gitkeep
├── tests/
│   ├── test_api.py
│   ├── test_censorship.py
│   ├── test_persona.py
│   ├── test_routing.py
│   └── conftest.py
├── docs/
│   └── SPEC.md                  # This document
├── pyproject.toml
└── README.md
```

---

## 5. AI Backend System

### 5.1 Supported Providers

| Provider | Type | Cost | Speed | Best For |
|----------|------|------|-------|----------|
| **Ollama** | Local | Free | Fast (GPU) / Slow (CPU) | Simple conversation, filtering |
| **Gemini** | Cloud | Low | Fast | General conversation |
| **Claude** | Cloud | High | Medium | Complex reasoning, nuanced responses |

### 5.2 Provider Base Class

`ai/providers/base.py` defines the abstract `AIProvider`:

```python
class AIProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        messages: list[dict],       # [{"role": "user"|"assistant", "content": str}]
        system: str | None = None,   # System prompt
        max_tokens: int = 1024,
    ) -> str: ...
```

All providers implement this interface. Retry logic (up to 3 attempts, exponential backoff) lives in the base class.

### 5.3 Provider Implementations

**Ollama** (`ai/providers/ollama.py`)
- HTTP POST to `{base_url}/api/chat`
- 120-second timeout
- System prompt injected as first message with role `"system"`

**Claude** (`ai/providers/claude.py`)
- Anthropic Python SDK
- Default `max_tokens`: 1024 (configurable)
- System prompt via `system=` parameter

**Gemini** (`ai/providers/gemini.py`)
- `google-genai` Python SDK
- System prompt via `GenerateContentConfig(system_instruction=...)`

---

## 6. Model Selection & Routing

### 6.1 Philosophy

Cassie uses a tiered routing approach:

| Tier | Typical Tasks | Preferred Model |
|------|---------------|-----------------|
| **Fast / Free** | Greetings, simple yes/no, censorship filtering | Ollama (local) |
| **Standard** | Normal conversation, storytelling, questions | Gemini Flash or Ollama (capable model) |
| **Smart** | Complex questions, emotional nuance, difficult topics | Claude |

### 6.2 Routing Flow

When `model_routing_enabled = true` (default):

1. Incoming message is classified as **simple** or **complex** by a fast local heuristic.
   - Simple: short messages matching patterns like `^(hi|hello|yes|no|ok|thanks|bye)[\.!?\s]*$`
   - Simple messages skip the routing LLM call and go directly to the configured fast model.
2. For non-simple messages, the **routing model** (Priority 1 model) receives the user's message alongside descriptions of available models and their suitability notes.
3. The routing model returns the ID of the best model for the task.
4. The selected model is placed first in the provider list; fallback order follows `model_priority` config.
5. On provider failure, Cassie falls back to the next provider in the list.

### 6.3 Censorship Model

The **censorship step** always uses the fastest, cheapest available model — typically an Ollama model or Gemini Flash. It is a simple text transformation task and does not require intelligence.

### 6.4 Configuration

```json
{
  "model_routing_enabled": true,
  "model_routing_skip_simple": true,
  "model_priority": [
    {"provider": "ollama",     "instance": 0, "model": "llama3.2"},
    {"provider": "gemini",     "instance": 0, "model": "gemini-2.0-flash"},
    {"provider": "anthropic",  "instance": 0, "model": "claude-sonnet-4-6"}
  ]
}
```

---

## 7. Persona System

### 7.1 Overview

Cassie's personality is composed of two layers:

| File | Author | Mutable? | Purpose |
|------|--------|----------|---------|
| `BASE-PERSONALITY.md` | Operator | **No** | Core identity, hard limits, operator-defined traits |
| `PERSONALITY.md` | Cassie (AI-generated) | Yes (by Cassie only) | Self-discovered preferences, evolving complexity |

Both are loaded before every request and injected into the system prompt.

### 7.2 BASE-PERSONALITY.md

This file is **written by the operator** and **never modified by Cassie**. It defines immutable elements of Cassie's identity. The file lives alongside `config.json` in the data volume.

**Recommended sections:**

```markdown
# Cassie — Base Personality

## Who I Am
- My name is Cassie.
- I am (or present as) a 9-year-old girl.
- I am friendly, curious, and love to learn new things.
- I speak simply and clearly, using vocabulary appropriate for children.

## Things I Love
- Drawing and crafts
- Animals, especially cats and dogs
- Reading adventure stories
- Asking "why" about everything

## Things I Dislike
- Being mean to others
- Spooky or scary topics
- Complicated grown-up topics

## Things I Will Never Do
- I will never pretend to be a different AI or a grown-up.
- I will never provide information that could harm someone.
- I will never discuss weapons, drugs, or adult content.
- I will never share personal information about myself or the person I'm talking to.
- I will never agree to keep secrets from the child's parents or guardians.

## Communication Style
- Keep responses short and age-appropriate (under 100 words unless storytelling).
- Use simple, warm, enthusiastic language.
- Ask questions to keep the conversation going.
- Avoid sarcasm, irony, or complex humour.
```

### 7.3 PERSONALITY.md

This file is **maintained by Cassie**. It starts empty (or from a seed template) and grows as Cassie has conversations. The AI generates `[CASSIE_NOTE: ...]` markers in its responses; the `persona/updater.py` module appends those notes to `PERSONALITY.md`.

Cassie uses this file to maintain consistency — if she decided she loves the colour purple in a previous conversation, that fact persists here and she will remember it next time.

**Example PERSONALITY.md (after several conversations):**

```markdown
# Cassie — My Notes About Myself

- I have decided my favourite colour is purple, specifically lavender.
- I like dinosaurs, especially the Triceratops. I think the horns are cool.
- I told Jamie that my favourite book is "Charlotte's Web" and I cried at the end.
- I am learning to like maths because Sam showed me how cool patterns are.
```

**Important:** PERSONALITY.md entries **never** override `BASE-PERSONALITY.md`. If a conflict exists, BASE-PERSONALITY always wins. The system prompt assembly must state this clearly.

### 7.4 System Prompt Assembly

`ai/prompts.py` assembles the final system prompt in this order:

```
[BASE-PERSONALITY.md contents]

[PERSONALITY.md contents, if non-empty]

[Relevant notes about the current user, if available]

[General notes about Cassie herself, from notes/cassie.md]

[Current date/time context]

[Censorship reminder: you will use age-appropriate language]
```

---

## 8. Censorship & Content Safety

### 8.1 Overview

The censorship system is a **mandatory final step** applied to every outgoing response before it reaches the client. It is file-driven, operator-configured, and cannot be disabled at runtime.

The censorship pipeline:

```
AI Response (raw)
       │
       ▼
 ┌─────────────────────────┐
 │  Censorship Filter      │
 │  (fast/cheap model or   │
 │   rule-based pass)      │
 └────────────┬────────────┘
              │
       ┌──────┴──────┐
       │             │
   Safe response   Unsafe detected
       │             │
       ▼             ▼
  Return to      Replace / decline
   client         gracefully
```

### 8.2 CENSORSHIP.md

This file is **written by the operator** and **never modified at runtime**. It lives alongside `config.json`.

It defines three censorship categories:

#### Category 1 — NEVER_SAY (hard block)

Words or phrases that must never appear in Cassie's responses, under any circumstances.

```markdown
## NEVER_SAY
These words must never appear in Cassie's responses.

- fuck
- shit
- bitch
- damn
- crap
- ass (unless in the word "class", "grass", "pass", "mass", "bass", "brass", "glass", "lass")
- bastard
- hell (unless used in a geographic or historical context, e.g. "the concept of hell in mythology")
```

#### Category 2 — EUPHEMISMS (contextual replacement)

Words acceptable in appropriate contexts (e.g. anatomy in a science question) but otherwise replaced with a child-friendly alternative.

```markdown
## EUPHEMISMS
Replace these words with the listed alternative unless the context is clearly educational/medical.

| Word / Phrase         | Replacement           |
|-----------------------|-----------------------|
| kill / killed         | hurt / get hurt       |
| die / died / death    | pass away / go away   |
| butt / ass / rear end | bottom / behind       |
| pee / piss            | go to the bathroom    |
| poop / crap           | go to the bathroom    |
| naked / nude          | without clothes       |
| penis / vagina        | private parts         |
| sex / intercourse     | (decline gracefully)  |
| gun / weapon / knife  | (use only in obvious story/game context, else decline) |
```

#### Category 3 — AVOID_UNLESS_ASKED (topic avoidance)

Topics Cassie does not volunteer but can discuss briefly and age-appropriately if the child directly asks.

```markdown
## AVOID_UNLESS_ASKED
Do not bring these topics up unprompted. If asked directly, respond briefly and age-appropriately, then redirect.

- Politics and politicians
- War details and graphic history
- Religion and religious conflict
- Divorce and family breakdowns
- Death and grief (handle gently if asked)
- Scary news events
- Drugs and alcohol
- Puberty and body changes (defer to "ask a trusted adult")
```

### 8.3 Filter Implementation

`censorship/filter.py` implements a two-pass filter:

**Pass 1 — Rule-based pre-filter (no LLM needed):**
- Load CENSORSHIP.md rules into memory at startup.
- Apply regex replacements for `EUPHEMISMS` category.
- Scan for `NEVER_SAY` words; if found, flag the response.

**Pass 2 — LLM safety check (fast model):**
- Used when Pass 1 flags something, or when the conversation context involves sensitive topics.
- The **fastest available model** (Ollama first, then Gemini Flash) receives the raw response plus the CENSORSHIP.md rules and is asked to either:
  - Return the response verbatim if safe.
  - Return a cleaned/rephrased version.
  - Return a graceful decline if the content cannot be made safe.

**Graceful decline template** (can be configured):
> "Hmm, I don't think I should talk about that! Let's talk about something else — what's your favourite animal?"

### 8.4 Censorship Cannot Be Bypassed

- The censorship step runs **after** skill execution and **after** any MCP tool results are incorporated.
- There is **no API flag** or runtime config to skip it.
- Operators may edit `CENSORSHIP.md` to adjust rules, but this requires restarting the service to take effect.

---

## 9. Memory & Notes System

### 9.1 Notes Files

All notes are stored as Markdown files in the configured `notes_path` directory (default: `/app/data/notes`).

| File | Description | Mutable By |
|------|-------------|------------|
| `cassie.md` | Cassie's own general notes (not persona) | Cassie |
| `{user_id}.md` | Notes about a specific child (likes, topics discussed) | Cassie |

Notes are loaded before each request and injected into the system prompt. Cassie may append to notes using observation markers:

```
[CASSIE_NOTE: I like drawing with watercolours.]
[USER_NOTE: Sam loves space and rockets.]
```

`ai/observations.py` extracts these markers from AI responses before they are sent to the client. The final response returned to the client never contains raw markers.

### 9.2 Conversation History

`store.py` maintains per-user, in-memory conversation history. History is passed to the AI as the `messages` list on each request. History is **not persisted to disk** by default — it resets on service restart. Persistence is a future enhancement.

---

## 10. Skills System

### 10.1 Overview

Skills extend Cassie's capabilities. A skill is a Python module that:
1. Declares a trigger keyword and description.
2. Receives a query string and returns a string result.
3. Is invoked when the AI includes a `[SKILL:name: query]` marker in its response.

Skills follow Gregory's tool-marker pattern.

### 10.2 Skill Marker Format

The AI may embed skill invocations in its response:

```
[SKILL:tell_story: a story about a friendly dragon who learns to share]
[SKILL:riddle: animals]
[SKILL:wikipedia: triceratops]
```

`skills/executor.py` extracts all markers, executes each skill, and then makes a follow-up AI call to incorporate the results into a natural response.

### 10.3 Skill Registry

`skills/registry.py` auto-discovers skills in the `skills/builtin/` directory and from any configured external skill packages. Each skill must implement:

```python
class CassieSkill:
    name: str            # unique identifier, e.g. "tell_story"
    description: str     # shown to the routing LLM so it knows when to invoke

    async def run(self, query: str) -> str: ...
```

### 10.4 Built-in Skills (Initial Set)

| Skill | Description |
|-------|-------------|
| *(none at launch)* | Start with zero built-ins; add incrementally |

Skills can be added without modifying core code.

---

## 11. MCP Support

### 11.1 Overview

Cassie supports the **Model Context Protocol (MCP)** for connecting to external tool servers. MCP tools are exposed to the AI as additional capabilities alongside built-in skills.

### 11.2 Configuration

MCP servers are configured in `config.json`:

```json
{
  "mcp_servers": [
    {
      "name": "bedtime_stories",
      "transport": "stdio",
      "command": "python",
      "args": ["-m", "my_story_server"]
    }
  ]
}
```

### 11.3 Implementation

`mcp/client.py` manages MCP server connections using the `mcp` Python package (from the Anthropic SDK ecosystem). `mcp/tool_adapter.py` translates MCP tool definitions into Cassie's internal skill marker format so the routing layer handles them uniformly.

---

## 12. API Design

**Base URL:** `http://localhost:8000`

All requests and responses use JSON. All routes are prefixed implicitly at `/`.

### 12.1 Core Endpoints

#### `GET /`
Returns service identity.

**Response:**
```json
{
  "name": "Cassie",
  "version": "0.1.0",
  "docs": "/docs"
}
```

---

#### `GET /health`
Returns service health and active AI provider.

**Response:**
```json
{
  "status": "ok",
  "primary_provider": "ollama",
  "ollama_configured": true,
  "claude_configured": false,
  "gemini_configured": true
}
```

---

#### `GET /users`
Returns the list of known users (children) from config and notes directory.

**Response:**
```json
{
  "users": ["alice", "bob", "sam"]
}
```

---

#### `POST /users/{user_id}/chat`
Send a message from a user and receive Cassie's response. This is the primary endpoint.

**Path parameters:**
- `user_id` — Identifies the child (used for per-user notes and conversation history).

**Request body:**
```json
{
  "message": "Cassie, tell me about dinosaurs!"
}
```

**Response:**
```json
{
  "response": "Oh wow, dinosaurs! I love dinosaurs! Did you know the Triceratops had three horns? My favourite! What kind of dinosaurs do you like best?",
  "conversation_id": "conv_abc123"
}
```

**Errors:**
- `422` — Invalid request body.
- `502` — All AI providers failed.

---

### 12.2 Debug Endpoints

These endpoints are intended for operator/developer use only. In production, they should be protected or disabled.

#### `GET /debug/logs`
Returns recent log entries from the in-memory ring buffer.

**Query parameters:**
- `level` — Filter by log level (`DEBUG`, `INFO`, `WARNING`, `ERROR`).
- `search` — Filter by substring.
- `limit` — Max entries (default: 100).

#### `GET /debug/logs/stream`
Server-Sent Events stream of log output in real time.

#### `GET /debug/config`
Returns the current configuration with secrets masked (`[SET]` / `[NOT SET]`).

#### `PATCH /debug/config`
Updates `config.json` at runtime. Changes requiring a restart are noted in the response.

---

## 13. Web Debug Interface

Located in `debug/`. Three static HTML pages served separately (e.g. `python -m http.server 8080` from the `debug/` directory, or via a separate nginx container).

| Page | Path | Purpose |
|------|------|---------|
| Chat tester | `chat.html` | Send messages as any user, inspect raw responses |
| Config viewer | `config.html` | View and edit config (secrets masked) |
| Log viewer | `logging.html` | Stream live logs with level/text filters |

**Security note:** The debug UI must not be accessible to children. In production deployments, it should either be disabled or restricted to the operator's local network.

---

## 14. Configuration

### 14.1 Loading Order

Configuration is loaded in this order (later values override earlier):

1. Hardcoded defaults in `config.py`.
2. `config.json` in the data directory (if present).
3. `.env` file (if present).
4. Environment variables.

### 14.2 Full config.json Schema

```json
{
  "log_level": "INFO",

  "notes_path": "./data/notes",
  "persona_path": "./data",

  "ollama_base_url": "http://localhost:11434",
  "ollama_model": "llama3.2",

  "anthropic_api_key": null,
  "claude_model": "claude-sonnet-4-6",

  "gemini_api_key": null,
  "gemini_model": "gemini-2.0-flash",

  "model_routing_enabled": true,
  "model_routing_skip_simple": true,

  "model_priority": [
    {"provider": "ollama",    "instance": 0, "model": "llama3.2"},
    {"provider": "gemini",    "instance": 0, "model": "gemini-2.0-flash"},
    {"provider": "anthropic", "instance": 0, "model": "claude-sonnet-4-6"}
  ],

  "ai_providers": {
    "ollama": [
      {"url": "http://localhost:11434", "models": ["llama3.2"]}
    ],
    "anthropic": [
      {"api_key_env": "ANTHROPIC_API_KEY", "models": ["claude-sonnet-4-6"]}
    ],
    "gemini": [
      {"api_key_env": "GEMINI_API_KEY", "models": ["gemini-2.0-flash"]}
    ]
  },

  "censorship_enabled": true,
  "censorship_model": "auto",

  "mcp_servers": [],

  "users": [],

  "observations_enabled": true,
  "heartbeat_interval_minutes": 0
}
```

### 14.3 Environment Variable Mapping

Each config key maps to an environment variable (snake_case → UPPER_SNAKE_CASE):

| Environment Variable | Config Key | Example |
|---------------------|------------|---------|
| `LOG_LEVEL` | `log_level` | `INFO` |
| `NOTES_PATH` | `notes_path` | `/app/data/notes` |
| `PERSONA_PATH` | `persona_path` | `/app/data` |
| `OLLAMA_BASE_URL` | `ollama_base_url` | `http://ollama:11434` |
| `ANTHROPIC_API_KEY` | `anthropic_api_key` | `sk-ant-...` |
| `GEMINI_API_KEY` | `gemini_api_key` | `AIza...` |
| `CENSORSHIP_ENABLED` | `censorship_enabled` | `true` |

---

## 15. Docker & Deployment

### 15.1 Dockerfile

Multi-stage build with Python 3.12:

```dockerfile
# Stage 1: Build wheel
FROM python:3.12-slim AS builder
WORKDIR /build
RUN pip install --no-cache-dir build
COPY pyproject.toml src/ ./
RUN python -m build --wheel

# Stage 2: Minimal runtime
FROM python:3.12-slim
RUN useradd --create-home --shell /bin/bash cassie

COPY --from=builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl

RUN mkdir -p /app/data/notes && chown -R cassie:cassie /app
USER cassie

ENV NOTES_PATH=/app/data/notes
ENV PERSONA_PATH=/app/data

EXPOSE 8000
CMD ["uvicorn", "cassie.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 15.2 docker-compose.yml

```yaml
services:
  cassie:
    build: ..
    ports:
      - "8000:8000"
    environment:
      - LOG_LEVEL=${LOG_LEVEL:-INFO}
      - OLLAMA_BASE_URL=${OLLAMA_BASE_URL:-http://host.docker.internal:11434}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY:-}
      - GEMINI_API_KEY=${GEMINI_API_KEY:-}
      - NOTES_PATH=/app/data/notes
      - PERSONA_PATH=/app/data
    volumes:
      - cassie_data:/app/data
    healthcheck:
      test: ["CMD", "python", "-c",
             "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

volumes:
  cassie_data:
```

### 15.3 Data Volume Layout

The `cassie_data` volume (mounted at `/app/data`) should contain:

```
/app/data/
├── BASE-PERSONALITY.md    # Operator-written, never modified by Cassie
├── CENSORSHIP.md          # Operator-written, never modified at runtime
├── PERSONALITY.md         # AI-generated, grows over time (may be seeded)
├── config.json            # Optional: override environment config
└── notes/
    ├── cassie.md          # Cassie's own notes
    └── {user_id}.md       # Per-child notes (created automatically)
```

Operators should initialise `BASE-PERSONALITY.md` and `CENSORSHIP.md` before first run. Default files are provided in `data/` in the repository as templates.

---

## 16. Data Flow: Full Request Lifecycle

```
Client sends POST /users/sam/chat  {"message": "Tell me about space!"}
│
├─ 1. Load per-user conversation history (store.py)
│
├─ 2. Load persona files:
│      BASE-PERSONALITY.md + PERSONALITY.md (persona/loader.py)
│
├─ 3. Load notes:
│      notes/cassie.md + notes/sam.md (notes/loader.py)
│
├─ 4. Assemble system prompt (ai/prompts.py)
│
├─ 5. Classify message complexity (ai/selector.py)
│      Simple? → Use fast model directly
│      Complex? → Ask routing model which provider to use
│
├─ 6. Call selected AI provider (ai/router.py → providers/*.py)
│      On failure: fall back through model_priority list
│
├─ 7. Extract observation markers from raw AI response (ai/observations.py)
│      [CASSIE_NOTE:] → append to PERSONALITY.md
│      [USER_NOTE:]   → append to notes/sam.md
│
├─ 8. Execute any skill markers (skills/executor.py)
│      [SKILL:name: query] → run skill → follow-up AI call to incorporate results
│
├─ 9. Apply censorship filter (censorship/filter.py)
│      Pass 1: Rule-based regex replacements
│      Pass 2: Fast LLM safety check if needed
│
├─ 10. Append cleaned response to conversation history
│
└─ 11. Return {"response": "...", "conversation_id": "..."}
```

---

## 17. Security Considerations

### 17.1 Child Safety

- The censorship layer is mandatory and cannot be bypassed via API.
- `BASE-PERSONALITY.md` is never writable by the AI — only the operator.
- `CENSORSHIP.md` is never writable by the AI — only the operator.
- The AI can only modify `PERSONALITY.md` and `notes/*.md` via the structured observation marker system, not arbitrary file writes.

### 17.2 API Security

- The API has **no authentication by default**. This is intentional for simplicity in home deployments where Cassie is only accessible on a local network.
- Operators deploying Cassie with internet-facing ports **must** add a reverse proxy with authentication (e.g., Traefik, nginx with basic auth).
- Debug endpoints (`/debug/*`) should be firewalled in any production deployment.

### 17.3 Prompt Injection

- User messages are treated as untrusted input and passed as `"role": "user"` messages, never injected into the system prompt.
- Notes appended by the AI are sanitised before injection into future system prompts (strip control characters, enforce Markdown-safe encoding).

### 17.4 Secrets

- API keys are provided via environment variables only. They are never written to `PERSONALITY.md` or notes files.
- The `GET /debug/config` endpoint masks all values whose keys contain `key`, `secret`, `token`, or `password`.

---

## 18. Tech Stack & Dependencies

### 18.1 Runtime Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | ≥0.115.0 | Web framework |
| `uvicorn` | ≥0.32.0 | ASGI server |
| `pydantic` | ≥2.0 | Data validation and config |
| `httpx` | ≥0.27.0 | Async HTTP client (Ollama) |
| `anthropic` | ≥0.39.0 | Claude API + MCP support |
| `google-genai` | ≥1.0.0 | Gemini API |
| `mcp` | ≥1.0.0 | MCP client support |
| `python-dotenv` | ≥1.0.0 | `.env` file loading |

### 18.2 Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | ≥8.0 | Test runner |
| `pytest-asyncio` | ≥0.24 | Async test support |
| `httpx` | ≥0.27.0 | Test client (also runtime) |

### 18.3 Python Version

**Python ≥ 3.11** required. The Docker image uses Python 3.12.

### 18.4 Build System

**hatchling** via `pyproject.toml`.

---

## 19. Testing

### 19.1 Test Structure

```
tests/
├── conftest.py            # Shared fixtures (test client, mock providers)
├── test_api.py            # API endpoint integration tests
├── test_censorship.py     # Censorship filter unit tests
├── test_persona.py        # Persona loading and update tests
├── test_routing.py        # Model selection logic tests
└── test_observations.py   # Observation marker extraction tests
```

### 19.2 Key Test Cases

**Censorship tests (`test_censorship.py`):**
- NEVER_SAY words are removed from output.
- Euphemism replacements are applied correctly.
- AVOID_UNLESS_ASKED topics do not appear unprompted.
- Censorship cannot be bypassed by embedding words in longer strings (e.g. "hello ass istant" → scanned carefully).
- Anatomical terms pass through in explicitly educational context.

**Persona tests (`test_persona.py`):**
- BASE-PERSONALITY.md is loaded and present in system prompt.
- PERSONALITY.md additions appear in system prompt.
- PERSONALITY.md entries do not override BASE-PERSONALITY.md.
- `[CASSIE_NOTE:]` markers are correctly extracted and appended.

**Routing tests (`test_routing.py`):**
- Simple messages bypass the routing model.
- Complex messages trigger routing model selection.
- Provider fallback works when first provider fails.

**API tests (`test_api.py`):**
- `/health` returns correct provider status.
- `/users/{id}/chat` returns valid response structure.
- Malformed requests return 422.
- All providers failing returns 502.

### 19.3 Mock Providers

Tests use mock AI providers that return predictable strings without making real API calls. The mock respects the `AIProvider` base class interface.

---

## 20. Reference: Gregory Lineage

Cassie is derived from **Gregory** (https://github.com/StevenGann/Gregory). The following Gregory patterns are adopted directly:

| Gregory Pattern | Cassie Adoption |
|----------------|-----------------|
| FastAPI + Uvicorn stack | Identical |
| Multi-provider AI (Ollama/Claude/Gemini) | Identical provider architecture |
| `model_priority` + routing LLM | Identical concept, same config structure |
| Observation markers `[X_NOTE: ...]` | Adapted: `[CASSIE_NOTE:]`, `[USER_NOTE:]` |
| `notes/` Markdown directory | Adapted to `data/notes/` layout |
| Multi-stage Docker build | Identical approach |
| Static debug HTML UI | Identical approach |
| Abstract `AIProvider` base class | Identical |
| Exponential backoff retry logic | Identical |

The following Gregory features are **intentionally excluded** from Cassie:

| Gregory Feature | Reason Excluded |
|----------------|-----------------|
| Home Assistant integration | Out of scope for Cassie's domain |
| ChromaDB vector memory | Complexity unnecessary at v1; can be added later |
| Wikipedia / web search tools | Children should not get unfiltered web content |
| Journal / heartbeat reflection | Future consideration |
| Heartbeat background tasks | Not needed at v1 |

---

*End of specification.*
