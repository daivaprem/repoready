import requests
import streamlit as st

from readme_helper import draft
from scanner import scan

st.title("RepoReady")
st.caption("Check a project before you push it to GitHub.")
folder = st.text_input("Project folder path").strip().strip('"')

if st.button("Check") and folder:
    try:
        results = scan(folder)
    except (ValueError, OSError) as error:
        st.error(str(error))
    else:
        if not results:
            st.success("No problems found by these checks. This does not guarantee it is safe.")
        show = {"HIGH": st.error, "MEDIUM": st.warning, "LOW": st.info}
        for level in show:
            for found_level, file, problem in results:
                if found_level == level:
                    show[level](f"{level} · {file} · {problem}")

st.subheader("README helper")
description = st.text_area("What does your project do? (one or two lines)")
if st.button("Draft README") and folder and description:
    try:
        text = draft(folder, description)
        st.code(text, language="markdown")
        st.caption("Check every line before using it. Your files were not changed.")
    except (requests.RequestException, OSError, KeyError) as error:
        st.error(f"Could not draft. Is Ollama running? {error}")