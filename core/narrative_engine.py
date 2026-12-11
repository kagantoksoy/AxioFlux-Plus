from __future__ import annotations

from typing import Any, Dict, List


class AxioFluxNarrativeEngine:
    """
    Generates context-aware executive narratives in German (DE) and English (EN)
    tailored to the selected industry, department, cost drivers, trade/credit
    balances, customer segments, and scenario simulations.
    """

    @staticmethod
    def context_summary(
        industry_de: str,
        industry_en: str,
        department_de: str,
        department_en: str,
        focus_de: str,
        focus_en: str,
    ) -> Dict[str, str]:
        return {
            "de": f"{industry_de} — {department_de}: {focus_de}",
            "en": f"{industry_en} — {department_en}: {focus_en}",
        }

    @staticmethod
    def cost_analysis_note(
        cost_lines: List[Dict[str, Any]],
        monthly_revenue: float,
    ) -> Dict[str, str]:
        if not cost_lines:
            return {
                "de": "Für diese Kombination liegen aktuell keine Kostenpositionen vor.",
                "en": "No cost line items are currently registered for this combination.",
            }

        top_line = max(cost_lines, key=lambda x: float(x.get("monthly_amount", 0.0)))
        total_cost = sum(float(x.get("monthly_amount", 0.0)) for x in cost_lines)
        purchase_cost = sum(
            float(x.get("monthly_amount", 0.0))
            for x in cost_lines
            if x.get("flow_type") in ("purchase_cost", "direct_delivery")
        )
        top_share = (float(top_line.get("monthly_amount", 0.0)) / max(total_cost, 1.0)) * 100.0
        cost_burden_pct = (total_cost / max(monthly_revenue, 1.0)) * 100.0
        purchase_share_pct = (purchase_cost / max(total_cost, 1.0)) * 100.0

        return {
            "de": (
                f"Monatliche Gesamtkosten betragen {total_cost:,.0f} EUR ({cost_burden_pct:.1f}% vom Umsatz); "
                f"Einkaufs- & Direkteinsatzkosten machen {purchase_share_pct:.1f}% aus. "
                f"Haupttreiber ist „{top_line.get('name_de', top_line.get('code'))}“ ({top_share:.1f}%)."
            ),
            "en": (
                f"Total monthly cost reaches {total_cost:,.0f} EUR ({cost_burden_pct:.1f}% of revenue); "
                f"purchasing & direct delivery account for {purchase_share_pct:.1f}%. "
                f"Top driver is '{top_line.get('name_en', top_line.get('code'))}' ({top_share:.1f}%)."
            ),
        }

    @staticmethod
    def finance_credit_note(fin: Dict[str, Any]) -> Dict[str, str]:
        ar = float(fin.get("receivables", 0.0))
        ap = float(fin.get("payables", 0.0))
        loans = float(fin.get("loans_total", 0.0))
        interest_mo = float(fin.get("monthly_loan_interest", 0.0))
        ccc = int(fin.get("ccc_days", 0))
        nwc = float(fin.get("net_working_capital", 0.0))

        return {
            "de": (
                f"Forderungen: {ar:,.0f} EUR, Verbindlichkeiten: {ap:,.0f} EUR, Kreditbestand: {loans:,.0f} EUR "
                f"(Zinslast ca. {interest_mo:,.0f} EUR/Monat). CCC: {ccc} Tage, Net Working Capital: {nwc:,.0f} EUR."
            ),
            "en": (
                f"Receivables: {ar:,.0f} EUR, Payables: {ap:,.0f} EUR, Loans: {loans:,.0f} EUR "
                f"(interest ~{interest_mo:,.0f} EUR/mo). CCC: {ccc} days, Net Working Capital: {nwc:,.0f} EUR."
            ),
        }

    @staticmethod
    def curve_pricing_note(sim: Dict[str, Any]) -> Dict[str, str]:
        name_de = sim.get("name_de", sim.get("code", ""))
        name_en = sim.get("name_en", sim.get("code", ""))
        opt_p = float(sim.get("optimal_price", 0.0))
        cand_p = float(sim.get("candidate_price", 0.0))
        delta = float(sim.get("profit_delta_vs_base", 0.0))
        be_units = float(sim.get("breakeven_units", 0.0))

        return {
            "de": (
                f"„{name_de}“: Modell-Optimalpreis {opt_p:,.2f} EUR, Kandidatenpreis {cand_p:,.2f} EUR. "
                f"Gewinnveränderung zur Basis: {delta:+,.0f} EUR/Monat; Break-Even bei {be_units:,.0f} Einheiten."
            ),
            "en": (
                f"'{name_en}': Model optimal price {opt_p:,.2f} EUR, candidate price {cand_p:,.2f} EUR. "
                f"Profit delta vs. baseline: {delta:+,.0f} EUR/mo; break-even at {be_units:,.0f} units."
            ),
        }

    @staticmethod
    def segment_note(segments: List[Dict[str, Any]]) -> Dict[str, str]:
        if not segments:
            return {
                "de": "Keine Kundensegmente hinterlegt.",
                "en": "No customer segments configured.",
            }
        top_seg = max(segments, key=lambda s: float(s.get("revenue_share_pct", 0.0)))
        best_margin_seg = max(segments, key=lambda s: float(s.get("gross_margin_pct", 0.0)))

        return {
            "de": (
                f"Umsatzstärkstes Segment ist „{top_seg.get('name_de')}“ ({top_seg.get('revenue_share_pct', 0):.0f}% Anteil); "
                f"höchste Bruttomarge erzielt „{best_margin_seg.get('name_de')}“ ({best_margin_seg.get('gross_margin_pct', 0):.1f}%)."
            ),
            "en": (
                f"Largest revenue segment is '{top_seg.get('name_en')}' ({top_seg.get('revenue_share_pct', 0):.0f}% share); "
                f"highest gross margin is '{best_margin_seg.get('name_en')}' ({best_margin_seg.get('gross_margin_pct', 0):.1f}%)."
            ),
        }

    @staticmethod
    def scenario_note(res: Dict[str, Any]) -> Dict[str, str]:
        delta_eur = float(res.get("primary_delta_eur", 0.0))
        delta_pct = float(res.get("primary_delta_pct", 0.0))
        lbl_de = res.get("primary_metric_label_de", "Zielgröße")
        lbl_en = res.get("primary_metric_label_en", "Target Metric")

        return {
            "de": f"{lbl_de} verändert sich um {delta_eur:+,.0f} EUR ({delta_pct:+.1f}%) gegenüber der Basis.",
            "en": f"{lbl_en} shifts by {delta_eur:+,.0f} EUR ({delta_pct:+.1f}%) versus baseline.",
        }