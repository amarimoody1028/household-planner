import streamlit as st

st.title("Household Planner")

command = st.text_input("What do you need to do?")

if st.button("Add task"):
    st.write("You typed:", command)