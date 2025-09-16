import requests
from dataclasses import dataclass
from dotenv import load_dotenv
import os

load_dotenv()

class LiteLLM:
    @dataclass
    class Result:
        content: str

    def __init__(self, model, api_base, api_key, temperature=0):
        self.model = model
        self.api_base = api_base
        self.api_key = api_key
        self.temperature = temperature

    def invoke(self, prompt):
        response = requests.post(
            self.api_base,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature
            },
            timeout=90
        )
        response.raise_for_status()
        return self.Result(response.json()["choices"][0]["message"]["content"])


# Initialize the LLM instance
llm = LiteLLM(
    model=os.getenv("model"),
    api_base=os.getenv("api_base"),
    api_key=os.getenv("api_key"),
    temperature=int(os.getenv("temperature"))
)
