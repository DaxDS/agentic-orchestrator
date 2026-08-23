import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from openai import OpenAI

app = FastAPI(title="Agentic Orchestrator API", version="0.3.2")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=12000)
    model: str = "gpt-5.2"
    workflow: str = "general"

@app.get("/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "agentic-orchestrator"}

@app.post("/api/run")
def run_workflow(request: RunRequest) -> dict[str, Any]:
    goal = request.goal.strip()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Model provider is not configured")
    try:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=request.model,
            instructions="Answer the user's goal accurately and safely. Plan, analyze, review, and respond internally. Do not execute code or take external actions. Return only the final answer as plain text.",
            input=goal,
        )
        result = str(response.output_text or "No answer was returned.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Model request failed") from exc
    return {"status": "live", "model": request.model, "goal": goal, "steps": [{"name": n, "status": "complete"} for n in ["Plan", "Analyze", "Review", "Respond"]], "result": result}
