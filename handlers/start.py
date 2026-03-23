from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я помогу тебе управлять задачами и трекать время.\n\n"
        "Доступные команды:\n"
        "/add_task <название> - добавить задачу\n"
        "/tasks - список активных задач\n"
        "/timer - управление таймером\n"
        "/report - недельный отчёт\n"
        "/help - справка"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "Команды бота:\n\n"
        "/add_task <название> [| дедлайн]\n"
        "  Пример: /add_task Лендинг для клиента | 2025-04-01\n\n"
        "/tasks - список активных задач\n"
        "/timer - запуск/остановка таймера\n"
        "/report - недельная сводка\n"
        "/done <id> - завершить задачу\n"
        "/delete <id> - удалить задачу"
    )
