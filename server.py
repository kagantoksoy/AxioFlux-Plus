from __future__ import annotations

import os
from typing import Optional
from urllib.parse import unquote

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from core.analytics_engine import AxioFluxAnalyticsEngine
from core.models import (
    ContextPayload,
    CsvUploadResponse,
    CurveAnalysisResponse,
    HealthResponse,
    ScenarioAnalysisResponse,
    WorkspacePayload,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_DIR = os.path.join(BASE_DIR, "ui")

app = FastAPI(
    title="AxioFlux+ — Dynamic Industry, Department & Decision Intelligence",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = AxioFluxAnalyticsEngine()

if os.path.isdir(UI_DIR):
    app.mount("/static", StaticFiles(directory=UI_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_index() -> FileResponse:
    index_path = os.path.join(UI_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="index.html not found.")
    return FileResponse(index_path, media_type="text/html; charset=utf-8")


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    ctx = engine.get_context()
    ws = engine.build_workspace_payload()
    return HealthResponse(
        status="ok",
        app="AxioFlux+",
        version="3.0.0",
        languages=["de", "en"],
        industry_id=ctx.get("industry_id"),
        department_id=ctx.get("department_id"),
        company_name=ctx.get("company_name"),
        custom_dataset=ctx.get("custom_dataset_name"),
        item_count=len(ws.get("items", [])),
    )


@app.get("/api/industries")
def search_industries(
    q: str = Query(default=""),
    limit: int = Query(default=45, ge=1, le=200),
) -> dict:
    matches = engine.search_industries(query=q, limit=limit)
    ctx = engine.get_context()
    return {
        "query": q,
        "count": len(matches),
        "total_catalog": ctx.get("total_catalog_industries", len(matches)),
        "industries": matches,
    }


@app.get("/api/departments")
def get_departments(industry_id: Optional[str] = Query(default=None)) -> dict:
    depts = engine.get_departments_for_industry(industry_id=industry_id)
    return {
        "industry_id": industry_id or engine.industry_id,
        "departments": [d.model_dump() for d in depts],
    }


@app.post("/api/context")
def set_context(payload: ContextPayload) -> dict:
    return engine.configure_context(
        industry_id=payload.industry_id,
        department_id=payload.department_id,
        company_name=payload.company_name,
        lang=payload.lang,
    )


@app.get("/api/workspace", response_model=WorkspacePayload)
def get_workspace() -> WorkspacePayload:
    return WorkspacePayload(**engine.build_workspace_payload())


@app.get("/api/curve/{code}", response_model=CurveAnalysisResponse)
def get_curve(
    code: str,
    price_shift_pct: float = Query(default=0.0, ge=-45.0, le=60.0),
) -> CurveAnalysisResponse:
    decoded_code = unquote(code).strip()
    if not decoded_code:
        raise HTTPException(status_code=400, detail="Item code cannot be empty.")
    try:
        data = engine.analyze_curve(code=decoded_code, price_shift_pct=price_shift_pct)
        return CurveAnalysisResponse(**data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/scenario", response_model=ScenarioAnalysisResponse)
def get_scenario(
    cost_shift_pct: float = Query(default=2.0, ge=-35.0, le=60.0),
    driver_shift_pct: float = Query(default=0.0, ge=-45.0, le=45.0),
) -> ScenarioAnalysisResponse:
    try:
        data = engine.simulate_scenario(
            cost_shift_pct=cost_shift_pct,
            driver_shift_pct=driver_shift_pct,
        )
        return ScenarioAnalysisResponse(**data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/template-csv", response_class=PlainTextResponse)
def download_template_csv() -> PlainTextResponse:
    csv_text = engine.template_csv()
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="axioflux_template.csv"'},
    )


@app.post("/api/upload-csv", response_model=CsvUploadResponse)
async def upload_csv(file: UploadFile = File(...)) -> CsvUploadResponse:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file.")
    raw = await file.read()
    try:
        info = engine.load_csv(raw_bytes=raw, filename=file.filename)
        cnt = int(info["count"])
        fname = str(info["filename"])
        return CsvUploadResponse(
            status="ok",
            dataset_name=fname,
            row_count=cnt,
            message_de=f"{cnt} Datensätze aus „{fname}“ erfolgreich geladen.",
            message_en=f"Successfully loaded {cnt} rows from '{fname}'.",
            warnings=[],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"CSV processing error: {exc}") from exc