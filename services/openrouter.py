import requests

from config import ACTIVITIES, MOODS, OPENROUTER_API_KEY, OPENROUTER_MODEL

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

FALLBACK_QUOTES = {
    "happy": "You're shining bright today! Keep spreading that sunshine!",
    "sad": "It's okay to feel blue sometimes. Tomorrow can be a brand new day!",
    "excited": "Wow, your energy is amazing! Go chase those awesome dreams!",
    "calm": "You're doing great staying peaceful. Take a deep breath and smile!",
    "angry": "Big feelings are okay. Take a moment, then try something fun!",
    "tired": "Rest is super important. You deserve a cozy, happy break!",
}


def _build_prompt(mood: str, activity: str, message: str) -> str:
    mood_label = MOODS[mood]["label"]
    activity_label = ACTIVITIES[activity]["label"]
    return (
        f"You write short encouraging quotes for children (ages 6-12).\n"
        f"The child feels {mood_label} while {activity_label.lower()}.\n"
        f"They wrote: \"{message}\"\n\n"
        f"Write exactly ONE short encouraging quote (1-2 sentences, simple words).\n"
        f"Reference their mood, activity, and what they wrote.\n"
        f"Keep it positive, warm, and kid-friendly. No scary content.\n"
        f"Do NOT use markdown, quotation marks around the quote.\n"
        f"Output only the quote text."
    )


def generate_quote(mood: str, activity: str, message: str) -> str:
    if not OPENROUTER_API_KEY:
        print("No OpenRouter API key found")
        return FALLBACK_QUOTES.get(mood, FALLBACK_QUOTES["happy"])

    try:
        prompt = _build_prompt(mood, activity, message)
        print(f"Prompt: {prompt}")
        response = requests.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": OPENROUTER_MODEL,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        print(f"Response: {data}")
        text = data["choices"][0]["message"]["content"].strip()
        print(f"Text: {text}")
        if text:
            return text.strip('"\'')
    except Exception:
        pass

    return FALLBACK_QUOTES.get(mood, FALLBACK_QUOTES["happy"])
