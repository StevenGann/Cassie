"""GET /users - list known users."""

from pathlib import Path

from fastapi import APIRouter

from cassie.config import get_settings

router = APIRouter(tags=["users"])


@router.get("/users")
async def list_users() -> dict:
    """Return list of known users from config and notes directory."""
    s = get_settings()
    users = set(s.users or [])

    notes_path = Path(s.notes_path)
    if notes_path.exists():
        for f in notes_path.iterdir():
            if f.is_file() and f.suffix == ".md" and f.stem != "cassie":
                users.add(f.stem)

    return {"users": sorted(users)}
