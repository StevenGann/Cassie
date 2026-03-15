# Cassie

**Repo:** [github.com/StevenGann/Cassie](https://github.com/StevenGann/Cassie)

A Docker-containerised AI companion bot designed for conversation and companionship with children. Cassie presents a warm, consistent persona, maintains her own sense of self, and communicates safely and age-appropriately.

Cassie is a sibling project to [Gregory](https://github.com/StevenGann/Gregory) and shares foundational patterns: multi-backend AI routing, REST API, Markdown notes, and a web debug UI. Cassie is simpler — her domain is conversation and emotional connection, not home automation.

## Features

- **Multi-backend AI:** Ollama (local), Claude (Anthropic), Gemini (Google) with intelligent routing
- **Persistent persona:** Immutable BASE-PERSONALITY + AI-maintained PERSONALITY notes
- **Child-safe censorship:** Mandatory content filter on every response
- **REST API:** Any app (voice, games) can connect
- **Notes system:** Cassie remembers things across conversations

## Quick Start

### Local development

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -e ".[dev]"
cp .env.example .env     # Edit API keys if using Claude/Gemini
uvicorn cassie.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

**From source (build locally):**
```bash
docker compose -f docker/docker-compose.yml up -d
```

**From published image (after CI has run on main):**
```bash
docker compose -f docker-compose.example.yml up -d
# Uses ghcr.io/stevengan/cassie:latest by default
```

Cassie will be at `http://localhost:8000`. API docs: `http://localhost:8000/docs`.

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Service identity |
| `/health` | GET | Health and provider status |
| `/users` | GET | List known users |
| `/users/{user_id}/chat` | POST | Send message, get response |

## Configuration

See `config.json.example` and `.env.example`. Key settings: `notes_path`, `persona_path`, `model_priority`, `OLLAMA_BASE_URL`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`.

## License

See project license file.
