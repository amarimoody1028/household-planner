import streamlit as st
from llm import parse_command
from db import create_tables, add_task, get_tasks, get_subtasks, set_subtask_done, complete_task

create_tables()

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