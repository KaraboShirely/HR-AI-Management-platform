import os

import streamlit as st


def recruiter_login():

    st.subheader("Recruiter Login")

    username = st.text_input("Username")

    password = st.text_input(

        "Password",

        type="password"

    )

    if st.button("Login"):

        if (

            username == os.getenv("RECRUITER_USERNAME")

            and

            password == os.getenv("RECRUITER_PASSWORD")

        ):

            st.session_state.authenticated = True

            st.success("Login successful")

            st.rerun()

        else:

            st.error("Invalid credentials")