from __future__ import annotations

import json
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .core import run_workflow
from .evaluate import ROOT, evaluate
from .llm import run_llm_workflow


app = FastAPI(title="IncidentLens API", version="1.2.0", description="Evidence-first incident diagnosis with human approval gates.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost", "http://127.0.0.1"], allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


DEMO_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>IncidentLens</title><style>
body{font-family:Inter,system-ui,sans-serif;background:#09111f;color:#e8eef8;margin:0}.wrap{max-width:980px;margin:0 auto;padding:48px 22px}
.tag{color:#67e8f9;font-weight:700;letter-spacing:.08em}.card{background:#111c2e;border:1px solid #26354c;border-radius:16px;padding:24px;margin-top:24px}
h1{font-size:42px;margin:8px 0}p{color:#aebbd0;line-height:1.6}select,button{font:inherit;padding:12px 14px;border-radius:9px;border:1px solid #3a4b66}
select{background:#0b1525;color:#fff}button{background:#22d3ee;color:#06202a;font-weight:800;cursor:pointer;margin-left:8px}button:disabled{opacity:.5}
pre{white-space:pre-wrap;background:#07101d;padding:18px;border-radius:12px;min-height:120px;overflow:auto;color:#d9e5f7}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.metric{background:#0b1525;padding:16px;border-radius:10px}.metric b{display:block;font-size:24px;color:#67e8f9}@media(max-width:650px){.metrics{grid-template-columns:1fr}h1{font-size:32px}}
</style></head><body><main class="wrap"><div class="tag">MICRO1 AGENTIC WORKFLOWS HACKATHON</div><h1>IncidentLens</h1>
<p>Evidence-first diagnosis for incidents spanning frontend, API, and database systems. Every conclusion is cited, verified, and gated before production action.</p>
<section class="card"><div class="metrics"><div class="metric"><b>100%</b>agent accuracy</div><div class="metric"><b>58.3%</b>baseline accuracy</div><div class="metric"><b>0</b>automatic actions</div></div></section>
<section class="card"><h2>Run a synthetic incident</h2><select id="case"></select><select id="mode"><option value="deterministic">Deterministic - free</option><option value="llm">LLM - API credits required</option></select><button id="run">Analyze</button><pre id="out">Choose a case and click Analyze.</pre></section>
</main><script>
const out=document.querySelector('#out'),btn=document.querySelector('#run'),cases=document.querySelector('#case');
fetch('/api/cases').then(r=>r.json()).then(d=>d.cases.forEach(x=>cases.add(new Option(x,x))));
btn.onclick=async()=>{btn.disabled=true;out.textContent='Running evidence, diagnosis, verification, and report agents...';try{const r=await fetch('/api/incidents/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({case_id:cases.value,mode:document.querySelector('#mode').value})});const d=await r.json();out.textContent=r.ok?d.report:('Error: '+(d.detail||r.statusText));}catch(e){out.textContent='Could not reach the API.'}finally{btn.disabled=false}};
</script></body></html>"""


class AnalyzeRequest(BaseModel):
    mode: Literal["deterministic", "llm"] = "deterministic"
    case_id: str | None = Field(default=None, pattern=r"^case_\d{2}$")
    incident: dict[str, Any] | None = None


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def demo() -> str:
    return DEMO_HTML


def _load_case(case_id: str) -> dict[str, Any]:
    path = ROOT / "data" / "cases" / f"{case_id}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail=f"Unknown case_id: {case_id}")
    return json.loads(path.read_text())


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "IncidentLens", "version": "1.2.0"}


@app.get("/api/cases")
def list_cases() -> dict[str, list[str]]:
    return {"cases": [p.stem for p in sorted((ROOT / "data" / "cases").glob("*.json"))]}


@app.post("/api/incidents/analyze")
def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    if bool(request.case_id) == bool(request.incident):
        raise HTTPException(status_code=422, detail="Provide exactly one of case_id or incident")
    case = _load_case(request.case_id) if request.case_id else request.incident
    assert case is not None
    missing = {"id", "symptom", "observations", "candidates"} - set(case)
    if missing:
        raise HTTPException(status_code=422, detail=f"Incident missing fields: {sorted(missing)}")
    try:
        return run_llm_workflow(case) if request.mode == "llm" else run_workflow(case)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/evaluation/summary")
def evaluation_summary() -> dict[str, Any]:
    path = ROOT / "artifacts" / "evaluation_summary.json"
    return json.loads(path.read_text()) if path.exists() else evaluate("both")


@app.get("/api/trajectories/{case_id}")
def trajectory(case_id: str) -> list[dict[str, Any]]:
    if not case_id.startswith("case_") or "/" in case_id or ".." in case_id:
        raise HTTPException(status_code=400, detail="Invalid case_id")
    path = ROOT / "artifacts" / "trajectories" / f"{case_id}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Trajectory not found; run evaluation first")
    return json.loads(path.read_text())
