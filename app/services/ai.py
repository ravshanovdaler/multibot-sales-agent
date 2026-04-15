import requests
import asyncio
from app.core.config import settings
from typing import List

def get_headers():
    headers = {"Content-Type": "application/json"}
    if settings.OLLAMA_API_KEY:
        headers["Authorization"] = f"Bearer {settings.OLLAMA_API_KEY}"
    return headers

async def check_ollama_connection() -> dict:
    """Test if Ollama is reachable. Returns status dict."""
    base_url = settings.OLLAMA_BASE_URL.rstrip('/')
    def _check():
        try:
            resp = requests.get(base_url, timeout=5)
            return {"status": "ok", "url": base_url, "response": resp.text}
        except requests.ConnectionError as e:
            return {"status": "error", "url": base_url, "error": str(e),
                    "hint": "If running in Docker, make sure OLLAMA_BASE_URL uses 'host.docker.internal' instead of 'localhost'"}
        except Exception as e:
            return {"status": "error", "url": base_url, "error": str(e)}
    return await asyncio.to_thread(_check)

async def get_embedding(text: str) -> List[float]:
    """Generates embeddings using Ollama's /api/embeddings endpoint (sync requests version)."""
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/embeddings"
    payload = {
        "model": settings.OLLAMA_EMBEDDING_MODEL,
        "prompt": text
    }
    
    # Using asyncio.to_thread to avoid blocking the event loop with synchronous requests
    def _call():
        response = requests.post(url, json=payload, headers=get_headers(), timeout=30)
        response.raise_for_status()
        return response.json()['embedding']
    
    try:
        return await asyncio.to_thread(_call)
    except requests.ConnectionError as e:
        print(f"Error connecting to Ollama at {url}: {e}")
        print(f"HINT: If running inside Docker, use 'host.docker.internal' instead of 'localhost' in OLLAMA_BASE_URL")
        raise e
    except Exception as e:
        print(f"Error generating embedding with Ollama at {url}: {e}")
        raise e

async def generate_answer(query: str, context: str) -> str:
    """Generates an answer using Ollama's /api/generate endpoint (sync requests version)."""
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    prompt = f"""
    You are a sales assistant for a company. 
    Use the following pieces of knowledge to answer the user's question. 
    If the knowledge does not contain the answer, say "I don't know for now, please contact our support."
    Do not use any external knowledge.
    
    Knowledge:
    {context}
    
    User Question: {query}
    
    Answer:
    """
    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }
    
    def _call():
        response = requests.post(url, json=payload, headers=get_headers(), timeout=60)
        response.raise_for_status()
        return response.json()['response']
    
    try:
        return await asyncio.to_thread(_call)
    except Exception as e:
        print(f"Error generating answer with Ollama (requests): {e}")
        return "I'm sorry, I'm having trouble connecting to my brain! Please try again later."
