# RepoReady
Checks a project folder before you push it to GitHub. It looks for likely secrets,
risky files, empty files and missing setup details, and can draft a README with a local model.

## How to run
    pip install -r requirements.txt
    streamlit run app.py

The README helper also needs Ollama with llama3.2.

## Limitations
Pattern matching misses some secrets and can raise false alarms. It does not scan Git
history, and reads only the top-level .gitignore.