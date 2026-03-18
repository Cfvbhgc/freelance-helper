import aiosqlite
import os
from datetime import datetime, timedelta

DB_PATH = os.getenv("DB_PATH", "data/freelance.db")


async def get_db() -> aiosqlite.Connection:
    """Open a connection to the SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA journal_mode=WAL")
    return db


async def init_db():
    """Create tables if they don't exist yet."""
    db = await get_db()
    try:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                deadline TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS time_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                task_id INTEGER NOT NULL,
                started_at TEXT NOT NULL,
                stopped_at TEXT,
                duration INTEGER DEFAULT 0,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
        """)
        await db.commit()
    finally:
        await db.close()


# ---- Task CRUD ----

async def add_task(user_id: int, title: str, description: str = "",
                   deadline: str | None = None) -> int:
    """Insert a new task and return its id."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "INSERT INTO tasks (user_id, title, description, deadline) VALUES (?, ?, ?, ?)",
            (user_id, title, description, deadline),
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def get_tasks(user_id: int, status: str = "active") -> list[dict]:
    """Return all tasks for a user filtered by status."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY created_at DESC",
            (user_id, status),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_task(task_id: int) -> dict | None:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def complete_task(task_id: int):
    db = await get_db()
    try:
        await db.execute("UPDATE tasks SET status = 'done' WHERE id = ?", (task_id,))
        await db.commit()
    finally:
        await db.close()


async def delete_task(task_id: int):
    db = await get_db()
    try:
        await db.execute("DELETE FROM time_entries WHERE task_id = ?", (task_id,))
        await db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        await db.commit()
    finally:
        await db.close()


# ---- Timer operations ----

async def get_active_timer(user_id: int) -> dict | None:
    """Return the currently running timer entry, if any."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM time_entries WHERE user_id = ? AND stopped_at IS NULL",
            (user_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def start_timer(user_id: int, task_id: int) -> int:
    """Start a new timer for the given task. Returns entry id."""
    db = await get_db()
    try:
        now = datetime.utcnow().isoformat()
        cursor = await db.execute(
            "INSERT INTO time_entries (user_id, task_id, started_at) VALUES (?, ?, ?)",
            (user_id, task_id, now),
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def stop_timer(user_id: int) -> dict | None:
    """Stop the active timer, calculate duration, return the entry."""
    entry = await get_active_timer(user_id)
    if not entry:
        return None

    now = datetime.utcnow()
    started = datetime.fromisoformat(entry["started_at"])
    duration = int((now - started).total_seconds())

    db = await get_db()
    try:
        await db.execute(
            "UPDATE time_entries SET stopped_at = ?, duration = ? WHERE id = ?",
            (now.isoformat(), duration, entry["id"]),
        )
        await db.commit()
    finally:
        await db.close()

    entry["stopped_at"] = now.isoformat()
    entry["duration"] = duration
    return entry


async def get_weekly_report(user_id: int) -> list[dict]:
    """Aggregate hours per task for the current week (Mon-Sun)."""
    today = datetime.utcnow().date()
    # Monday of current week
    week_start = (today - timedelta(days=today.weekday())).isoformat()

    db = await get_db()
    try:
        cursor = await db.execute(
            """
            SELECT t.title, t.status,
                   COALESCE(SUM(te.duration), 0) AS total_seconds
            FROM tasks t
            LEFT JOIN time_entries te ON te.task_id = t.id
                AND te.stopped_at IS NOT NULL
                AND te.started_at >= ?
            WHERE t.user_id = ?
            GROUP BY t.id
            HAVING total_seconds > 0
            ORDER BY total_seconds DESC
            """,
            (week_start, user_id),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_tasks_completed_this_week(user_id: int) -> int:
    """Count tasks marked done this week."""
    today = datetime.utcnow().date()
    week_start = (today - timedelta(days=today.weekday())).isoformat()

    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COUNT(*) as cnt FROM tasks WHERE user_id = ? AND status = 'done' AND created_at >= ?",
            (user_id, week_start),
        )
        row = await cursor.fetchone()
        return row["cnt"] if row else 0
    finally:
        await db.close()
