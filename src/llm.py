from __future__ import annotations
import os
from dataclasses import dataclass
from typing import List
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Message:
    role: str
    content: str

class OpenAILLM:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY not set in environment")
        self.client = OpenAI(api_key=self.api_key)

    def chat(self, messages: List[Message]) -> str:
        payload = [{"role": m.role, "content": m.content} for m in messages]
        resp = self.client.chat.completions.create(model=self.model, messages=payload)
        return resp.choices[0].message.content

def get_llm() -> OpenAILLM:
    return OpenAILLM()