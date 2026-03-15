"""Debug endpoints - operator/developer only."""

import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException

from cassie.api.schemas import ChatRequest, DebugChatResponse
from cassie.config import get_settings
from cassie.log_buffer import get_logs
from cassie.store import append, get_conversation_id, get_history

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/debug", tags=["debug"])


@router.get("/logs")
async def debug_logs(level: str | None = None, search: str | None = None, limit: int = 100) -> dict:
    """Return recent log entries from the ring buffer."""
    entries = get_logs(level=level, search=search, limit=limit)
    return {"logs": entries}


@router.get("/logs/stream")
async def debug_logs_stream():
    """SSE stream of logs (placeholder - would need async generator)."""
    return {"message": "Use /debug/logs with polling for now"}


@router.get("/config")
async def debug_config() -> dict:
    """Return current config with secrets masked."""
    s = get_settings()
    d = s.model_dump()
    for k in list(d):
        if any(x in k.lower() for x in ["key", "secret", "token", "password"]):
            d[k] = "[SET]" if d.get(k) else "[NOT SET]"
    return d


@router.patch("/config")
async def debug_config_patch() -> dict:
    """Update config at runtime (placeholder)."""
    return {"message": "Runtime config updates not implemented"}


@router.post("/users/{user_id}/chat", response_model=DebugChatResponse)
async def debug_chat(user_id: str, body: ChatRequest) -> DebugChatResponse:
    """Chat with full pipeline visibility: prompt + each stage output."""
    from cassie.ai.router import get_provider_display_name, get_providers_for_message

    providers = await get_providers_for_message(body.message)
    if not providers:
        raise HTTPException(
            status_code=503,
            detail="No AI provider configured. Set OLLAMA_BASE_URL, ANTHROPIC_API_KEY, or GEMINI_API_KEY.",
        )

    user_id = user_id.strip().lower()
    if not user_id or any(c in user_id for c in "/\\."):
        raise HTTPException(status_code=400, detail="Invalid user_id")

    settings = get_settings()
    from cassie.ai.prompts import build_system_prompt
    from cassie.notes.loader import load_notes_for_chat
    from cassie.persona.loader import load_persona
    from cassie.censorship.filter import apply_censorship
    from cassie.ai.observations import extract_observations
    from cassie.persona.updater import append_personality_notes
    from cassie.notes.service import NotesService
    from cassie.skills.registry import get_registry
    from cassie.skills.executor import execute_skills
    from cassie.ai.response_cleaner import strip_prompt_bleed
    from cassie.ai.failure_tracker import record_failure

    persona = load_persona(settings.persona_path)
    notes_context = load_notes_for_chat(user_id, settings.notes_path, settings.persona_path)
    registry = get_registry()
    system_prompt = build_system_prompt(
        persona, notes_context, user_id, registry.build_instructions(),
        observations_enabled=settings.observations_enabled,
    )
    history = get_history(user_id)

    response_text = None
    last_error = None
    successful_provider_name = None
    successful_provider = None
    failed_types_this_request: set[str] = set()

    for idx, (name, provider) in enumerate(providers):
        if name in failed_types_this_request:
            continue
        display = get_provider_display_name(name, provider)
        logger.info("[debug-chat] Trying provider %d/%d: %s", idx + 1, len(providers), display)
        try:
            response_text = await provider.generate(
                messages=history + [{"role": "user", "content": body.message}],
                system=system_prompt,
            )
            successful_provider_name = get_provider_display_name(name, provider)
            successful_provider = provider
            break
        except Exception as e:
            logger.warning("[debug-chat] Provider %s failed: %s", display, e)
            failed_types_this_request.add(name)
            record_failure(name)
            last_error = e

    if response_text is None:
        raise HTTPException(status_code=502, detail="All AI providers failed") from last_error

    if successful_provider is not None:
        for name, prov in providers:
            if prov is successful_provider:
                from cassie.ai.usage_tracker import record_use
                from cassie.ai.router import get_provider_index_for_recording
                idx = get_provider_index_for_recording(name, prov)
                if idx >= 0:
                    record_use(idx)
                break

    raw_response = response_text
    response_text = strip_prompt_bleed(response_text)
    after_bleed_strip = response_text

    cleaned_response, cassie_notes, user_notes = extract_observations(response_text)
    after_observations = cleaned_response

    if settings.observations_enabled:
        notes_svc = NotesService(settings.notes_path)
        for note in cassie_notes:
            append_personality_notes(settings.persona_path, note)
        for note in user_notes:
            notes_svc.append_user(user_id, f"- {note}")

    channel = getattr(body, "channel", "text") or "text"
    cleaned_response = await execute_skills(
        cleaned_response, successful_provider, history, body.message, system_prompt, channel=channel
    )
    after_skills = cleaned_response

    cleaned_response = apply_censorship(cleaned_response, settings)
    after_censorship = cleaned_response

    if not cleaned_response or not cleaned_response.strip():
        cleaned_response = "I've had a think but I'm not sure what to say. Can you ask me something else?"
        after_censorship = cleaned_response

    append(user_id, "user", body.message, timestamp=datetime.now())
    append(user_id, "assistant", cleaned_response, timestamp=datetime.now())

    return DebugChatResponse(
        response=cleaned_response,
        conversation_id=get_conversation_id(user_id),
        provider=successful_provider_name,
        system_prompt=system_prompt,
        raw_response=raw_response,
        after_bleed_strip=after_bleed_strip,
        after_observations=after_observations,
        cassie_notes=cassie_notes,
        user_notes=user_notes,
        after_skills=after_skills,
        after_censorship=after_censorship,
    )
