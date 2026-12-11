"""AxioFlux+ — Dynamic Industry, Department & Decision Intelligence Package."""

from core.analytics_engine import AxioFluxAnalyticsEngine
from core.models import (
    CatalogItem,
    ContextPayload,
    CostLineItem,
    CsvUploadResponse,
    CurveAnalysisResponse,
    DepartmentOption,
    FinanceSnapshot,
    HealthResponse,
    IndustryOption,
    ModuleDescriptor,
    PricingSimulationResponse,
    ScenarioAnalysisResponse,
    SegmentProfile,
    WorkspacePayload,
)
from core.narrative_engine import AxioFluxNarrativeEngine

__version__ = "3.0.0"

__all__ = [
    "__version__",
    "AxioFluxAnalyticsEngine",
    "AxioFluxNarrativeEngine",
    "HealthResponse",
    "CsvUploadResponse",
    "IndustryOption",
    "DepartmentOption",
    "ContextPayload",
    "CostLineItem",
    "FinanceSnapshot",
    "SegmentProfile",
    "ModuleDescriptor",
    "CatalogItem",
    "PricingSimulationResponse",
    "CurveAnalysisResponse",
    "ScenarioAnalysisResponse",
    "WorkspacePayload",
]