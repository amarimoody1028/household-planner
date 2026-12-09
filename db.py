import sqlite3
from datetime import datetime

DB_PATH = "planner.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def create_tables():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_input TEXT,
                description TEXT,
                task_date TEXT,
                task_time TEXT,
                task_type TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subtasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                step TEXT,
                timing TEXT,
                done INTEGER DEFAULT 0,
                FOREIGN KEY (task_id) REFERENCES tasks(id)
            )
        """)


def add_task(user_input, parsed):
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO tasks
               (user_input, description, task_date, task_time, task_type, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                user_input,
                parsed["description"],
                parsed["date"],
                parsed.get("time"),
                parsed["task_type"],
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        task_id = cursor.lastrowid
        for sub in parsed.get("subtasks", []):
            conn.execute(
                "INSERT INTO subtasks (task_id, step, timing) VALUES (?, ?, ?)",
                (task_id, sub["step"], sub["when"]),
            )
    return task_id


def get_tasks(status="pending"):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE status = ? ORDER BY task_date, task_time",
            (status,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_subtasks(task_id):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM subtasks WHERE task_id = ? ORDER BY id",
            (task_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def set_subtask_done(subtask_id, done):
    with get_connection() as conn:
        conn.execute(
            "UPDATE subtasks SET done = ? WHERE id = ?",
            (1 if done else 0, subtask_id),
        )


def complete_task(task_id):
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET status = 'completed' WHERE id = ?",
            (task_id,),
        )


def create_med_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS med_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_input TEXT,
                medicine TEXT,
                amount TEXT,
                given_at TEXT,
                gap_hours REAL
            )
        """)


def add_med_log(user_input, entry, gap_hours):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO med_log (user_input, medicine, amount, given_at, gap_hours)
               VALUES (?, ?, ?, ?, ?)""",
            (user_input, entry["medicine"], entry.get("amount"), entry["given_at"], gap_hours),
        )


def get_med_logs():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM med_log ORDER BY given_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]