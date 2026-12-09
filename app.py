from datetime import datetime, timedelta

import streamlit as st
from llm import parse_command, parse_med_log
from db import (create_tables, add_task, get_tasks, get_subtasks, set_subtask_done,
                complete_task, create_med_table, add_med_log, get_med_logs)

create_tables()
create_med_table()

st.title("Household Planner")

command = st.text_input("What do you need to do?")

if st.button("Add task"):
    try:
        result = parse_command(command)
        add_task(command, result)
        st.success(f"Added: {result['description']} on {result['date']}")
    except Exception as error:
        st.error(f"Something went wrong: {error}")

st.subheader("Upcoming tasks")
for task in get_tasks():
    label = f"{task['task_date']} {task['task_time'] or ''} — {task['description']} ({task['task_type']})"
    with st.expander(label):
        for sub in get_subtasks(task["id"]):
            checked = st.checkbox(
                f"{sub['step']} ({sub['timing']})",
                value=bool(sub["done"]),
                key=f"sub_{sub['id']}",
            )
            if checked != bool(sub["done"]):
                set_subtask_done(sub["id"], checked)
                st.rerun()
        if st.button("Mark task done", key=f"done_{task['id']}"):
            complete_task(task["id"])
            st.rerun()


st.divider()
st.header("Sick-Day log")
st.caption("Records what was given and when. It never suggests doses. Follow the label or your doctor.")

med_note = st.text_input("What did you give?", placeholder="Gave Tylenol 5 ml at 3pm")
gap_hours = st.number_input(
    "Hours to wait before the next dose (from the label or your doctor)",
    min_value=1, max_value=24, value=4,
)

if st.button("Log it"):
    try:
        entry = parse_med_log(med_note)
        add_med_log(med_note, entry, gap_hours)
        st.success(f"Logged {entry['medicine']} at {entry['given_at']}")
    except Exception as error:
        st.error(f"Something went wrong: {error}")

logs = get_med_logs()
if logs:
    latest = {}
    for log in logs:  # newest first, so the first one per medicine is the latest
        latest.setdefault(log["medicine"].lower(), log)

    st.subheader("Next dose allowed")
    for log in latest.values():
        given = datetime.strptime(log["given_at"], "%Y-%m-%d %H:%M")
        next_ok = given + timedelta(hours=log["gap_hours"])
        st.write(f"**{log['medicine']}**: after {next_ok.strftime('%a %I:%M %p')}")

    st.subheader("Timeline")
    for log in logs:
        st.write(f"{log['given_at']} — {log['medicine']} {log['amount'] or ''}")