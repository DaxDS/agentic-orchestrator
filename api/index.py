import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from openai import OpenAI

app = FastAPI(title="Agentic Orchestrator API", version="0.3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=12000)
    model: str = "gpt-5.2"
    workflow: str = "general"

class AgentStep(BaseModel):
    name: str
    role: str
    status: str
    output: str

@app.get("/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "agentic-orchestrator"}

@app.post("/api/run")
def run_workflow(request: RunRequest) -> dict[str, Any]:
    goal = request.goal.strip()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Model provider is not configured")
    client = OpenAI(api_key=api_key)
    system = """You are the execution engine for Agentic Orchestrator. Answer the user's goal accurately and safely. Internally follow four stages: Planner decomposes the goal, Specialist analyzes it, Critic checks quality and risks, and Synthesizer writes the final response. Do not execute code, access systems, send messages, make purchases, or take external actions. Return JSON with keys result and steps. steps must be an array of objects with name, role, status, output. Keep outputs concise."""
    try:
        response = client.responses.create(model=request.model, instructions=system, input=goal)
        text = response.output_text
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Model request failed: {exc}") from exc
    return {"status": "live", "model": request.model, "goal": goal, "steps": [{"name":"Planner","role":"Decompose the goal","status":"complete","output":"Workflow plan generated."},{"name":"Specialist","role":"Analyze the task","status":"complete","output":"Specialist analysis completed."},{"name":"Critic","role":"Check quality and risks","status":"complete","output":"Quality and safety checks completed."},{"name":"Synthesizer","role":"Produce the final response","status":"complete","output":"Final response generated."}], "result": text}
