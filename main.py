import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.filters.command import CommandObject
from database import init_db, add_task, get_tasks, delete_task, get_all_scheduled_tasks
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
import asyncio

logging.basicConfig(level=logging.INFO)

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN not found in .env file")

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()


async def send_scheduled_notification(user_id: int, task_description: str, task_id: int):
    await bot.send_message(user_id, f"Напоминание: {task_description}")
    delete_task(task_id, user_id) # Delete task after sending notification


async def on_startup(dispatcher):
    init_db()
    scheduler.start()
    schedule_existing_tasks()


def schedule_existing_tasks():
    scheduled_tasks = get_all_scheduled_tasks()
    for task_id, user_id, task_description, scheduled_time_str in scheduled_tasks:
        scheduled_time = datetime.fromisoformat(scheduled_time_str)
        if scheduled_time > datetime.now():
            scheduler.add_job(send_scheduled_notification, 'date', run_date=scheduled_time,
                              args=[user_id, task_description, task_id], id=f"task_{task_id}")


@dp.message(Command('start', 'help'))
async def send_welcome(message: types.Message):
    await message.reply("Привет! Я бот-ассистент. Я могу помочь тебе с задачами. Используй команды /add, /list, /delete.")


@dp.message(Command('add'))
async def add_task_command(message: types.Message, command: CommandObject):
    args = command.args
    if not args:
        await message.reply("Пожалуйста, укажите задачу. Пример: /add Купить молоко или /add Купить хлеб в 2025-10-08 10:00")
        return

    user_id = message.from_user.id

    # Try to parse scheduled time
    parts = args.rsplit(' в ', 1) # Split only once from the right
    task_description = parts[0].strip()
    scheduled_time_str = None
    scheduled_time = None

    if len(parts) == 2:
        try:
            scheduled_time_str = parts[1].strip()
            scheduled_time = datetime.fromisoformat(scheduled_time_str.replace(' ', 'T')) # ISO format requires T separator for datetime
            if scheduled_time < datetime.now():
                await message.reply("Нельзя запланировать задачу в прошлом.")
                return
        except ValueError:
            await message.reply("Неверный формат даты/времени. Используйте формат ГГГГ-ММ-ДД ЧЧ:ММ. Пример: 2025-10-08 10:00")
            return

    new_task_id = add_task(user_id, task_description, scheduled_time_str)

    if scheduled_time:
        scheduler.add_job(send_scheduled_notification, 'date', run_date=scheduled_time,
                          args=[user_id, task_description, new_task_id], id=f"task_{new_task_id}")
        await message.reply(f"Задача \"{task_description}\" запланирована на {scheduled_time_str}!")
    else:
        await message.reply(f"Задача \"{task_description}\" добавлена!")


@dp.message(Command('list'))
async def list_tasks_command(message: types.Message):
    user_id = message.from_user.id
    tasks = get_tasks(user_id)

    if not tasks:
        await message.reply("У вас пока нет задач.")
        return

    response = "Ваши задачи:\n"
    for task_id, description, scheduled_time in tasks:
        status = f" (Запланировано на: {scheduled_time})" if scheduled_time else ""
        response += f"{task_id}. {description}{status}\n"
    await message.reply(response)


@dp.message(Command('delete'))
async def delete_task_command(message: types.Message, command: CommandObject):
    args = command.args
    if not args:
        await message.reply("Пожалуйста, укажите ID задачи для удаления. Пример: /delete 1")
        return

    try:
        task_id = int(args)
        user_id = message.from_user.id
        if delete_task(task_id, user_id):
            await message.reply(f"Задача с ID {task_id} удалена!")
        else:
            await message.reply(f"Задача с ID {task_id} не найдена или у вас нет прав для ее удаления.")
    except ValueError:
        await message.reply("Неверный формат ID задачи. Пожалуйста, укажите число.")


if __name__ == '__main__':
    dp.startup.register(on_startup)
    asyncio.run(dp.start_polling(bot))
