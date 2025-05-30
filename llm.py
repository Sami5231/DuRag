import requests
# === Send prompt to Ollama ===
# This module handles the interaction with the Ollama API to generate responses based on user prompts.

OLLAMA_URL = "http://host.docker.internal:11434/api/generate"
DEFAULT_MODEL = "mistral"

def load_prompt(path="config/prompt.txt"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception as e:
        print(f"⚠️ Failed to load system prompt: {e}")
        return "You are a helpful assistant."

def query_ollama(prompt, model=DEFAULT_MODEL, system_prompt=None):
    if not system_prompt:
        system_prompt = load_prompt()

    payload = {
        "model": model,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=30)
        return response.json().get("response", "").strip()
    except Exception as e:
        print("❌ Error querying Ollama:", e)
        return "Error: failed to get a response from LLM."


    try:
        response = requests.post(OLLAMA_URL, json=payload)
        return response.json().get("response", "").strip()
    except Exception as e:
        print("❌ Error querying Ollama:", e)
        print("Response text:\n", response.text)
        return ""
