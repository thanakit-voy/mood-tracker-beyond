# Mood Tracker

A kid-friendly Flask app to track moods and activities, get encouraging AI-generated quotes from [OpenRouter](https://openrouter.ai/), and browse your quote history.

Built with **Python, HTML, and CSS only** — no JavaScript.

## Features

- Pick a mood and activity with big emoji buttons
- Write a short message about your day
- Get a personalized encouraging quote (powered by OpenRouter)
- See your quote on the page after you submit
- History saved to `data/history.json`
- App colors change based on your latest mood

## Setup

### 1. Create a virtual environment

```bash
cd mood-tracker-beginner
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API key (optional)

Create a free API key at [OpenRouter Keys](https://openrouter.ai/keys).

Open `config.py` and paste your key:

```python
OPENROUTER_API_KEY = "your_actual_api_key_here"
```

You can also change the AI model:

```python
OPENROUTER_MODEL = "google/gemini-2.0-flash-001"
```

Browse models at [openrouter.ai/models](https://openrouter.ai/models).

Without an API key, the app still works using built-in fallback quotes.

### 4. Run the app

```bash
flask --app app run --debug
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Project structure

```
mood-tracker-beginner/
├── app.py              # Flask routes
├── config.py           # Moods, activities, API key
├── services/
│   ├── openrouter.py   # Quote generation (OpenRouter API)
│   └── storage.py      # JSON history
├── data/history.json   # Saved entries (auto-created)
├── templates/
│   ├── index.html      # Home page (form + quote)
│   └── history.html    # Quote history page
└── static/css/         # Styles only
```

## How it works

1. You fill out the form on the home page and click **Get My Quote!**
2. Flask receives the form (`POST /`), calls OpenRouter, saves to `data/history.json`
3. The same page reloads and shows your special quote at the top
4. **My Quotes** lists everything from the JSON file
