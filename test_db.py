import db

SAMPLE = {
    "description": "Cook dinner",
    "date": "2026-12-11",
    "time": "19:00",
    "task_type": "meal",
    "subtasks": [
        {"step": "Shop for ingredients", "when": "3h before"},
        {"step": "Cook", "when": "at time"},
    ],
}


def use_temp_db(tmp_path, monkeypatch):
    # point the app at a throwaway database for this test
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.create_tables()
    db.create_med_table()


def test_add_task_saves_task_and_subtasks(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    task_id = db.add_task("cook dinner friday 7pm", SAMPLE)

    tasks = db.get_tasks()
    assert len(tasks) == 1
    assert tasks[0]["description"] == "Cook dinner"
    assert len(db.get_subtasks(task_id)) == 2


def test_completed_task_leaves_pending_list(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    task_id = db.add_task("cook dinner", SAMPLE)
    db.complete_task(task_id)

    assert db.get_tasks() == []
    assert len(db.get_tasks(status="completed")) == 1


def test_subtask_can_be_checked_off(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    task_id = db.add_task("cook dinner", SAMPLE)
    first = db.get_subtasks(task_id)[0]
    db.set_subtask_done(first["id"], True)

    assert db.get_subtasks(task_id)[0]["done"] == 1


def test_med_log_newest_first(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    db.add_med_log("gave tylenol 1pm", {"medicine": "Tylenol", "amount": "5 ml", "given_at": "2026-12-09 13:00"}, 4)
    db.add_med_log("gave tylenol 5pm", {"medicine": "Tylenol", "amount": "5 ml", "given_at": "2026-12-09 17:00"}, 4)

    logs = db.get_med_logs()
    assert logs[0]["given_at"] == "2026-12-09 17:00"