# Telegram Task Assistant Bot

This is a Telegram bot designed to help users manage their tasks. It supports adding, listing, and deleting tasks, as well as scheduling reminders for specific times.

## Features

- `/add <task>`: Add a new task. Optionally, add a schedule like `/add Buy groceries at 2025-10-08 18:00`.
- `/list`: Display all your current tasks.
- `/delete <task_id>`: Delete a task by its ID.
- Scheduled notifications for tasks.

## Technologies Used

- Python 3.11+
- [aiogram](https://docs.aiogram.dev/): Asynchronous Telegram Bot API framework.
- [APScheduler](https://apscheduler.readthedocs.io/en/stable/): Advanced Python Scheduler for scheduling tasks.
- [SQLite](https://www.sqlite.org/): Lightweight relational database for storing tasks.
- [uv](https://github.com/astral-sh/uv): A fast Python package installer and dependency resolver.
- [python-dotenv](https://pypi.org/project/python-dotenv/): For loading environment variables from a `.env` file.

## Installation and Setup

Follow these steps to set up and run the bot on your local machine or VPS.

### 1. Clone the Repository

```bash
git clone https://github.com/your_username/bot_assistant.git # Replace with your repository URL
cd bot_assistant
```

### 2. Create a Virtual Environment and Install Dependencies

This project uses `uv` for dependency management. If you don't have `uv` installed, you can install it using `pip`:

```bash
pip install uv
```

Then, create a virtual environment and install the required packages:

```bash
uv venv
source .venv/bin/activate
uv add aiogram python-dotenv apscheduler
```

### 3. Configure your Telegram Bot Token

Create a `.env` file in the root directory of the project and add your Telegram Bot Token:

```
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_HERE
```

Replace `YOUR_TELEGRAM_BOT_TOKEN_HERE` with the actual token obtained from BotFather.

### 4. Run the Bot

```bash
uv run python main.py
```

This will start the bot. You can now interact with it on Telegram.

## Deploying as a Systemd Service (for VPS)

To ensure the bot automatically restarts after crashes or system reboots, you can set it up as a systemd service.

### 1. Create a Systemd Service File

Create a file named `telegram_bot.service` in `/etc/systemd/system/` (you'll need `sudo` privileges):

```bash
sudo nano /etc/systemd/system/telegram_bot.service
```

Add the following content to the file:

```ini
[Unit]
Description=Telegram Task Assistant Bot
After=network.target

[Service]
User=your_username # Replace with your Linux username
WorkingDirectory=/path/to/your/bot_assistant # Replace with the absolute path to your bot's directory
ExecStart=/path/to/your/bot_assistant/.venv/bin/uv run python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**Important:**
- Replace `your_username` with your actual Linux username.
- Replace `/path/to/your/bot_assistant` with the absolute path to your bot's project directory.

### 2. Reload Systemd and Enable the Service

Reload the systemd manager configuration to recognize the new service:

```bash
sudo systemctl daemon-reload
```

Enable the service to start on boot and start it immediately:

```bash
sudo systemctl enable telegram_bot.service
sudo systemctl start telegram_bot.service
```

### 3. Check Service Status

You can check the status of your bot service using:

```bash
sudo systemctl status telegram_bot.service
```

To view logs:

```bash
sudo journalctl -u telegram_bot.service -f
```

Now, your bot will run as a systemd service, automatically restarting if it crashes or after a system reboot.
