import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Agentic Orchestrator API", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=12000)
    model: str = "default"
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
    if not goal:
        raise HTTPException(status_code=400, detail="A goal is required")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        steps = [
            AgentStep(name="Planner", role="Decompose the goal", status="demo", output="Goal accepted and decomposed into an executable workflow."),
            AgentStep(name="Specialist", role="Analyze the task", status="demo", output="Specialist analysis is available when a model provider is configured."),
            AgentStep(name="Critic", role="Check quality and risks", status="demo", output="Quality checks are ready; no external action was taken."),
            AgentStep(name="Synthesizer", role="Produce the final response", status="demo", output=f"Workflow prepared for: {goal}"),
        ]
        return {"status": "demo", "model": request.model, "goal": goal, "steps": [step.model_dump() for step in steps], "result": f"Demo workflow completed for: {goal}. Add a model provider key to generate a live answer."}
    raise HTTPException(status_code=501, detail="Live model execution adapter is not configured yet")
