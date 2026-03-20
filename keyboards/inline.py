from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def task_list_kb(tasks: list[dict]) -> InlineKeyboardMarkup:
    """Build a keyboard listing tasks with action buttons."""
    buttons = []
    for t in tasks:
        deadline_tag = ""
        if t.get("deadline"):
            deadline_tag = f" | {t['deadline']}"
        buttons.append([
            InlineKeyboardButton(
                text=f"{t['title']}{deadline_tag}",
                callback_data=f"task_view:{t['id']}",
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def task_actions_kb(task_id: int) -> InlineKeyboardMarkup:
    """Actions for a single task: done, delete, start timer."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Done", callback_data=f"task_done:{task_id}"),
            InlineKeyboardButton(text="Delete", callback_data=f"task_del:{task_id}"),
        ],
        [
            InlineKeyboardButton(text="Start timer", callback_data=f"timer_start:{task_id}"),
        ],
        [
            InlineKeyboardButton(text="Back to list", callback_data="task_list_back"),
        ],
    ])


def timer_control_kb() -> InlineKeyboardMarkup:
    """Main timer control panel."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Start", callback_data="timer_pick_task"),
            InlineKeyboardButton(text="Stop", callback_data="timer_stop"),
        ],
        [
            InlineKeyboardButton(text="Status", callback_data="timer_status"),
        ],
    ])


def task_picker_kb(tasks: list[dict]) -> InlineKeyboardMarkup:
    """Pick a task to start the timer on."""
    buttons = []
    for t in tasks:
        buttons.append([
            InlineKeyboardButton(
                text=t["title"],
                callback_data=f"timer_start:{t['id']}",
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="Cancel", callback_data="timer_cancel"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def add_task_confirm_kb() -> InlineKeyboardMarkup:
    """Simple confirm/cancel after entering task title."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Save", callback_data="task_save"),
            InlineKeyboardButton(text="Cancel", callback_data="task_cancel"),
        ],
    ])
