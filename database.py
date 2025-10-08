import sqlite3

DATABASE_NAME = "tasks.db"

def init_db():
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                task_description TEXT NOT NULL,
                scheduled_time TEXT
            )
        """)
        conn.commit()

def add_task(user_id: int, task_description: str, scheduled_time: str = None):
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (user_id, task_description, scheduled_time) VALUES (?, ?, ?)",
                       (user_id, task_description, scheduled_time))
        conn.commit()
        return cursor.lastrowid

def get_tasks(user_id: int):
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, task_description, scheduled_time FROM tasks WHERE user_id = ?", (user_id,))
        return cursor.fetchall()

def delete_task(task_id: int, user_id: int):
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        conn.commit()
        return cursor.rowcount > 0

def get_all_scheduled_tasks():
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, user_id, task_description, scheduled_time FROM tasks WHERE scheduled_time IS NOT NULL")
        return cursor.fetchall()

if __name__ == '__main__':
    init_db()
