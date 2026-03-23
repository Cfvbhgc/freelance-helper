from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.models import get_weekly_report, get_tasks_completed_this_week
from utils.time_format import format_duration

router = Router()


@router.message(Command("report"))
async def cmd_report(message: Message):
    """Weekly summary: completed tasks count + hours per task."""
    user_id = message.from_user.id
    rows = await get_weekly_report(user_id)
    completed = await get_tasks_completed_this_week(user_id)

    if not rows and completed == 0:
        await message.answer("На этой неделе пока нет данных. Начни работать!")
        return

    total_seconds = 0
    lines = []
    for r in rows:
        total_seconds += r["total_seconds"]
        status_mark = "done" if r["status"] == "done" else "in progress"
        lines.append(
            f"  {r['title']} [{status_mark}] — {format_duration(r['total_seconds'])}"
        )

    task_block = "\n".join(lines) if lines else "  —"
    text = (
        f"Недельный отчёт\n"
        f"{'=' * 25}\n"
        f"Задач завершено: {completed}\n"
        f"Общее время: {format_duration(total_seconds)}\n\n"
        f"По задачам:\n{task_block}"
    )

    await message.answer(text)
