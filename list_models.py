import requests
import os
from dotenv import load_dotenv

load_dotenv()

def list_ollama_models():
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    api_key = os.getenv("OLLAMA_API_KEY", "")
    
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    
    url = f"{base_url.rstrip('/')}/api/tags"
    
    print(f"Connecting to Ollama at {base_url}...")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        models = response.json()
        print("\nAvailable Ollama Models:")
        for model in models['models']:
            print(f"- {model['name']} (Size: {model['size'] / 1e9:.2f} GB)")
    except Exception as e:
        print(f"Error connecting to Ollama: {e}")

if __name__ == "__main__":
    list_ollama_models()
