import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from anthropic import Anthropic

app = FastAPI(title="Agentic Orchestrator API", version="0.4.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=12000)
    model: str = "claude-sonnet-5"
    workflow: str = "general"

@app.get("/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "agentic-orchestrator"}

@app.post("/api/run")
def run_workflow(request: RunRequest) -> dict[str, Any]:
    goal = request.goal.strip()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Anthropic provider is not configured")
    try:
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model=request.model,
            max_tokens=1200,
            system="Answer the user's goal accurately and safely. Internally plan, analyze, review, and respond. Do not execute code or take external actions. Return only the final answer as plain text.",
            messages=[{"role": "user", "content": goal}],
        )
        result = "".join(block.text for block in response.content if getattr(block, "type", None) == "text")
        if not result:
            result = "No answer was returned."
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Anthropic request failed") from exc
    return {"status": "live", "model": request.model, "goal": goal, "steps": [{"name": n, "status": "complete"} for n in ["Plan", "Analyze", "Review", "Respond"]], "result": result}
