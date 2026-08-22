"""FastAPI entrypoint for Vercel deployment.

Vercel's Python runtime requires a top-level `app`, `application`, or
`handler` variable. This file exposes the orchestrator starter as a
simple web API so Vercel can build and serve it correctly.
"""
from fastapi import FastAPI
from pydantic import BaseModel

from src.orchestrator_starter.orchestrator import create_default_orchestrator

app = FastAPI(title="Agentic Orchestrator API")
orch = create_default_orchestrator()


class RunRequest(BaseModel):
    prompt: str


@app.get("/")
def health():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "agentic-orchestrator"}


@app.post("/run")
def run(req: RunRequest):
    """Run the orchestrator on a given prompt and return the result."""
    result = orch.run(req.prompt)
    return result
