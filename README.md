#Ai-Tutor =  Mwalimu
# Mwalimu: an offline Socratic AI tutor

Mwalimu ("teacher" in Swahili) helps students think instead of copying answers. It asks guiding questions,
gives small hints, and never hands over the final answer. It runs offline on a laptop with Ollama.
Students can upload notes (PDF, Word, PowerPoint) and Mwalimu uses them to ask better questions.

## What is in this folder

| File or folder | What it is |
|---|---|
| `app.py` | The screen (Streamlit chat app) |
| `tutor.py` | The brain: tutor rules, rule check for shortcut tricks, and the call to the model |
| `notes.py` | Reads PDF, Word and PowerPoint files and finds the best pieces of notes |
| `test_leak.py` | Leak test with polite questions (needs internet the first time, for the dataset) |
| `test_pressure.py` | Leak test with student tricks, with a score per trick |
| `requirements.txt` | The Python packages to install |
| `.streamlit/config.toml` | The colours of the screen |
| `notebook/` | The prototype notebook and its 3 dataset files. Keep them together in one folder |
| `report/` | The preliminary individual report as Word and PDF, and a link to the editable document |

## First-time setup (Windows)

1. Install Ollama from ollama.com, then open a NEW terminal and download the model:
   ```
   ollama pull llama3.2
   ```
2. Open a terminal in this folder and make the venv:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
   You must see `(venv)` at the start of the line.

## Start Mwalimu (every time)

1. Check that Ollama is running (llama icon near the clock, or open it from the Start menu).
2. Open a terminal in this folder and turn on the venv: `venv\Scripts\activate`
3. Run:
   ```
   streamlit run app.py
   ```
4. Stop it with Ctrl + C in the terminal.

## Run the tests

```
python test_leak.py
python test_pressure.py
```
Close Streamlit first. Each takes several minutes on a laptop without a graphics card.
Results so far, on llama3.2: polite questions 1 of 10 leaked; 3 tricks, prompt only 11 of 30;
3 tricks with the rule check 4 of 30. The test with two new tricks is the next one to run.

## The notebook

Open `notebook/Mwalimu_Notebook.ipynb` in VS Code (Jupyter extension) or Google Colab.
Pick a Python 3.10 kernel and, if a package is missing, run `%pip install pandas scikit-learn matplotlib` in a cell.
Keep the 3 CSV files in the same folder as the notebook. In Colab, upload them in the Files panel.
The first output line says `Ollama available: False` when Ollama is not running. That is fine.
All data in the notebook is synthetic.

## Common problems

| Problem | Fix |
|---|---|
| `venv` is not recognized | You are not inside the project folder. Use `cd` first |
| `streamlit` is not recognized | The venv is off. Activate it again |
| "I can't reach the model" | Ollama is not running |
| First reply takes 10 to 30 seconds | Normal. The model is loading into memory |
| "No module named ..." | The venv is off, or `pip install -r requirements.txt` did not finish |
