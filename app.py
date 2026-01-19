import streamlit as st

st.title("AI News Bot")

topic = st.text_input("Topic", "technology, crypto")

if st.button("Run"):
    st.write("Running...")

