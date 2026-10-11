"""Pick a model backend. Default: offline MockLLM. Optional: any OpenAI-compatible endpoint.

    export LAB_BACKEND=openai
    export OPENAI_BASE_URL=http://localhost:11434/v1   # e.g. Ollama on your Mac
    export OPENAI_API_KEY=ollama
    export LAB_MODEL=llama3.2:3b
"""
import json, os, urllib.request
from .mockllm import MockLLM

class OpenAICompat:
    def __init__(self):
        self.base = os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1").rstrip("/")
        self.key = os.environ.get("OPENAI_API_KEY", "none")
        self.model = os.environ.get("LAB_MODEL", "llama3.2:3b")

    def chat(self, system, user):
        body = json.dumps({"model": self.model, "temperature": 0.7,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(self.base + "/chat/completions", body,
                                     {"Content-Type": "application/json", "Authorization": "Bearer " + self.key})
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())["choices"][0]["message"]["content"]

def get_model(seed=7, **kw):
    if os.environ.get("LAB_BACKEND", "mock") == "openai":
        return OpenAICompat()
    return MockLLM(seed=seed, **kw)
