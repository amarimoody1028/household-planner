import streamlit as st
from llm import parse_command
from db import create_tables, add_task, get_tasks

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
    st.write(
        f"**{task['task_date']} {task['task_time'] or ''}** — "
        f"{task['description']} ({task['task_type']})"
    )