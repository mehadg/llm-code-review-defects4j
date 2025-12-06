import json
import subprocess
import requests
from abc import ABC, abstractmethod
from typing import Dict, Any
from pathlib import Path

class LLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass

class LocalLlamaClient(LLMClient):
    """Client for locally-running Llama-3 via llama.cpp."""
    
    def __init__(self, model_path: str, max_tokens: int = 512, temperature: float = 0.0):
        self.model_path = model_path
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.server_url = "http://localhost:8000/v1/completions"  # Adjust if using different port
    
    def generate(self, prompt: str) -> str:
        """
        Call local llama.cpp server.
        Assumes server is running: ./main -m model.gguf --listen 127.0.0.1 -n 512 -ngl 35
        """
        
        payload = {
            "prompt": prompt,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": 0.95
        }
        
        try:
            response = requests.post(self.server_url, json=payload, timeout=300)
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['text'].strip()
        except Exception as e:
            print(f"Error calling Llama server: {e}")
            return ""

class LocalMistralClient(LLMClient):
    """Client for locally-running Mistral-7B via llama.cpp."""
    
    def __init__(self, model_path: str, max_tokens: int = 512, temperature: float = 0.0):
        self.model_path = model_path
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.server_url = "http://localhost:8001/v1/completions"  # Different port from Llama
    
    def generate(self, prompt: str) -> str:
        """
        Call local llama.cpp server for Mistral.
        Assumes server running on port 8001.
        """
        
        payload = {
            "prompt": prompt,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": 0.95
        }
        
        try:
            response = requests.post(self.server_url, json=payload, timeout=300)
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['text'].strip()
        except Exception as e:
            print(f"Error calling Mistral server: {e}")
            return ""

class OllamaClient(LLMClient):
    """Client for Ollama-hosted models."""
    
    def __init__(self, model_name: str, base_url: str = "http://localhost:11434", temperature: float = 0.0):
        self.model_name = model_name
        self.base_url = base_url
        self.temperature = temperature
    
    def generate(self, prompt: str) -> str:
        """Call Ollama API."""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "temperature": self.temperature,
                    "stream": False
                },
                timeout=300
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return ""

def get_llm_client(model_name: str, config: Dict[str, Any]) -> LLMClient:
    """Factory function to instantiate the right LLM client."""
    backend = config.get("backend", "ollama")
    
    if backend == "ollama":
        ollama_model_map = {
            "llama3": "llama3",
            "mistral7b": "mistral:7b"
        }
        model_id = ollama_model_map.get(model_name, model_name)
        return OllamaClient(model_id)
    elif model_name == "llama3":
        return LocalLlamaClient(
            model_path=config['model_path'],
            max_tokens=512,
            temperature=0.0
        )
    elif model_name == "mistral7b":
        return LocalMistralClient(
            model_path=config['model_path'],
            max_tokens=512,
            temperature=0.0
        )
    else:
        raise ValueError(f"Unknown model: {model_name}")