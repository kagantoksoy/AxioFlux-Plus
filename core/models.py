from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

LangCode = Literal["de", "en"]
CostDriverType = Literal["variable", "fixed", "semi_fixed", "step_fixed"]
AnalysisMethodType = Literal[
    "cost_structure",
    "working_capital_credit",
    "price_elasticity_curve",
    "segment_unit_economics",
    "scenario_stress_test",
    "abc_xyz_inventory",
    "breakeven_margin",
    "cashflow_aging",
]


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    languages: List[str]
    industry_id: Optional[str] = None
    department_id: Optional[str] = None
    company_name: Optional[str] = None
    custom_dataset: Optional[str] = None
    item_count: int = 0


class CsvUploadResponse(BaseModel):
    status: str
    dataset_name: str
    row_count: int
    message_de: str
    message_en: str
    warnings: List[str] = Field(default_factory=list)


class IndustryOption(BaseModel):
    id: str
    domain_id: str
    code: str
    name_de: str
    name_en: str
    domain_de: str
    domain_en: str
    keywords: List[str] = Field(default_factory=list)
    default_company_de: str
    default_company_en: str
    revenue_label_de: str
    revenue_label_en: str
    primary_unit_de: str
    primary_unit_en: str


class DepartmentOption(BaseModel):
    id: str
    name_de: str
    name_en: str
    focus_de: str
    focus_en: str
    methods: List[AnalysisMethodType] = Field(default_factory=list)
    recommended_module_ids: List[str] = Field(default_factory=list)


class ContextPayload(BaseModel):
    industry_id: str = Field(default="ind-mfg-machinery", min_length=2, max_length=120)
    department_id: Optional[str] = Field(default=None, max_length=120)
    company_name: Optional[str] = Field(default=None, max_length=140)
    lang: LangCode = Field(default="de")


class CostLineItem(BaseModel):
    code: str
    name_de: str
    name_en: str
    category_de: str
    category_en: str
    driver: CostDriverType
    flow_type: Literal["purchase_cost", "operating_expense", "financing_cost", "direct_delivery"] = "operating_expense"
    monthly_amount: float
    unit_cost: float
    monthly_units: float
    variance_pct: float
    payment_term_days: int = 30
    supplier_or_account_de: str = ""
    supplier_or_account_en: str = ""


class FinanceSnapshot(BaseModel):
    monthly_revenue: float
    monthly_purchases: float
    monthly_opex: float
    gross_profit: float
    operating_profit: float
    receivables: float
    payables: float
    inventory_value: float
    cash_on_hand: float
    loans_total: float
    credit_line_used: float
    interest_rate_pct: float
    monthly_loan_interest: float
    dso_days: int
    dpo_days: int
    dio_days: int
    ccc_days: int
    net_working_capital: float
    debt_to_equity_ratio: float
    overdue_receivables: float
    upcoming_payables_14d: float


class SegmentProfile(BaseModel):
    id: str
    name_de: str
    name_en: str
    channel_de: str
    channel_en: str
    revenue_share_pct: float
    avg_order_value: float
    orders_per_month: int
    retention_pct: float
    gross_margin_pct: float
    payment_days: int
    risk_tier_de: str
    risk_tier_en: str


class ModuleDescriptor(BaseModel):
    id: str
    tag_de: str
    tag_en: str
    title_de: str
    title_en: str
    desc_de: str
    desc_en: str
    method: AnalysisMethodType
    badge_de: str
    badge_en: str


class CatalogItem(BaseModel):
    code: str
    name_de: str
    name_en: str
    category_de: str
    category_en: str
    trade_mode_de: str
    trade_mode_en: str
    current_price: float
    optimal_price: float
    unit_cost: float
    elasticity: float
    monthly_units: int
    lead_time_days: int
    partner_de: str
    partner_en: str
    monthly_revenue: float
    monthly_cost: float
    monthly_profit: float
    margin_pct: float
    abc_class: str
    xyz_class: str


class PricingSimulationResponse(BaseModel):
    code: str
    name_de: str
    name_en: str
    category_de: str
    category_en: str
    base_price: float
    optimal_price: float
    candidate_price: float
    price_shift_pct: float
    unit_cost: float
    unit_margin_candidate: float
    elasticity: float
    base_units: int
    optimal_units: float
    candidate_units: float
    price_grid: List[float]
    demand_grid: List[float]
    revenue_grid: List[float]
    cost_grid: List[float]
    profit_grid: List[float]
    margin_pct_grid: List[float]
    base_revenue: float
    optimal_revenue: float
    candidate_revenue: float
    base_profit: float
    optimal_profit: float
    candidate_profit: float
    profit_delta_vs_base: float
    profit_delta_vs_optimal: float
    breakeven_units: float
    wtp_prices: List[float]
    wtp_acceptance_pct: List[float]
    price_floor: float
    price_ceiling: float
    commentary: Dict[str, str] = Field(default_factory=dict)


class CurveAnalysisResponse(PricingSimulationResponse):
    pass


class ScenarioAnalysisResponse(BaseModel):
    industry_id: str
    department_id: str
    cost_shift_pct: float
    driver_shift_pct: float
    primary_metric_label_de: str
    primary_metric_label_en: str
    base_primary_val: float
    sim_primary_val: float
    primary_delta_eur: float
    primary_delta_pct: float
    secondary_metric_label_de: str
    secondary_metric_label_en: str
    base_secondary_val: float
    sim_secondary_val: float
    tertiary_metric_label_de: str
    tertiary_metric_label_en: str
    sim_tertiary_val: float
    waterfall_steps: List[Dict[str, Any]] = Field(default_factory=list)
    mc_p10: float
    mc_p50: float
    mc_p90: float
    mc_hist_x: List[float]
    mc_hist_y: List[int]
    commentary: Dict[str, str] = Field(default_factory=dict)


class WorkspacePayload(BaseModel):
    context: Dict[str, Any]
    available_departments: List[DepartmentOption]
    kpis: List[Dict[str, Any]]
    modules: List[ModuleDescriptor]
    cost_lines: List[CostLineItem]
    items: List[CatalogItem]
    finance: FinanceSnapshot
    segments: List[SegmentProfile]
    narratives: Dict[str, Dict[str, str]]