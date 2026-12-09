import streamlit as st
from llm import parse_command

st.title("Household Planner")

command = st.text_input("What do you need to do?")

if st.button("Add task"):
    try:
        result = parse_command(command)
        st.json(result)
    except Exception as error:
        st.error(f"Something went wrong: {error}")