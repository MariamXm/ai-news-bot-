import streamlit as st
import requests

st.title("AI News Bot")

topic = st.text_input("Topic", "technology, crypto")

if st.button("Run"):
    st.write("Running...")

    res = requests.get(f"https://your-vercel-url.vercel.app/api/run_news?topic={topic}")
    st.write(res.json())
