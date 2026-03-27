# Freelance Helper Bot

Telegram bot for freelancers: task management, time tracking, weekly reports.

## Stack

- Python 3.12
- aiogram 3.x
- SQLite (aiosqlite)
- Docker

## Quick start

```bash
cp .env.example .env
# put your bot token in .env

pip install -r requirements.txt
python bot.py
```

## Docker

```bash
cp .env.example .env
# put your bot token in .env

docker compose up -d --build
```

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/help` | List of commands |
| `/add_task Title \| deadline` | Create a task |
| `/tasks` | Show active tasks |
| `/done <id>` | Mark task as complete |
| `/delete <id>` | Delete a task |
| `/timer` | Timer control panel |
| `/report` | Weekly summary |

## Project structure

```
bot.py              # entry point
database/models.py  # SQLite wrapper, CRUD, timer ops
handlers/start.py   # /start, /help
handlers/tasks.py   # task CRUD + inline callbacks
handlers/timer.py   # timer start/stop/status via callbacks
handlers/reports.py # weekly report
keyboards/inline.py # inline keyboard builders
utils/time_format.py# duration formatter
```
