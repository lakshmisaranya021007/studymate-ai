# StudyMate AI

A web app that helps college students study. It has a Python Flask backend and uses Google Gemini.

| Tool | What it does |
|---|---|
| Chat Tutor | Answers academic questions and follow-up questions |
| Notes Summarizer | Summarizes pasted notes, or a .txt, .md or .pdf file |
| Quiz Generator | Makes multiple-choice questions, marks your answers and explains them |
| Study Planner | Builds a daily timetable from your subjects, exam dates and free hours |
| Concept Explainer | Explains a hard idea in simple words with an example |

## What you need

- Python 3.11 or newer. Check with `python --version`. Get it from https://www.python.org/downloads/ and tick **Add python.exe to PATH** when you install it.
- An internet connection.
- A Gemini API key. You can create one for free.

## The easy way on Windows

Open the `studymate-ai` folder in File Explorer and double-click **start.bat**. The first time, it installs what the app needs and helps you add your Gemini key. After that, it starts the app and opens your browser. Keep the black window open while you use the app, and close it to stop.

If you prefer to type the commands yourself, follow the next section.

## Set up on Windows with commands

Open the `studymate-ai` folder in VS Code, then choose **Terminal > New Terminal**. Run these commands one at a time.

**1. Create a virtual environment.** This is a private place for the packages this project needs.

```powershell
python -m venv .venv
```

**2. Activate it.** Your prompt then starts with `(.venv)`.

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell says that running scripts is disabled, run this line and then activate again. It changes the setting for this terminal window only.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**3. Install the packages.**

```powershell
python -m pip install -r requirements.txt
```

**4. Create your `.env` file.**

```powershell
Copy-Item .env.example .env
```

**5. Add your Gemini key.** Open https://aistudio.google.com/apikey, create a key and copy it. Open `.env` in VS Code, replace `replace_with_your_key` with your key and save the file:

```
GEMINI_API_KEY=paste_your_key_here
```

Keep this key private. Do not paste it in a chat, a screenshot or GitHub. The `.gitignore` file stops Git from uploading `.env`.

**6. Start the app.**

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser. Press Ctrl + C in the terminal to stop the app.

Next time, you only need steps 2 and 6.

## Set up on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env      # then put your key in .env
python app.py
```

## Settings in .env

| Name | Meaning |
|---|---|
| `GEMINI_API_KEY` | Your private key |
| `GEMINI_MODEL` | The Gemini model. The default is `gemini-3.5-flash-lite`. `gemini-3.8-flash` gives stronger answers, but its free daily limit may be much lower. See your limits at https://aistudio.google.com/rate-limit |
| `FLASK_DEBUG` | `true` restarts the app when you edit the code. Keep it `false` otherwise |

Restart the app after you change `.env`.

## Fix common problems

| What you see | What to do |
|---|---|
| "The AI is not connected yet" | The file must be named exactly `.env`, not `.env.txt`, and must be next to `app.py`. Save it and restart the app. |
| "Gemini rejected the API key" | Copy the key again from Google AI Studio, with no spaces. |
| "You have reached the Gemini usage limit" | Wait a minute. If it continues, the free daily limit is used up. |
| "The Gemini model was not found" | Google may have retired the model. Choose a current one from https://ai.google.dev/gemini-api/docs/models |
| "Could not reach the StudyMate server" | Start the app again with `python app.py`. |
| `No module named flask` | Activate the virtual environment (step 2), then do step 3 again. |
| `python` is not recognized | Install Python again with **Add python.exe to PATH** ticked. |
| Port 5000 is already in use | Close the other program, or change `port=5000` in the last line of `app.py`. |
| "No text was found in this file" | The PDF is a scan. Copy or type the text instead. |

## Run the tests

```powershell
python -m pytest
```

The tests use a fake Gemini, so they need no key. Results are in [docs/testing-checklist.md](docs/testing-checklist.md).

## Files

```
studymate-ai/
  start.bat                  Double-click to run the app on Windows
  open_browser.py            Used by start.bat to open the browser
  app.py                     Flask server and routes
  services/
    ai_service.py            The only file that calls Gemini
    prompts.py               Instructions for each tool
    validators.py            Checks on the input and on the AI's quizzes and plans
    file_reader.py           Reads uploaded notes
  templates/index.html       The page
  static/css/style.css       The design
  static/js/app.js           What happens in the browser
  static/vendor/, fonts/     Ready-made libraries and fonts
  tests/                     Automated tests
  docs/                      Project documentation, testing checklist, demo script
  requirements.txt           Packages to install
  .env.example               Template for your .env file
```

The app runs on your own computer. Before you put it on the internet, add a production server and a limit on requests, because every visitor would use your Gemini quota.
