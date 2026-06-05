"""Thin CRUD helpers around the ORM models — keeps routes.py readable."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import LearningPath, Message, Profile, User


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    """Return the user row for ``username`` or None if not registered."""
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, username: str, password_hash: str) -> User:
    """Insert a new user; relies on the UNIQUE constraint to reject dup names.

    Caller (the /auth/register handler) should pre-check via
    ``get_user_by_username`` to return a 409 instead of an opaque IntegrityError.
    """
    user = User(username=username, password_hash=password_hash)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_or_create_user(db: AsyncSession, username: str) -> User:
    """Backwards-compat lazy-create helper.

    Kept for code paths that pre-date JWT (e.g. ad-hoc scripts). New routes
    should use ``create_user`` (register flow) or ``get_user_by_username``
    (login flow) instead.
    """
    user = await get_user_by_username(db, username)
    if user is not None:
        return user
    return await create_user(db, username, password_hash="")


# --- profiles --------------------------------------------------------------

async def upsert_profile(
    db: AsyncSession, user_id: int, raw_input: str, output_json: str
) -> Profile:
    existing = await db.get(Profile, user_id)
    if existing is None:
        profile = Profile(user_id=user_id, raw_input=raw_input, output_json=output_json)
        db.add(profile)
    else:
        existing.raw_input = raw_input
        existing.output_json = output_json
        profile = existing
    await db.commit()
    await db.refresh(profile)
    return profile


async def get_profile(db: AsyncSession, user_id: int) -> Profile | None:
    return await db.get(Profile, user_id)


# --- learning paths --------------------------------------------------------

async def save_path(
    db: AsyncSession, user_id: int, raw_input: str, output_json: str
) -> LearningPath:
    path = LearningPath(user_id=user_id, raw_input=raw_input, output_json=output_json)
    db.add(path)
    await db.commit()
    await db.refresh(path)
    return path


async def recent_paths(db: AsyncSession, user_id: int, limit: int = 10) -> list[LearningPath]:
    result = await db.execute(
        select(LearningPath)
        .where(LearningPath.user_id == user_id)
        .order_by(LearningPath.created_at.desc(), LearningPath.id.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


# --- messages --------------------------------------------------------------

async def save_message_pair(
    db: AsyncSession,
    user_id: int,
    agent: str,
    user_content: str,
    assistant_content: str,
) -> tuple[Message, Message]:
    """Append a (user, assistant) pair atomically."""
    user_msg = Message(user_id=user_id, agent=agent, role="user", content=user_content)
    assistant_msg = Message(
        user_id=user_id, agent=agent, role="assistant", content=assistant_content
    )
    db.add_all([user_msg, assistant_msg])
    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(assistant_msg)
    return user_msg, assistant_msg


async def recent_messages(
    db: AsyncSession,
    user_id: int,
    *,
    agent: str | None = None,
    limit: int = 50,
) -> list[Message]:
    stmt = select(Message).where(Message.user_id == user_id)
    if agent:
        stmt = stmt.where(Message.agent == agent)
    stmt = stmt.order_by(Message.created_at.desc(), Message.id.desc()).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def recent_message_pairs(
    db: AsyncSession,
    user_id: int,
    *,
    agent: str,
    limit: int = 5,
) -> list[Message]:
    """Return the last N (user, assistant) pairs in chronological order (oldest first).

    Intended for prompt-history injection: agents need transcripts read
    top-to-bottom, while the underlying index is newest-first.
    """
    if limit <= 0:
        return []
    stmt = (
        select(Message)
        .where(Message.user_id == user_id, Message.agent == agent)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(limit * 2)
    )
    result = await db.execute(stmt)
    rows = list(result.scalars().all())
    return list(reversed(rows))
