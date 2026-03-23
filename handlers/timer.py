from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from database.models import (
    get_active_timer, start_timer, stop_timer, get_tasks, get_task,
)
from keyboards.inline import timer_control_kb, task_picker_kb
from utils.time_format import format_duration

router = Router()


@router.message(Command("timer"))
async def cmd_timer(message: Message):
    """Show timer control panel."""
    entry = await get_active_timer(message.from_user.id)
    if entry:
        task = await get_task(entry["task_id"])
        elapsed = int((datetime.utcnow() - datetime.fromisoformat(entry["started_at"])).total_seconds())
        task_name = task["title"] if task else "?"
        text = f"Таймер запущен: {task_name}\nВремя: {format_duration(elapsed)}"
    else:
        text = "Таймер не запущен"

    await message.answer(text, reply_markup=timer_control_kb())


# User wants to pick a task before starting
@router.callback_query(F.data == "timer_pick_task")
async def cb_timer_pick_task(callback: CallbackQuery):
    # check if timer already running
    active = await get_active_timer(callback.from_user.id)
    if active:
        await callback.answer("Таймер уже запущен! Сначала останови.", show_alert=True)
        return

    tasks = await get_tasks(callback.from_user.id)
    if not tasks:
        await callback.answer("Нет активных задач. Сначала добавь через /add_task", show_alert=True)
        return

    await callback.message.edit_text(
        "Выбери задачу для таймера:",
        reply_markup=task_picker_kb(tasks),
    )
    await callback.answer()


# Start timer on a specific task
@router.callback_query(F.data.startswith("timer_start:"))
async def cb_timer_start(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])

    # prevent double start
    active = await get_active_timer(callback.from_user.id)
    if active:
        await callback.answer("Таймер уже запущен!", show_alert=True)
        return

    await start_timer(callback.from_user.id, task_id)
    task = await get_task(task_id)
    task_name = task["title"] if task else f"#{task_id}"

    await callback.message.edit_text(
        f"Таймер запущен для: {task_name}",
        reply_markup=timer_control_kb(),
    )
    await callback.answer("Поехали!")


# Stop running timer
@router.callback_query(F.data == "timer_stop")
async def cb_timer_stop(callback: CallbackQuery):
    entry = await stop_timer(callback.from_user.id)
    if not entry:
        await callback.answer("Нет активного таймера", show_alert=True)
        return

    task = await get_task(entry["task_id"])
    task_name = task["title"] if task else "?"
    dur = format_duration(entry["duration"])

    await callback.message.edit_text(
        f"Таймер остановлен.\n"
        f"Задача: {task_name}\n"
        f"Затрачено: {dur}",
        reply_markup=timer_control_kb(),
    )
    await callback.answer()


# Show elapsed time
@router.callback_query(F.data == "timer_status")
async def cb_timer_status(callback: CallbackQuery):
    entry = await get_active_timer(callback.from_user.id)
    if not entry:
        await callback.answer("Таймер не запущен", show_alert=True)
        return

    task = await get_task(entry["task_id"])
    elapsed = int((datetime.utcnow() - datetime.fromisoformat(entry["started_at"])).total_seconds())
    task_name = task["title"] if task else "?"

    await callback.message.edit_text(
        f"Таймер: {task_name}\n"
        f"Время: {format_duration(elapsed)}",
        reply_markup=timer_control_kb(),
    )
    await callback.answer()


# Cancel task picker
@router.callback_query(F.data == "timer_cancel")
async def cb_timer_cancel(callback: CallbackQuery):
    await callback.message.edit_text("Таймер не запущен", reply_markup=timer_control_kb())
    await callback.answer()
