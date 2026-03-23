from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from database.models import add_task, get_tasks, get_task, complete_task, delete_task
from keyboards.inline import task_list_kb, task_actions_kb

router = Router()

# Temporary storage for pending task creation (no FSM, just a dict).
# key = user_id, value = {"title": ..., "deadline": ...}
_pending_tasks: dict[int, dict] = {}


@router.message(Command("add_task"))
async def cmd_add_task(message: Message):
    """Parse task from command args: /add_task Title | deadline"""
    raw = message.text.split(maxsplit=1)
    if len(raw) < 2 or not raw[1].strip():
        await message.answer("Использование: /add_task Название задачи [| дедлайн]")
        return

    parts = raw[1].split("|", maxsplit=1)
    title = parts[0].strip()
    deadline = parts[1].strip() if len(parts) > 1 else None

    task_id = await add_task(message.from_user.id, title, deadline=deadline)
    deadline_text = f"\nДедлайн: {deadline}" if deadline else ""
    await message.answer(
        f"Задача #{task_id} создана: {title}{deadline_text}"
    )


@router.message(Command("tasks"))
async def cmd_tasks(message: Message):
    """Show active task list with inline buttons."""
    tasks = await get_tasks(message.from_user.id)
    if not tasks:
        await message.answer("У тебя пока нет активных задач. Добавь через /add_task")
        return

    await message.answer("Твои задачи:", reply_markup=task_list_kb(tasks))


# View task details
@router.callback_query(F.data.startswith("task_view:"))
async def cb_task_view(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    task = await get_task(task_id)
    if not task:
        await callback.answer("Задача не найдена", show_alert=True)
        return

    deadline_line = f"Дедлайн: {task['deadline']}\n" if task["deadline"] else ""
    text = (
        f"#{task['id']} {task['title']}\n"
        f"{deadline_line}"
        f"Статус: {task['status']}\n"
        f"Создана: {task['created_at']}"
    )
    await callback.message.edit_text(text, reply_markup=task_actions_kb(task_id))
    await callback.answer()


# Mark task as done via inline button
@router.callback_query(F.data.startswith("task_done:"))
async def cb_task_done(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    await complete_task(task_id)
    await callback.answer("Задача завершена!")
    # refresh the list
    tasks = await get_tasks(callback.from_user.id)
    if tasks:
        await callback.message.edit_text("Твои задачи:", reply_markup=task_list_kb(tasks))
    else:
        await callback.message.edit_text("Все задачи выполнены! Красавчик.")


# Delete task via inline button
@router.callback_query(F.data.startswith("task_del:"))
async def cb_task_delete(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    await delete_task(task_id)
    await callback.answer("Задача удалена")
    tasks = await get_tasks(callback.from_user.id)
    if tasks:
        await callback.message.edit_text("Твои задачи:", reply_markup=task_list_kb(tasks))
    else:
        await callback.message.edit_text("Список задач пуст.")


# Back to task list from detail view
@router.callback_query(F.data == "task_list_back")
async def cb_task_list_back(callback: CallbackQuery):
    tasks = await get_tasks(callback.from_user.id)
    if tasks:
        await callback.message.edit_text("Твои задачи:", reply_markup=task_list_kb(tasks))
    else:
        await callback.message.edit_text("Список задач пуст.")
    await callback.answer()


# Command shortcuts for power users
@router.message(Command("done"))
async def cmd_done(message: Message):
    """Mark task done by id: /done 5"""
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Использование: /done <id задачи>")
        return
    try:
        task_id = int(parts[1])
    except ValueError:
        await message.answer("ID задачи должен быть числом")
        return
    await complete_task(task_id)
    await message.answer(f"Задача #{task_id} завершена!")


@router.message(Command("delete"))
async def cmd_delete(message: Message):
    """Delete task by id: /delete 5"""
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Использование: /delete <id задачи>")
        return
    try:
        task_id = int(parts[1])
    except ValueError:
        await message.answer("ID задачи должен быть числом")
        return
    await delete_task(task_id)
    await message.answer(f"Задача #{task_id} удалена.")
