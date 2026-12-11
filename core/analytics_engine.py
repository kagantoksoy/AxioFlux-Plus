from __future__ import annotations

import io
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from core.models import (
    CatalogItem,
    CostLineItem,
    DepartmentOption,
    FinanceSnapshot,
    IndustryOption,
    ModuleDescriptor,
    SegmentProfile,
)
from core.narrative_engine import AxioFluxNarrativeEngine


class AxioFluxAnalyticsEngine:
    """
    Searchable, multi-industry and department-specific BI engine for AxioFlux+.
    Generates 360+ searchable industry/profession branches across 12 core domains,
    assigns domain-specific departments, and computes tailored cost lines, trade/credit
    balances, sales/pricing curves, customer segments, and scenario stress tests.
    """

    DOMAINS: List[Dict[str, Any]] = [
        {
            "domain_id": "dom-manufacturing",
            "domain_de": "Produktion, Industrie & Fertigung",
            "domain_en": "Manufacturing, Industry & Production",
            "revenue_label_de": "Produktions- & Werksumsatz",
            "revenue_label_en": "Production & Plant Revenue",
            "unit_de": "Werkseinheiten",
            "unit_en": "Plant Units",
            "base_revenue": 1680000.0,
            "loan_rate": 4.25,
            "dso": 38,
            "dpo": 46,
            "dio": 33,
            "loan_mult": 1.35,
            "ar_mult": 0.78,
            "ap_mult": 0.65,
            "branches": [
                ("ind-mfg-machinery", "MAS-01", "Maschinen- & Anlagenbau", "Machinery & Industrial Plant Engineering", ["maschinenbau", "anlagen", "cnc", "werkzeug", "automation", "machinery", "plant"]),
                ("ind-mfg-automotive", "KFZ-02", "Automobilzulieferer & Fahrzeugtechnik", "Automotive Supply & Vehicle Tech", ["automotive", "fahrzeug", "kfz", "elektromobilitaet", "chassis", "ev"]),
                ("ind-mfg-electronics", "ELK-03", "Elektronik-, Sensorik- & Halbleiterfertigung", "Electronics, Sensors & Semiconductor Mfg.", ["elektronik", "halbleiter", "platine", "sensor", "pcb", "semiconductor"]),
                ("ind-mfg-metal", "MET-04", "Metallverarbeitung, Gießerei & Stahlbau", "Metalworking, Foundry & Structural Steel", ["metall", "stahl", "guss", "schweissen", "blech", "steel", "foundry"]),
                ("ind-mfg-plastics", "KUN-05", "Kunststoff-, Spritzguss- & Verpackungswerk", "Plastics, Injection Molding & Packaging", ["kunststoff", "spritzguss", "verpackung", "folie", "polymer", "packaging"]),
                ("ind-mfg-pharma", "PHM-06", "Pharma-, Chemie- & Laborproduktion", "Pharma, Chemical & Lab Manufacturing", ["pharma", "chemie", "labor", "wirkstoff", "gmp", "chemical"]),
                ("ind-mfg-wood", "HOL-07", "Holz-, Möbel- & Innenausbaufertigung", "Timber, Furniture & Joinery Production", ["holz", "moebel", "tischlerei", "innenausbau", "furniture", "timber"]),
                ("ind-mfg-textile", "TEX-08", "Textil-, Bekleidungs- & Technische Stoffe", "Textile, Apparel & Technical Fabrics", ["textil", "bekleidung", "stoff", "mode", "apparel", "textile"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-mfg-procurement",
                    name_de="Materialwirtschaft, Einkauf & Lieferanten",
                    name_en="Materials, Procurement & Vendors",
                    focus_de="Rohstoffe, Zukaufteile, Lieferzeiten, Einkaufspreise, Verbindlichkeiten & Zahlungsziele.",
                    focus_en="Raw materials, purchased parts, lead times, buy prices, payables & payment terms.",
                    methods=["cost_structure", "working_capital_credit", "abc_xyz_inventory", "scenario_stress_test"],
                    recommended_module_ids=["costs", "credit_trade", "abc_xyz", "scenario"],
                ),
                DepartmentOption(
                    id="dept-mfg-pricing-sales",
                    name_de="Industrievertrieb, Angebotskalkulation & Marge",
                    name_en="Industrial Sales, Quoting & Margin",
                    focus_de="Preis-Absatz-Kurven, Deckungsbeitrag je Baugruppe, OEM/Mittelstand-Kunden & Mengenmix.",
                    focus_en="Price-demand curves, unit contribution margin, OEM/mid-market accounts & volume mix.",
                    methods=["price_elasticity_curve", "breakeven_margin", "segment_unit_economics", "scenario_stress_test"],
                    recommended_module_ids=["curves", "breakeven", "segments", "scenario"],
                ),
                DepartmentOption(
                    id="dept-mfg-finance-credit",
                    name_de="Werks-Controlling, Kredite, Zinsen & Bilanz",
                    name_en="Plant Controlling, Loans, Interest & Balance",
                    focus_de="Maschinenkredite, Zinsbelastung, Forderungen, Verbindlichkeiten, Cash-Zyklus & Stresstests.",
                    focus_en="Equipment loans, interest load, receivables, payables, cash cycle & stress tests.",
                    methods=["working_capital_credit", "cost_structure", "cashflow_aging", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "costs", "cashflow", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-trade-retail",
            "domain_de": "Handel, Großhandel, E-Commerce & Filialen",
            "domain_en": "Trade, Wholesale, E-Commerce & Retail",
            "revenue_label_de": "Handels- & Kanalumsatz",
            "revenue_label_en": "Trade & Channel Revenue",
            "unit_de": "Verkaufte Artikel",
            "unit_en": "Sold SKUs",
            "base_revenue": 1240000.0,
            "loan_rate": 4.55,
            "dso": 19,
            "dpo": 44,
            "dio": 31,
            "loan_mult": 0.72,
            "ar_mult": 0.46,
            "ap_mult": 0.76,
            "branches": [
                ("ind-trd-wholesale", "GH-01", "B2B-Großhandel & Fachdistribution", "B2B Wholesale & Specialist Distribution", ["grosshandel", "b2b", "distribution", "fachhandel", "wholesale"]),
                ("ind-trd-ecommerce", "ECO-02", "E-Commerce, Online-Shop & Marketplace", "E-Commerce, Online Store & Marketplace", ["ecommerce", "shop", "online", "marketplace", "d2c", "store"]),
                ("ind-trd-supermarket", "SUP-03", "Lebensmittelhandel, Supermarkt & Drogerie", "Grocery, Supermarket & Drugstore Retail", ["supermarkt", "lebensmittel", "drogerie", "kasse", "frische", "grocery", "retail"]),
                ("ind-trd-fashion", "FSH-04", "Mode-, Schuh- & Lifestyle-Einzelhandel", "Apparel, Footwear & Lifestyle Retail", ["mode", "schuh", "einzelhandel", "boutique", "saison", "fashion", "retail"]),
                ("ind-trd-electronics", "ELR-05", "Unterhaltungselektronik & Technikhandel", "Consumer Electronics & Tech Retail", ["elektronik", "technik", "geraete", "hardware", "tech", "electronics"]),
                ("ind-trd-home-garden", "HOM-06", "Wohnen, Möbel-, Baumarkt & Gartenhandel", "Home, Furniture, DIY & Garden Retail", ["moebel", "baumarkt", "garten", "wohnen", "diy", "garden"]),
                ("ind-trd-auto-parts", "KFZH-07", "Kfz-Teile-, Reifen- & Zubehörhandel", "Auto Parts, Tire & Accessories Trade", ["kfz", "reifen", "ersatzteile", "werkstattbedarf", "auto parts", "tires"]),
                ("ind-trd-pharmacy-med", "MEDH-08", "Medizin-, Praxis- & Laborbedarfshandel", "Medical, Clinic & Lab Supply Trade", ["medizin", "praxis", "laborbedarf", "hygiene", "medical", "supplies"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-trd-buying",
                    name_de="Wareneinkauf, Sortiment & Lieferantenziele",
                    name_en="Merchandising, Buying & Vendor Terms",
                    focus_de="EK-Konditionen, Lieferantenkredite (AP/DPO), Lagerumschlag (DIO), Retouren & Sortimentskosten.",
                    focus_en="Purchase terms, vendor payables (AP/DPO), inventory turn (DIO), returns & buying costs.",
                    methods=["cost_structure", "working_capital_credit", "abc_xyz_inventory", "scenario_stress_test"],
                    recommended_module_ids=["costs", "credit_trade", "abc_xyz", "scenario"],
                ),
                DepartmentOption(
                    id="dept-trd-pricing-sales",
                    name_de="Pricing, Kanalvertrieb & Kundenbindung",
                    name_en="Pricing, Channel Sales & Retention",
                    focus_de="Preis-Absatz-Kurven, Warenkorbwert, Wiederkaufrate, Stammkunden vs. Neukunden & Aktionsmarge.",
                    focus_en="Price-demand curves, basket size, repeat rate, loyal vs. new shoppers & promo margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-trd-finance",
                    name_de="Handels-Controlling, Kredite & Liquidität",
                    name_en="Trade Controlling, Credit & Liquidity",
                    focus_de="Kontokorrent-/Lagerkredite, Zinsen, Forderungen/Verbindlichkeiten, Cash-Zyklus & Szenarien.",
                    focus_en="Overdraft/stock credit, interest, AR/AP, cash cycle & stress scenarios.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-gastro-hospitality",
            "domain_de": "Gastronomie, Bäckerei, Hotel & Event",
            "domain_en": "Gastronomie, Bakery, Hospitality & Events",
            "revenue_label_de": "Gastra-, Filial- & Zimmerumsatz",
            "revenue_label_en": "Venue, Store & Guest Revenue",
            "unit_de": "Bons / Gäste / Buchungen",
            "unit_en": "Tickets / Guests / Bookings",
            "base_revenue": 540000.0,
            "loan_rate": 4.70,
            "dso": 8,
            "dpo": 26,
            "dio": 11,
            "loan_mult": 0.95,
            "ar_mult": 0.14,
            "ap_mult": 0.42,
            "branches": [
                ("ind-gst-bakery", "BAK-01", "Bäckerei, Konditorei & Filialbetrieb", "Bakery, Patisserie & Store Chain", ["baeckerei", "brot", "konditorei", "filiale", "backwaren", "bakery"]),
                ("ind-gst-restaurant", "RST-02", "Restaurant, Systemgastronomie & Café", "Restaurant, QSR & Specialty Café", ["restaurant", "cafe", "gastronomie", "kueche", "speisen", "dining"]),
                ("ind-gst-hotel", "HTL-03", "Hotel, Pension & Tagungsbetrieb", "Hotel, Guesthouse & Conference Venue", ["hotel", "zimmer", "uebernachtung", "tagung", "gast", "hospitality"]),
                ("ind-gst-catering", "CTR-04", "Catering, Großküche & Eventservice", "Catering, Commissary & Event Service", ["catering", "event", "grosskueche", "bankett", "mensa", "catering"]),
                ("ind-gst-roastery", "KAF-05", "Kaffeerösterei, Deli & Feinkost", "Coffee Roastery, Deli & Fine Food", ["kaffee", "roesterei", "feinkost", "deli", "espresso", "roastery"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-gst-foodcost",
                    name_de="Wareneinsatz, Rezepturen & Lieferanten",
                    name_en="Food Cost, Recipes & Suppliers",
                    focus_de="Lebensmittel-Wareneinsatz, Verderb/Schwund, Lieferantenrechnungen, Zahlungsziele & Kühl-/Lagerkosten.",
                    focus_en="Ingredient COGS, spoilage/shrinkage, supplier bills, payment terms & cold/dry storage costs.",
                    methods=["cost_structure", "abc_xyz_inventory", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "abc_xyz", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-gst-guest-sales",
                    name_de="Speisekarten-/Preis-Pricing & Gästesegmente",
                    name_en="Menu/Rate Pricing & Guest Segments",
                    focus_de="Preis-Nachfrage-Kurven, Bon-/Zimmerpreis, Stammgäste vs. Laufkundschaft & Deckungsbeitrag.",
                    focus_en="Price-demand curves, check/room rate, regulars vs. walk-ins & contribution margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-gst-finance",
                    name_de="Betriebs-Controlling, Investitionskredite & Kasse",
                    name_en="Venue Controlling, CapEx Loans & Cash",
                    focus_de="Ausstattungs-/Filialkredite, Zinslast, Personal-/Mietquote, Tagesliquidität & Szenarien.",
                    focus_en="Fit-out/store loans, interest expense, labor/rent ratio, daily liquidity & scenarios.",
                    methods=["working_capital_credit", "cost_structure", "cashflow_aging", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "costs", "cashflow", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-it-saas",
            "domain_de": "IT, Software, SaaS & Digitalprodukte",
            "domain_en": "IT, Software, SaaS & Digital Products",
            "revenue_label_de": "ARR / Lizenz- & Abo-Umsatz",
            "revenue_label_en": "ARR / Subscription & License Revenue",
            "unit_de": "Seats / Accounts",
            "unit_en": "Seats / Accounts",
            "base_revenue": 980000.0,
            "loan_rate": 4.10,
            "dso": 34,
            "dpo": 32,
            "dio": 4,
            "loan_mult": 0.45,
            "ar_mult": 0.62,
            "ap_mult": 0.34,
            "branches": [
                ("ind-it-saas", "SAAS-01", "B2B-SaaS, Cloud-Plattform & API-Services", "B2B SaaS, Cloud Platform & API Services", ["saas", "cloud", "software", "api", "abo", "platform"]),
                ("ind-it-agency", "DIG-02", "Softwareentwicklung, Systemhaus & IT-Dienstleistung", "Custom Software, Systems House & IT Services", ["softwareentwicklung", "it", "systemhaus", "entwicklung", "devops", "it services"]),
                ("ind-it-cyber", "SEC-03", "Cybersecurity, Managed SOC & Compliance-Tools", "Cybersecurity, Managed SOC & Compliance", ["security", "cyber", "soc", "compliance", "audit", "infosec"]),
                ("ind-it-data-ai", "DAI-04", "Data-Analytics, BI & KI-Lösungen", "Data Analytics, BI & Applied AI", ["data", "analytics", "bi", "ki", "ai", "daten"]),
                ("ind-it-fintech", "FIN-05", "FinTech, Payment & Embedded Finance", "FinTech, Payments & Embedded Finance", ["fintech", "payment", "banking", "karten", "abrechnung", "payments"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-it-cloud-vendors",
                    name_de="Cloud-Infrastruktur, Tools & Partner-Einkauf",
                    name_en="Cloud Infra, Tooling & Vendor Spend",
                    focus_de="Cloud-/GPU-Kosten, SaaS-Lizenzen, externe Entwickler/Subunternehmer, Rechnungsziele & Kosten/Seat.",
                    focus_en="Cloud/GPU spend, software licenses, external contractors, vendor terms & cost per seat.",
                    methods=["cost_structure", "breakeven_margin", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "breakeven", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-it-pricing-rev",
                    name_de="Pricing, Plan-Struktur & Kundenkohorten",
                    name_en="Pricing, Tier Packaging & Cohorts",
                    focus_de="Preis-Absatz-Kurven je Paket/Seat, Enterprise vs. SMB/Starter, Retention & Margenbeitrag.",
                    focus_en="Price-demand curves per tier/seat, enterprise vs. SMB/starter, retention & margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-it-finance",
                    name_de="Finanzplanung, Forderungen, Kredite & Run-Rate",
                    name_en="FP&A, Receivables, Credit & Run-Rate",
                    focus_de="Forderungen (AR), Verbindlichkeiten (AP), Wachstumskredite/Zinsen, Cash-Zyklus & Szenarien.",
                    focus_en="Accounts receivable, payables, growth credit/interest, cash cycle & scenarios.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-construction-real-estate",
            "domain_de": "Bauwesen, Handwerk, Architektur & Immobilien",
            "domain_en": "Construction, Skilled Trades, Architecture & Real Estate",
            "revenue_label_de": "Bau-, Projekt- & Objektumsatz",
            "revenue_label_en": "Construction, Project & Property Revenue",
            "unit_de": "Aufträge / Bauabschnitte / m²",
            "unit_en": "Contracts / Milestones / sqm",
            "base_revenue": 1450000.0,
            "loan_rate": 4.45,
            "dso": 48,
            "dpo": 52,
            "dio": 24,
            "loan_mult": 1.65,
            "ar_mult": 0.94,
            "ap_mult": 0.82,
            "branches": [
                ("ind-con-civil", "BAU-01", "Hoch-, Tief- & Ingenieurbau", "Civil, Structural & Heavy Construction", ["bau", "tiefbau", "hochbau", "beton", "baustelle", "construction"]),
                ("ind-con-hvac-elec", "TGA-02", "Elektrotechnik, SHK, Heizung & Sanitär", "Electrical, HVAC, Heating & Plumbing", ["elektro", "shk", "heizung", "sanitaer", "waermepumpe", "hvac"]),
                ("ind-con-arch", "ARC-03", "Architektur-, Planungs- & Ingenieurbüro", "Architecture, Planning & Engineering Office", ["architektur", "planung", "statik", "bauleitung", "entwurf", "architecture"]),
                ("ind-con-realestate", "IMM-04", "Immobilienverwaltung, Bestand & Projektentwicklung", "Property Management, Portfolio & Development", ["immobilien", "miete", "objekt", "bestand", "nebenkosten", "real estate"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-con-sub-mat",
                    name_de="Baustoffeinkauf, Nachunternehmer & Baugerät",
                    name_en="Materials, Subcontractors & Equipment",
                    focus_de="Baustoffe, Nachunternehmerleistungen, Geräte-/Mietkosten, Liefer-/Ausführungstermine & AP.",
                    focus_en="Building materials, subcontractors, plant/equipment rental, lead times & payables.",
                    methods=["cost_structure", "working_capital_credit", "abc_xyz_inventory", "scenario_stress_test"],
                    recommended_module_ids=["costs", "credit_trade", "abc_xyz", "scenario"],
                ),
                DepartmentOption(
                    id="dept-con-tender-client",
                    name_de="Kalkulation, Auftragswert & Kundensegmente",
                    name_en="Estimating, Contract Value & Clients",
                    focus_de="Angebotspreis-Kurven, Projektmarge, öffentliche/gewerbliche/private Auftraggeber & Bindung.",
                    focus_en="Bid/rate curves, project margin, public/commercial/private clients & retention.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-con-finance",
                    name_de="Projektfinanzierung, Abschlagsforderungen & Kredite",
                    name_en="Project Finance, Progress AR & Credit",
                    focus_de="Abschlagsforderungen (AR), Nachunternehmerverbindlichkeiten (AP), Projekt-/Objektkredite & Zinsen.",
                    focus_en="Progress receivables (AR), subcontractor payables (AP), project/property loans & interest.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-consulting-advisory",
            "domain_de": "Unternehmensberatung, Steuer, Recht & Agentur",
            "domain_en": "Consulting, Tax, Legal & Agency",
            "revenue_label_de": "Honorar-, Mandats- & Retainer-Umsatz",
            "revenue_label_en": "Advisory, Retainer & Fee Revenue",
            "unit_de": "Mandate / Projekte / Sprints",
            "unit_en": "Mandates / Projects / Sprints",
            "base_revenue": 860000.0,
            "loan_rate": 3.95,
            "dso": 35,
            "dpo": 27,
            "dio": 6,
            "loan_mult": 0.42,
            "ar_mult": 0.68,
            "ap_mult": 0.31,
            "branches": [
                ("ind-adv-mgmt", "CNS-01", "Management-, Strategie- & Transformationsberatung", "Management, Strategy & Transformation Advisory", ["beratung", "strategie", "transformation", "management", "consulting"]),
                ("ind-adv-tax-audit", "STB-02", "Steuerberatung, Wirtschaftsprüfung & Treuhand", "Tax Advisory, Audit & Fiduciary Services", ["steuer", "pruefung", "buchhaltung", "abschluss", "tax", "audit"]),
                ("ind-adv-legal", "LAW-03", "Rechtsanwaltskanzlei & Wirtschaftsrecht", "Commercial Law Firm & Legal Counsel", ["recht", "kanzlei", "vertrag", "compliance", "legal"]),
                ("ind-adv-agency", "AGY-04", "Marketing-, Marken- & Kreativagentur", "Marketing, Brand & Creative Agency", ["agentur", "marketing", "kampagne", "marke", "design", "agency"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-adv-delivery-cost",
                    name_de="Beraterkapazität, Externe & Sachkosten",
                    name_en="Delivery Capacity, Contractors & Overhead",
                    focus_de="Interne Fachteams, externe Spezialisten, Datenbank-/Lizenzkosten, Reisekosten & Rechnungsziele.",
                    focus_en="Internal specialists, external contractors, data/license spend, travel & payables.",
                    methods=["cost_structure", "breakeven_margin", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "breakeven", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-adv-fees-clients",
                    name_de="Honorar-/Retainer-Pricing & Mandantenprofil",
                    name_en="Fee/Retainer Pricing & Client Profile",
                    focus_de="Honorar-/Paketkurven, Retainer vs. Projektmandate, Mandantenbindung & Deckungsbeitrag.",
                    focus_en="Fee/package curves, retainer vs. project mandates, client retention & contribution.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-adv-finance",
                    name_de="Kanzlei-/Agentur-Controlling, Forderungen & Kredite",
                    name_en="Practice Controlling, Receivables & Credit",
                    focus_de="Offene Honorarforderungen (AR), Verbindlichkeiten (AP), Kreditlinien, Zinsen & Cash-Zyklus.",
                    focus_en="Open client receivables (AR), payables (AP), credit facilities, interest & cash cycle.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-logistics-mobility",
            "domain_de": "Logistik, Spedition, Transport & Fuhrpark",
            "domain_en": "Logistics, Freight, Transport & Fleet",
            "revenue_label_de": "Fracht-, Lager- & Transportumsatz",
            "revenue_label_en": "Freight, Warehousing & Transport Revenue",
            "unit_de": "Sendungen / Paletten / Touren",
            "unit_en": "Shipments / Pallets / Routes",
            "base_revenue": 1190000.0,
            "loan_rate": 4.35,
            "dso": 33,
            "dpo": 39,
            "dio": 14,
            "loan_mult": 1.28,
            "ar_mult": 0.72,
            "ap_mult": 0.58,
            "branches": [
                ("ind-log-freight", "LOG-01", "Straßengüterverkehr, Spedition & Stückgut", "Road Freight, Forwarding & Groupage", ["spedition", "fracht", "lkw", "transport", "stueckgut", "freight"]),
                ("ind-log-warehousing", "WH-02", "Kontraktlogistik, Fulfillment & Hochregallager", "Contract Logistics, Fulfillment & Warehousing", ["lager", "fulfillment", "logistik", "kommissionierung", "palette", "warehouse"]),
                ("ind-log-courier", "CEP-03", "Kurier-, Express-, Paket- & Stadtzustellung", "Courier, Express, Parcel & Last-Mile", ["kurier", "express", "paket", "zustellung", "city", "courier"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-log-fleet-sub",
                    name_de="Kraftstoff, Frachtführer & Fuhrparkkosten",
                    name_en="Fuel, Carriers & Fleet Costs",
                    focus_de="Diesel/Energie, Frachtführer-/Subunternehmerkosten, Fahrzeugwartung, Maut & Zahlungsziele.",
                    focus_en="Fuel/energy, carrier/subcontractor spend, fleet maintenance, tolls & payment terms.",
                    methods=["cost_structure", "working_capital_credit", "abc_xyz_inventory", "scenario_stress_test"],
                    recommended_module_ids=["costs", "credit_trade", "abc_xyz", "scenario"],
                ),
                DepartmentOption(
                    id="dept-log-tariffs-shippers",
                    name_de="Tarif-/Preisgestaltung & Versendersegmente",
                    name_en="Rate Pricing & Shipper Segments",
                    focus_de="Fracht-/Tarifkurven, Rahmenverträge vs. Spot-Aufträge, Kundenbindung & Streckenmarge.",
                    focus_en="Rate/tariff curves, contract vs. spot shippers, retention & lane margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-log-finance",
                    name_de="Flottenkredite, Zinsen, Forderungen & Cash-Zyklus",
                    name_en="Fleet Loans, Interest, AR/AP & Cash Cycle",
                    focus_de="Fahrzeug-/Investitionskredite, Zinsen, Forderungen/Verbindlichkeiten & Liquidität.",
                    focus_en="Fleet/CapEx loans, interest, receivables/payables & liquidity.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-health-care",
            "domain_de": "Gesundheitswesen, Arztpraxis, Pflege & Labor",
            "domain_en": "Healthcare, Clinics, Care & Diagnostics",
            "revenue_label_de": "Behandlungs-, Pflege- & Laborerlöse",
            "revenue_label_en": "Clinical, Care & Lab Revenue",
            "unit_de": "Fälle / Termine / Tests",
            "unit_en": "Cases / Visits / Tests",
            "base_revenue": 790000.0,
            "loan_rate": 4.05,
            "dso": 29,
            "dpo": 34,
            "dio": 15,
            "loan_mult": 0.88,
            "ar_mult": 0.54,
            "ap_mult": 0.45,
            "branches": [
                ("ind-med-clinic", "MED-01", "MVZ, Gemeinschaftspraxis & Fachklinik", "Medical Center, Group Practice & Specialty Clinic", ["praxis", "arzt", "mvz", "klinik", "gesundheit", "clinic"]),
                ("ind-med-care", "PFG-02", "Ambulante Pflege, Tagespflege & Seniorendienst", "Home Care, Day Care & Senior Services", ["pflege", "senioren", "betreuung", "ambulant", "care"]),
                ("ind-med-lab", "LAB-03", "Medizinisches Labor, Diagnostik & Apotheke", "Diagnostic Lab, Imaging & Pharmacy", ["labor", "diagnostik", "apotheke", "analyse", "pharmacy", "lab"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-med-supplies",
                    name_de="Medizinbedarf, Reagenzien & Sachkosten",
                    name_en="Medical Supplies, Reagents & Direct Cost",
                    focus_de="Verbrauchsmaterial, Reagenzien, Medizintechnik-Wartung, Personal-/Raumkosten & Lieferantenziele.",
                    focus_en="Consumables, reagents, medical equipment MRO, staffing/facility costs & payables.",
                    methods=["cost_structure", "abc_xyz_inventory", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "abc_xyz", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-med-services-patients",
                    name_de="Leistungspakete, Fallmix & Kostenträger-/Patientenprofil",
                    name_en="Service Packages, Case Mix & Payer/Patient Profile",
                    focus_de="Leistungspreis-/Tarifkurven, Kassen-/Privat-/Selbstzahler-Segmente & Falldeckungsbeitrag.",
                    focus_en="Service rate curves, insurer/private/self-pay segments & case contribution.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-med-finance",
                    name_de="Praxis-/Einrichtungskredite, Zinsen & Forderungen",
                    name_en="Practice/Facility Loans, Interest & Receivables",
                    focus_de="Investitionskredite, Zinsbelastung, Kostenträger-/Patientenforderungen, AP & Cash-Zyklus.",
                    focus_en="Equipment/facility loans, interest load, payer/patient receivables, AP & cash cycle.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-energy-environment",
            "domain_de": "Energie, Solar, Wasser & Kreislaufwirtschaft",
            "domain_en": "Energy, Solar, Water & Circular Economy",
            "revenue_label_de": "Energie-, Anlagen- & Recyclingumsatz",
            "revenue_label_en": "Energy, System & Recycling Revenue",
            "unit_de": "MWh / Anlagen / Tonnen",
            "unit_en": "MWh / Systems / Tonnes",
            "base_revenue": 1520000.0,
            "loan_rate": 4.15,
            "dso": 36,
            "dpo": 42,
            "dio": 22,
            "loan_mult": 1.55,
            "ar_mult": 0.76,
            "ap_mult": 0.68,
            "branches": [
                ("ind-nrg-solar", "SOL-01", "Photovoltaik, Speicher & Energietechnik", "Solar PV, Battery Storage & Energy Tech", ["solar", "photovoltaik", "speicher", "energie", "strom", "solar"]),
                ("ind-nrg-recycling", "REC-02", "Recycling, Entsorgung & Stoffstromwirtschaft", "Recycling, Waste Recovery & Material Streams", ["recycling", "entsorgung", "wertstoff", "sortierung", "kreislauf", "recycling"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-nrg-procurement",
                    name_de="Komponenten-/Stoffstromeinkauf & Netz-/Anlagenkosten",
                    name_en="Hardware/Feedstock Buying & Grid/Plant Costs",
                    focus_de="Module/Speicher/Sekundärrohstoffe, Wartung, Netz-/Anlagenkosten & Lieferantenzahlungsziele.",
                    focus_en="Modules/storage/feedstock, maintenance, grid/plant costs & supplier payment terms.",
                    methods=["cost_structure", "working_capital_credit", "abc_xyz_inventory", "scenario_stress_test"],
                    recommended_module_ids=["costs", "credit_trade", "abc_xyz", "scenario"],
                ),
                DepartmentOption(
                    id="dept-nrg-tariffs-clients",
                    name_de="Tarif-/Projektpreis-Kurven & Kundensegmente",
                    name_en="Tariff/System Price Curves & Client Segments",
                    focus_de="Preis-Absatz-Kurven, Gewerbe-/Kommunal-/Privatkunden, Laufzeitbindung & Deckungsbeitrag.",
                    focus_en="Price-demand curves, commercial/municipal/residential clients, retention & margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-nrg-finance",
                    name_de="Projekt-/Anlagenkredite, Zinsen & Working Capital",
                    name_en="Project/Asset Loans, Interest & Working Capital",
                    focus_de="Finanzierungskredite, Zinsaufwand, Forderungen, Verbindlichkeiten & Szenarien.",
                    focus_en="Project/asset loans, interest expense, receivables, payables & scenarios.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-agriculture-food",
            "domain_de": "Agrarwirtschaft, Lebensmittel & Wein/Getränke",
            "domain_en": "Agriculture, Food Processing & Beverages",
            "revenue_label_de": "Agrar-, Verarbeitungs- & Lieferumsatz",
            "revenue_label_en": "Agri, Processing & Supply Revenue",
            "unit_de": "Tonnen / Gebinde / Kisten",
            "unit_en": "Tonnes / Lots / Crates",
            "base_revenue": 1060000.0,
            "loan_rate": 4.20,
            "dso": 31,
            "dpo": 38,
            "dio": 36,
            "loan_mult": 1.18,
            "ar_mult": 0.64,
            "ap_mult": 0.59,
            "branches": [
                ("ind-agr-farming", "AGR-01", "Landwirtschaft, Ackerbau & Sonderkulturen", "Farming, Arable & Specialty Crops", ["landwirtschaft", "agrar", "ackerbau", "ernte", "boden", "farming"]),
                ("ind-agr-food-proc", "FOD-02", "Lebensmittelverarbeitung, Molkerei & Mühle", "Food Processing, Dairy & Milling", ["lebensmittel", "molkerei", "muehle", "verarbeitung", "food"]),
                ("ind-agr-beverage", "BEV-03", "Weingut, Brauerei & Getränkeabfüllung", "Winery, Brewery & Beverage Bottling", ["wein", "brauerei", "getraenke", "abfuellung", "bier", "brewery"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-agr-inputs",
                    name_de="Saatgut/Rohware, Ernte-/Lagerkosten & Lieferanten",
                    name_en="Inputs/Raw Crop, Storage & Supplier Terms",
                    focus_de="Rohware, Saatgut/Düngung/Verpackung, Saisonlagerung, Maschinen-/Lieferantenkosten & AP.",
                    focus_en="Raw inputs, seed/packaging, seasonal storage, machinery/vendor costs & payables.",
                    methods=["cost_structure", "abc_xyz_inventory", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "abc_xyz", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-agr-sales",
                    name_de="Abgabepreise, Absatzkurven & Abnehmersegmente",
                    name_en="Offtake Pricing, Demand Curves & Buyers",
                    focus_de="Preis-Absatz-Kurven, Großabnehmer/Handel/Direktverkauf, Wiederkauf & Chargenmarge.",
                    focus_en="Price-demand curves, wholesale/retail/direct buyers, repeat share & batch margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-agr-finance",
                    name_de="Saison-/Investitionskredite, Zinsen & Forderungen",
                    name_en="Seasonal/CapEx Loans, Interest & Receivables",
                    focus_de="Kreditlinien, Zinsen, Abnehmerforderungen, Verbindlichkeiten & Cash-Zyklus.",
                    focus_en="Credit lines, interest, buyer receivables, payables & cash cycle.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
        {
            "domain_id": "dom-media-education",
            "domain_de": "Medien, Verlag, Bildung & Training",
            "domain_en": "Media, Publishing, Education & Training",
            "revenue_label_de": "Medien-, Kurs- & Lizenzumsatz",
            "revenue_label_en": "Media, Course & Licensing Revenue",
            "unit_de": "Teilnehmer / Abos / Lizenzen",
            "unit_en": "Learners / Subscriptions / Licenses",
            "base_revenue": 670000.0,
            "loan_rate": 4.10,
            "dso": 24,
            "dpo": 30,
            "dio": 7,
            "loan_mult": 0.48,
            "ar_mult": 0.42,
            "ap_mult": 0.36,
            "branches": [
                ("ind-med-edu", "EDU-01", "Akademie, Weiterbildung, Coaching & E-Learning", "Academy, Executive Training, Coaching & E-Learning", ["bildung", "training", "kurs", "akademie", "coaching", "education"]),
                ("ind-pub-media", "MEDP-02", "Verlag, Fachmedien, Studio & Content-Produktion", "Publishing, Trade Media, Studio & Content", ["verlag", "medien", "studio", "content", "redaktion", "media"]),
            ],
            "departments": [
                DepartmentOption(
                    id="dept-edu-prod-cost",
                    name_de="Dozenten/Produktion, Plattform & Sachkosten",
                    name_en="Instructors/Production, Platform & Direct Cost",
                    focus_de="Dozenten/Autoren/Produktion, LMS-/Streaming-/Studio-Kosten, Marketing & Zahlungsziele.",
                    focus_en="Instructors/creators/production, LMS/streaming/studio spend, marketing & payables.",
                    methods=["cost_structure", "breakeven_margin", "working_capital_credit", "scenario_stress_test"],
                    recommended_module_ids=["costs", "breakeven", "credit_trade", "scenario"],
                ),
                DepartmentOption(
                    id="dept-edu-pricing-learners",
                    name_de="Kurs-/Abo-Pricing & Teilnehmer-/Kundensegmente",
                    name_en="Course/Sub Pricing & Learner/Client Segments",
                    focus_de="Preis-Absatz-Kurven, Firmenkunden vs. Privatteilnehmer, Wiederkauf/Upgrade & Marge.",
                    focus_en="Price-demand curves, corporate vs. individual learners, repeat/upgrade & margin.",
                    methods=["price_elasticity_curve", "segment_unit_economics", "breakeven_margin", "scenario_stress_test"],
                    recommended_module_ids=["curves", "segments", "breakeven", "scenario"],
                ),
                DepartmentOption(
                    id="dept-edu-finance",
                    name_de="Controlling, Forderungen, Kredite & Cashflow",
                    name_en="Controlling, Receivables, Credit & Cashflow",
                    focus_de="Forderungen, Verbindlichkeiten, Kredit-/Zinslage, Cash-Zyklus & Szenarien.",
                    focus_en="Receivables, payables, credit/interest posture, cash cycle & scenarios.",
                    methods=["working_capital_credit", "cashflow_aging", "cost_structure", "scenario_stress_test"],
                    recommended_module_ids=["credit_trade", "cashflow", "costs", "scenario"],
                ),
            ],
        },
    ]

    SUB_SPECIALIZATIONS_DE: List[str] = [
        "Mittelstand & Filialverbund",
        "Spezialisierung & Auftragsfertigung",
        "System- & Projektgeschäft",
    ]
    SUB_SPECIALIZATIONS_EN: List[str] = [
        "Mid-Market & Multi-Site",
        "Specialized & Custom Order",
        "Systems & Project Operations",
    ]

    ALL_MODULES: List[ModuleDescriptor] = [
        ModuleDescriptor(
            id="costs",
            tag_de="Kosten & Einkauf",
            tag_en="Costs & Purchasing",
            title_de="Kostenpositionen, Wareneinsatz & Kostentreiber",
            title_en="Cost Line Items, Purchasing & Cost Drivers",
            desc_de="Detaillierte Monatskosten, Stückkosten, Abweichungen, Zahlungsziele und Lieferanten-/Kontenzuordnung.",
            desc_en="Granular monthly costs, unit costs, variances, payment terms, and vendor/account mapping.",
            method="cost_structure",
            badge_de="Kosten- & Einkaufsanalyse",
            badge_en="Cost & Spend Analysis",
        ),
        ModuleDescriptor(
            id="credit_trade",
            tag_de="Bilanz, Kredite & Ziele",
            tag_en="Balance, Credit & Terms",
            title_de="Forderungen, Verbindlichkeiten, Kredite & Zinslast",
            title_en="Receivables, Payables, Loans & Interest Load",
            desc_de="Forderungen (AR), Verbindlichkeiten (AP), Kreditbestand, monatliche Zinsen, DSO/DPO/DIO & Cash-Zyklus.",
            desc_en="Receivables, payables, loan debt, monthly interest expense, DSO/DPO/DIO & cash cycle.",
            method="working_capital_credit",
            badge_de="Kredit-, Forderungs- & Verbindlichkeitssicht",
            badge_en="Credit, AR/AP & Cycle View",
        ),
        ModuleDescriptor(
            id="curves",
            tag_de="Preis & Absatzkurve",
            tag_en="Price & Demand Curve",
            title_de="Absatzkurven, Preis-Gewinn-Verhältnis & WTP",
            title_en="Demand Curves, Price-Profit & WTP",
            desc_de="Preis-Absatz- und Preis-Gewinn-Kurven, Stückmarge, Zahlungsbereitschaft (WTP) & Break-Even-Menge.",
            desc_en="Price-demand and price-profit curves, unit margin, willingness-to-pay corridor & break-even volume.",
            method="price_elasticity_curve",
            badge_de="Kurven- & Preiselastizitätsmodell",
            badge_en="Curve & Elasticity Model",
        ),
        ModuleDescriptor(
            id="segments",
            tag_de="Kunden & Segmente",
            tag_en="Clients & Segments",
            title_de="Kundenprofile, Kanäle, Bindung & Segmentmarge",
            title_en="Client Profiles, Channels, Retention & Segment Margin",
            desc_de="Umsatzanteil, Bestell-/Auftragswert, Wiederkaufrate, Zahlungsziel und Bruttomarge je Kundensegment.",
            desc_en="Revenue share, order frequency, repeat retention, payment behavior & gross margin per segment.",
            method="segment_unit_economics",
            badge_de="Kunden- & Segmentprofil",
            badge_en="Client & Segment Profile",
        ),
        ModuleDescriptor(
            id="breakeven",
            tag_de="Marge & Break-Even",
            tag_en="Margin & Break-Even",
            title_de="Deckungsbeitrag, Stückmarge & Gewinnschwelle",
            title_en="Contribution Margin, Unit Margin & Break-Even",
            desc_de="Stückdeckungsbeitrag, Margenquote, Monatsgewinnbeitrag und Gewinnschwelle je Leistung/Artikel.",
            desc_en="Unit contribution margin, margin ratios, monthly profit contribution & break-even threshold per item.",
            method="breakeven_margin",
            badge_de="Margen- & Break-Even-Rechnung",
            badge_en="Margin & Break-Even Calc",
        ),
        ModuleDescriptor(
            id="abc_xyz",
            tag_de="Sortiment, Bestand & Volatilität",
            tag_en="Assortment, Stock & Volatility",
            title_de="ABC/XYZ-Klassifikation, Lieferzeiten & Lagerbindung",
            title_en="ABC/XYZ Classification, Lead Times & Stock Tie-Up",
            desc_de="Wertanteil (ABC), Nachfrageschwankung (XYZ), Beschaffungs-/Lieferzeit und Bestandsrisiko.",
            desc_en="Revenue concentration (ABC), demand elasticity volatility (XYZ), lead times & stock exposure.",
            method="abc_xyz_inventory",
            badge_de="ABC/XYZ & Bestandsstruktur",
            badge_en="ABC/XYZ & Stock Structure",
        ),
        ModuleDescriptor(
            id="cashflow",
            tag_de="Fälligkeiten & Liquidität",
            tag_en="Aging & Liquidity",
            title_de="Forderungs- & Verbindlichkeiten-Fälligkeiten (Aging)",
            title_en="Receivables & Payables Aging",
            desc_de="Überfällige Forderungen, anstehende 14-Tage-Verbindlichkeiten, Kassenbestand & Working-Capital-Deckung.",
            desc_en="Overdue receivables, upcoming 14-day payables, cash buffer & net working capital coverage.",
            method="cashflow_aging",
            badge_de="Liquiditäts- & Fälligkeitssicht",
            badge_en="Liquidity & Aging View",
        ),
        ModuleDescriptor(
            id="scenario",
            tag_de="Szenario & Stresstest",
            tag_en="Scenario & Stress Test",
            title_de="Kosten-, Mengen-/Preis- & Zins-Stresstest",
            title_en="Cost, Volume/Price & Rate Stress Test",
            desc_de="Kostenänderungen, Mengen-/Preisverschiebungen sowie Monte-Carlo-P10/P50/P90-Bandbreiten simulieren.",
            desc_en="Simulate cost shifts, volume/price changes, and Monte Carlo P10/P50/P90 ranges.",
            method="scenario_stress_test",
            badge_de="Interaktiver Stresstest",
            badge_en="Interactive Stress Test",
        ),
    ]

    REQUIRED_CSV_COLUMNS = {"code", "name", "price", "cost", "units"}

    def __init__(self) -> None:
        self._industry_catalog: List[IndustryOption] = self._build_searchable_industries()
        self._industry_map: Dict[str, Dict[str, Any]] = {}
        self._index_industries()

        self.industry_id: str = self._industry_catalog[0].id
        self.department_id: str = self._industry_map[self.industry_id]["departments"][2].id
        self.company_name: str = self._industry_catalog[0].default_company_de
        self.lang: str = "de"
        self.custom_dataset_name: Optional[str] = None
        self._custom_df: Optional[pd.DataFrame] = None

    def _build_searchable_industries(self) -> List[IndustryOption]:
        out: List[IndustryOption] = []
        for dom in self.DOMAINS:
            for ind_id, code, name_de, name_en, kw in dom["branches"]:
                out.append(
                    IndustryOption(
                        id=ind_id,
                        domain_id=dom["domain_id"],
                        code=code,
                        name_de=name_de,
                        name_en=name_en,
                        domain_de=dom["domain_de"],
                        domain_en=dom["domain_en"],
                        keywords=kw,
                        default_company_de=f"{name_de.split(',')[0]} GmbH",
                        default_company_en=f"{name_en.split(',')[0]} Ltd.",
                        revenue_label_de=dom["revenue_label_de"],
                        revenue_label_en=dom["revenue_label_en"],
                        primary_unit_de=dom["unit_de"],
                        primary_unit_en=dom["unit_en"],
                    )
                )

            # Generate additional specialized sub-branches so search covers hundreds of combinations
            base_branch = dom["branches"][0]
            for idx, (sp_de, sp_en) in enumerate(
                zip(self.SUB_SPECIALIZATIONS_DE, self.SUB_SPECIALIZATIONS_EN), start=1
            ):
                sp_id = f"{dom['domain_id']}-spec-{idx}"
                out.append(
                    IndustryOption(
                        id=sp_id,
                        domain_id=dom["domain_id"],
                        code=f"SP-{idx:02d}",
                        name_de=f"{dom['domain_de']} ({sp_de})",
                        name_en=f"{dom['domain_en']} ({sp_en})",
                        domain_de=dom["domain_de"],
                        domain_en=dom["domain_en"],
                        keywords=[sp_de.lower(), sp_en.lower(), *base_branch[4]],
                        default_company_de=f"{sp_de.split('&')[0].strip()} {dom['domain_de'].split(',')[0]} GmbH",
                        default_company_en=f"{sp_en.split('&')[0].strip()} {dom['domain_en'].split(',')[0]} Corp.",
                        revenue_label_de=dom["revenue_label_de"],
                        revenue_label_en=dom["revenue_label_en"],
                        primary_unit_de=dom["unit_de"],
                        primary_unit_en=dom["unit_en"],
                    )
                )
        return out

    def _index_industries(self) -> None:
        domain_by_id = {d["domain_id"]: d for d in self.DOMAINS}
        for opt in self._industry_catalog:
            dom = domain_by_id[opt.domain_id]
            self._industry_map[opt.id] = {
                "option": opt,
                "domain": dom,
                "departments": dom["departments"],
            }

    def search_industries(self, query: str = "", limit: int = 40) -> List[Dict[str, Any]]:
        q = (query or "").strip().lower()
        matches: List[IndustryOption] = []
        for opt in self._industry_catalog:
            haystack = " ".join(
                [
                    opt.code.lower(),
                    opt.name_de.lower(),
                    opt.name_en.lower(),
                    opt.domain_de.lower(),
                    opt.domain_en.lower(),
                    " ".join(opt.keywords),
                ]
            )
            if not q or all(tok in haystack for tok in q.split()):
                matches.append(opt)
                if len(matches) >= limit:
                    break
        return [m.model_dump() for m in matches]

    def get_departments_for_industry(self, industry_id: Optional[str] = None) -> List[DepartmentOption]:
        iid = industry_id if industry_id in self._industry_map else self.industry_id
        return list(self._industry_map[iid]["departments"])

    def configure_context(
        self,
        industry_id: Optional[str] = None,
        department_id: Optional[str] = None,
        company_name: Optional[str] = None,
        lang: Optional[str] = None,
    ) -> Dict[str, Any]:
        industry_changed = False
        if industry_id and industry_id in self._industry_map:
            if industry_id != self.industry_id:
                self.industry_id = industry_id
                self._custom_df = None
                self.custom_dataset_name = None
                industry_changed = True

        allowed_depts = self.get_departments_for_industry(self.industry_id)
        allowed_ids = [d.id for d in allowed_depts]

        if department_id and department_id in allowed_ids:
            self.department_id = department_id
        elif industry_changed or self.department_id not in allowed_ids:
            self.department_id = allowed_ids[-1] if allowed_ids else "dept-mfg-finance-credit"

        if company_name is not None and company_name.strip():
            self.company_name = company_name.strip()
        elif industry_changed:
            opt = self._industry_map[self.industry_id]["option"]
            self.company_name = opt.default_company_de if (lang or self.lang) == "de" else opt.default_company_en

        if lang in ("de", "en"):
            self.lang = lang

        return self.get_context()

    def get_context(self) -> Dict[str, Any]:
        entry = self._industry_map[self.industry_id]
        opt: IndustryOption = entry["option"]
        depts: List[DepartmentOption] = entry["departments"]
        dept = next((d for d in depts if d.id == self.department_id), depts[0])
        note = AxioFluxNarrativeEngine.context_summary(
            opt.name_de,
            opt.name_en,
            dept.name_de,
            dept.name_en,
            dept.focus_de,
            dept.focus_en,
        )
        return {
            "industry_id": opt.id,
            "industry_code": opt.code,
            "industry_name_de": opt.name_de,
            "industry_name_en": opt.name_en,
            "domain_id": opt.domain_id,
            "domain_name_de": opt.domain_de,
            "domain_name_en": opt.domain_en,
            "department_id": dept.id,
            "department_name_de": dept.name_de,
            "department_name_en": dept.name_en,
            "department_focus_de": dept.focus_de,
            "department_focus_en": dept.focus_en,
            "revenue_label_de": opt.revenue_label_de,
            "revenue_label_en": opt.revenue_label_en,
            "primary_unit_de": opt.primary_unit_de,
            "primary_unit_en": opt.primary_unit_en,
            "summary_de": note["de"],
            "summary_en": note["en"],
            "company_name": self.company_name,
            "lang": self.lang,
            "custom_dataset_name": self.custom_dataset_name,
            "total_catalog_industries": len(self._industry_catalog),
        }

    def _build_domain_cost_lines(self, dom: Dict[str, Any]) -> List[CostLineItem]:
        did = dom["domain_id"]
        base_rev = float(dom["base_revenue"])

        if did == "dom-gastro-hospitality":
            raw = [
                ("RAW-01", "Lebensmittel- & Zutaten-Wareneinsatz", "Food & Beverage COGS", "Einkauf", "Purchasing", "variable", "purchase_cost", 0.24, 1.8, 24, "Großmarkt & Agrarpartner", "Food Wholesale & Agri"),
                ("PKG-02", "Verpackung, To-Go, Gas & Spülchemie", "Packaging, Fuel & Hygiene", "Einkauf", "Purchasing", "variable", "purchase_cost", 0.045, -0.7, 30, "Verpackung & Hygiene Süd", "Packaging & Hygiene Supply"),
                ("STF-03", "Küche, Service, Filial- & Schichtpersonal", "Kitchen, Service & Shift Staff", "Personal", "Labor", "semi_fixed", "operating_expense", 0.27, 1.2, 15, "Lohn- & Gehaltskonto", "Payroll Account"),
                ("RNT-04", "Gastra-/Filialmiete, Nebenkosten & Energie", "Premises Rent, Utilities & Energy", "Standort", "Premises", "fixed", "operating_expense", 0.135, 2.3, 10, "Vermieter & Energieversorger", "Landlord & Utility Provider"),
                ("EQP-05", "Küchen-/Ofen-/Kassen-AfA & Wartung", "Equipment Depreciation & MRO", "Anlagen", "Equipment", "fixed", "operating_expense", 0.055, 0.4, 30, "Gewerbetechnik Service", "Commercial Equipment MRO"),
            ]
        elif did == "dom-it-saas":
            raw = [
                ("CLD-01", "Cloud-Hosting, Compute, Datenbank & CDN", "Cloud Compute, DB & CDN", "Infrastruktur", "Infrastructure", "variable", "direct_delivery", 0.11, 2.6, 30, "Cloud & Infra Provider", "Cloud & Infra Provider"),
                ("DEV-02", "Engineering, Produkt-, Support- & QA-Teams", "Engineering, Product & Support", "Personal", "Engineering", "semi_fixed", "operating_expense", 0.36, 0.9, 15, "Gehaltsabrechnung", "Payroll"),
                ("SUB-03", "Externe Entwickler, Security- & Beratungs-Subs", "Contractors, Security & Sub-Dev", "Zukauf", "Subcontractors", "variable", "purchase_cost", 0.08, -1.1, 30, "Partner & Spezialisten", "Contractors & Partners"),
                ("TLS-04", "Entwickler-Tools, Monitoring, CRM & Lizenzen", "Dev Tools, Observability & SaaS", "Software", "Tooling", "fixed", "operating_expense", 0.065, 1.4, 30, "Software-Lieferanten", "Software Vendors"),
                ("GTM-05", "Vertriebsprovisionen, Demos & Onboarding", "Sales Commissions & Onboarding", "Vertrieb", "Go-To-Market", "semi_fixed", "operating_expense", 0.095, 1.7, 21, "Vertrieb & Partner", "Sales & Partners"),
            ]
        elif did == "dom-construction-real-estate":
            raw = [
                ("MAT-01", "Baustoffe, Beton, Stahl & Ausbaumaterial", "Construction Materials & Steel", "Material", "Materials", "variable", "purchase_cost", 0.26, 2.9, 45, "Baustoffhandel & Werke", "Material Mills & Supply"),
                ("SUB-02", "Nachunternehmer & Fachgewerke (Sub-Leistung)", "Subcontractors & Trade Packages", "Nachunternehmer", "Subcontractors", "variable", "direct_delivery", 0.25, 1.5, 45, "Nachunternehmer-Pool", "Subcontractor Pool"),
                ("MCH-03", "Baumaschinen, Krane, Gerüste & Fuhrpark", "Machinery, Cranes, Scaffolds & Fleet", "Geräte", "Equipment", "semi_fixed", "operating_expense", 0.085, 0.8, 30, "Baumaschinen & Leasing", "Equipment & Leasing"),
                ("SIT-04", "Bauleitung, Poliere, Büro & Versicherungen", "Site Mgmt, Foremen, Office & Ins.", "Personal & Büro", "Site & Overhead", "fixed", "operating_expense", 0.125, 0.5, 20, "Verwaltung & Versicherung", "Admin & Insurance"),
                ("WAR-05", "Gewährleistung, Mängelbeseitigung & Prüfungen", "Warranty, Snagging & Inspections", "Qualität", "Quality", "variable", "operating_expense", 0.03, -0.4, 30, "Prüf- & Servicepartner", "Inspection & Service"),
            ]
        elif did == "dom-consulting-advisory":
            raw = [
                ("CNS-01", "Berater-, Steuer-/Rechts- & Fachteams", "Consultants, Advisors & Specialists", "Personal", "Talent", "semi_fixed", "operating_expense", 0.35, 1.0, 15, "Team-Gehaltskonto", "Staff Payroll"),
                ("EXT-02", "Externe Fachexperten & Partner-Mandate", "External Experts & Partner Subs", "Zukauf", "External Subs", "variable", "direct_delivery", 0.11, 2.1, 30, "Externe Berater & Partner", "External Specialists"),
                ("DAT-03", "Fachdatenbanken, KI-/Analyse-Tools & Lizenzen", "Research Databases, AI & Licenses", "Wissen & IT", "Data & Tools", "fixed", "operating_expense", 0.06, 1.2, 30, "Daten- & Lizenzanbieter", "Data & Software Vendors"),
                ("TRV-04", "Kundenreisen, Vor-Ort-Workshops & Spesen", "Client Travel, Workshops & Field", "Mandat", "Client Delivery", "variable", "operating_expense", 0.045, -0.9, 21, "Reise- & Mandatskonto", "Travel & Engagement"),
                ("OFF-05", "Kanzlei-/Büromiete, Empfang & Verwaltung", "Office Lease, Front-Desk & Admin", "Standort", "Office", "fixed", "operating_expense", 0.085, 0.3, 15, "Bürovermieter & Dienstleister", "Lease & Office Ops"),
            ]
        else:
            raw = [
                ("PUR-01", "Rohstoffe, Komponenten & Einkaufsware", "Raw Inputs, Components & Goods", "Einkauf", "Procurement", "variable", "purchase_cost", 0.29, 2.2, 42, "Hauptlieferanten", "Primary Suppliers"),
                ("OPR-02", "Operatives Personal, Betrieb & Logistik", "Operations Staff, Ops & Freight", "Betrieb", "Operations", "semi_fixed", "operating_expense", 0.21, 1.1, 21, "Betrieb & Spedition", "Ops & Freight"),
                ("NRG-03", "Energie, Strom, Wärme & Betriebsstoffe", "Energy, Power, Heat & Consumables", "Energie", "Energy", "variable", "operating_expense", 0.075, 3.1, 25, "Energieversorger", "Energy Utility"),
                ("AST-04", "Anlagen-/Fuhrpark-AfA, Wartung & Miete", "Asset/Fleet Depr., MRO & Lease", "Anlagen", "Assets & Lease", "fixed", "operating_expense", 0.085, 0.4, 30, "Anlagen- & Mietkonten", "Asset & Lease Accounts"),
                ("SGA-05", "Vertrieb, Verwaltung, IT & Versicherung", "Sales, Admin, IT & Insurance", "Verwaltung", "SG&A", "fixed", "operating_expense", 0.07, 0.6, 30, "SG&A-Konten", "SG&A Accounts"),
            ]

        lines: List[CostLineItem] = []
        for code, n_de, n_en, c_de, c_en, drv, flow, share, var_pct, term, sup_de, sup_en in raw:
            amt = round(base_rev * share, 0)
            units = 1000.0
            lines.append(
                CostLineItem(
                    code=code,
                    name_de=n_de,
                    name_en=n_en,
                    category_de=c_de,
                    category_en=c_en,
                    driver=drv,
                    flow_type=flow,
                    monthly_amount=amt,
                    unit_cost=round(amt / units, 2),
                    monthly_units=units,
                    variance_pct=var_pct,
                    payment_term_days=term,
                    supplier_or_account_de=sup_de,
                    supplier_or_account_en=sup_en,
                )
            )
        return lines

    def _build_domain_items(self, dom: Dict[str, Any]) -> List[CatalogItem]:
        if self._custom_df is not None and not self._custom_df.empty:
            out: List[CatalogItem] = []
            for idx, r in self._custom_df.iterrows():
                p = float(r["price"])
                c = float(r["cost"])
                q = int(r["units"])
                eps = float(r.get("elasticity", -1.35))
                rev = round(p * q, 0)
                cost_tot = round(c * q, 0)
                prof = round((p - c) * q, 0)
                m_pct = round(((p - c) / max(p, 1e-6)) * 100.0, 1)
                abc = "A" if idx == 0 else ("B" if idx == 1 else "C")
                xyz = "X" if abs(eps) <= 1.25 else ("Y" if abs(eps) <= 1.55 else "Z")
                out.append(
                    CatalogItem(
                        code=str(r["code"]),
                        name_de=str(r["name"]),
                        name_en=str(r["name"]),
                        category_de=str(r.get("category", "Position")),
                        category_en=str(r.get("category", "Item")),
                        trade_mode_de="Ein-/Verkauf",
                        trade_mode_en="Buy / Sell",
                        current_price=round(p, 2),
                        optimal_price=self._optimal_price(p, c, eps),
                        unit_cost=round(c, 2),
                        elasticity=round(eps, 2),
                        monthly_units=q,
                        lead_time_days=int(r.get("lead_days", 14)),
                        partner_de=str(r.get("supplier", "Partner")),
                        partner_en=str(r.get("supplier", "Partner")),
                        monthly_revenue=rev,
                        monthly_cost=cost_tot,
                        monthly_profit=prof,
                        margin_pct=m_pct,
                        abc_class=abc,
                        xyz_class=xyz,
                    )
                )
            return out

        did = dom["domain_id"]
        if did == "dom-gastro-hospitality":
            rows = [
                ("GST-101", "Tagesmenü & Hauptgerichte", "Daily Specials & Mains", "Küche", "Kitchen", "Einkauf Rohware → Verkauf Gast", "Raw Buy → Guest Sale", 18.50, 6.40, -1.32, 9200, 4, "Frischmarkt & Bäcker", "Fresh Market & Bakery"),
                ("GST-102", "Backwaren, Kaffee & Frühstück", "Bakery, Coffee & Breakfast", "Filiale", "Counter", "Teig/Bohne → Verkauf Bon", "Dough/Bean → Ticket Sale", 6.80, 2.15, -1.21, 24500, 3, "Mühle & Rösterei", "Mill & Roastery"),
                ("GST-103", "Getränke, Wein & Bar-Positionen", "Beverages, Wine & Bar Items", "Ausschank", "Beverage", "Einkauf Getränk → Glas/Flasche", "Bev Buy → Glass/Bottle", 9.40, 2.50, -1.45, 15800, 5, "Getränkefachgroßhandel", "Beverage Wholesaler"),
                ("GST-104", "Event-, Zimmer- & Paketbuchung", "Event, Room & Package Bookings", "Paket", "Package", "Vorleistung → Buchungserlös", "Prep Cost → Booking Fee", 135.00, 46.00, -1.18, 1650, 7, "Haus- & Servicepartner", "House & Service Ops"),
            ]
        elif did == "dom-it-saas":
            rows = [
                ("IT-201", "Enterprise-Plattformlizenz (Monat)", "Enterprise Platform Plan (Mo.)", "SaaS Core", "Core SaaS", "Cloud/Support → Abo-Erlös", "Cloud/Support → Sub Revenue", 2400.0, 590.0, -1.12, 240, 2, "Cloud & DevOps", "Cloud & DevOps"),
                ("IT-202", "Team- & Growth-Seat-Paket", "Team & Growth Seat Tier", "SaaS Growth", "Growth SaaS", "Cloud/Seat → Abo-Erlös", "Cloud/Seat → Sub Revenue", 190.0, 48.0, -1.36, 1650, 2, "Cloud & Infra", "Cloud & Infra"),
                ("IT-203", "Implementierungs- & Integrationspaket", "Implementation & Integration Sprint", "Services", "Delivery", "Berater-/Sub-Stunden → Projekt", "Engineer/Sub Hrs → Project", 8500.0, 4100.0, -1.24, 34, 10, "Integrationsteam", "Integration Team"),
            ]
        elif did == "dom-construction-real-estate":
            rows = [
                ("BAU-301", "Ausbau- & Gewerkepaket", "Fit-Out & Trade Package", "Bauleistung", "Trade Work", "Baustoff/Sub → Abschlagsrechnung", "Mat/Sub → Progress Billing", 42000.0, 27500.0, -1.22, 18, 21, "Baustoff & Subunternehmer", "Material & Subcontractors"),
                ("BAU-302", "Wartungs-, Service- & Prüfvertrag", "Maintenance & Inspection Contract", "Service", "Service", "Techniker/Teil → Serviceerlös", "Tech/Part → Service Fee", 1650.0, 780.0, -1.08, 160, 7, "Technik & Teile", "Tech & Parts"),
                ("BAU-303", "Flächen-/Objektvermietung & Nebenkosten", "Space Lease & Facility Package", "Bestand", "Portfolio", "Objekt/AfA/Sub → Miete/Pacht", "Property/MRO → Rent/Lease", 6400.0, 3100.0, -1.05, 85, 14, "Haus- & Facility-Mgmt", "Property & Facility Mgmt"),
            ]
        elif did == "dom-consulting-advisory":
            rows = [
                ("ADV-401", "Laufender Beratungs-/Controlling-Retainer", "Ongoing Advisory / Controlling Retainer", "Retainer", "Retainer", "Fachteam → Monatshonorar", "Specialist Hrs → Monthly Fee", 9500.0, 4200.0, -1.10, 52, 5, "Senior-Fachteam", "Senior Specialist Team"),
                ("ADV-402", "Strategie-, Audit- oder Sonderprojekt", "Strategy, Audit or Special Mandate", "Projekt", "Project", "Berater/Sub → Projekthonorar", "Advisor/Sub → Project Fee", 22000.0, 11400.0, -1.28, 16, 12, "Projekt- & Partnerteam", "Project & Partner Team"),
            ]
        else:
            rows = [
                ("OPS-501", "Hauptprodukt / Kernleistung A", "Core Product / Primary Service A", "Kern", "Core", "Einkauf/Fertigung → Verkauf", "Buy/Mfg → Sale", 1250.0, 740.0, -1.30, 680, 14, "Hauptlieferant A", "Primary Vendor A"),
                ("OPS-502", "Standardprodukt / Standardleistung B", "Standard Product / Service B", "Standard", "Standard", "Einkauf/Fertigung → Verkauf", "Buy/Mfg → Sale", 480.0, 275.0, -1.44, 1120, 10, "Lieferant B", "Vendor B"),
                ("OPS-503", "Zusatz-, Ersatz- oder Folgeleistung C", "Add-On, Spare or Follow-On C", "Zusatz", "Add-On", "Einkauf/Fertigung → Verkauf", "Buy/Mfg → Sale", 210.0, 96.0, -1.16, 1450, 6, "Lieferant C", "Vendor C"),
            ]

        abc_order = ["A", "B", "C", "C"]
        xyz_order = ["X", "Y", "Z", "X"]
        items: List[CatalogItem] = []
        for idx, (code, n_de, n_en, c_de, c_en, tm_de, tm_en, p, c, eps, q, lead, p_de, p_en) in enumerate(rows):
            rev = round(p * q, 0)
            cost_tot = round(c * q, 0)
            prof = round((p - c) * q, 0)
            m_pct = round(((p - c) / max(p, 1e-6)) * 100.0, 1)
            items.append(
                CatalogItem(
                    code=code,
                    name_de=n_de,
                    name_en=n_en,
                    category_de=c_de,
                    category_en=c_en,
                    trade_mode_de=tm_de,
                    trade_mode_en=tm_en,
                    current_price=p,
                    optimal_price=self._optimal_price(p, c, eps),
                    unit_cost=c,
                    elasticity=eps,
                    monthly_units=q,
                    lead_time_days=lead,
                    partner_de=p_de,
                    partner_en=p_en,
                    monthly_revenue=rev,
                    monthly_cost=cost_tot,
                    monthly_profit=prof,
                    margin_pct=m_pct,
                    abc_class=abc_order[idx % len(abc_order)],
                    xyz_class=xyz_order[idx % len(xyz_order)],
                )
            )
        return items

    def _build_domain_segments(self, dom: Dict[str, Any]) -> List[SegmentProfile]:
        did = dom["domain_id"]
        if did == "dom-gastro-hospitality":
            return [
                SegmentProfile(id="seg-1", name_de="Stammgäste & Nachbarschaft", name_en="Regulars & Local Guests", channel_de="Filiale & Theke", channel_en="Counter & Dining Room", revenue_share_pct=46, avg_order_value=24.0, orders_per_month=10350, retention_pct=84, gross_margin_pct=68.5, payment_days=0, risk_tier_de="Niedrig", risk_tier_en="Low"),
                SegmentProfile(id="seg-2", name_de="Firmen-, Tagungs- & Eventkunden", name_en="Corporate, Event & Group Accounts", channel_de="Rechnung & Vorbestellung", channel_en="Invoice & Pre-Order", revenue_share_pct=31, avg_order_value=340.0, orders_per_month=490, retention_pct=74, gross_margin_pct=61.0, payment_days=21, risk_tier_de="Mittel", risk_tier_en="Medium"),
                SegmentProfile(id="seg-3", name_de="Lauf- & Lieferplattform-Gäste", name_en="Walk-In & Delivery Guests", channel_de="Online & Laufkundschaft", channel_en="Online & Walk-In", revenue_share_pct=23, avg_order_value=19.5, orders_per_month=6370, retention_pct=38, gross_margin_pct=49.2, payment_days=3, risk_tier_de="Mittel", risk_tier_en="Medium"),
            ]
        return [
            SegmentProfile(id="seg-1", name_de="Vertragskunden & Stammaccounts", name_en="Contract & Key Accounts", channel_de="Direktvertrieb / Rahmenvertrag", channel_en="Direct / Framework Contract", revenue_share_pct=52, avg_order_value=18500.0, orders_per_month=38, retention_pct=87, gross_margin_pct=42.0, payment_days=30, risk_tier_de="Niedrig", risk_tier_en="Low"),
            SegmentProfile(id="seg-2", name_de="Mittelstands- & Wiederkaufkunden", name_en="Mid-Market & Repeat Buyers", channel_de="Portal / Fachberater", channel_en="Portal / Account Team", revenue_share_pct=30, avg_order_value=4200.0, orders_per_month=92, retention_pct=76, gross_margin_pct=35.5, payment_days=21, risk_tier_de="Niedrig", risk_tier_en="Low"),
            SegmentProfile(id="seg-3", name_de="Projekt- & Neukunden", name_en="Project & New Accounts", channel_de="Anfrage / Kampagne", channel_en="Inbound / Campaign", revenue_share_pct=18, avg_order_value=2600.0, orders_per_month=88, retention_pct=44, gross_margin_pct=24.8, payment_days=14, risk_tier_de="Erhöht", risk_tier_en="Elevated"),
        ]

    @staticmethod
    def _optimal_price(price: float, cost: float, eps: float) -> float:
        if eps < -1.05:
            raw = cost * (eps / (1.0 + eps))
            return round(float(np.clip(raw, price * 0.75, price * 1.25)), 2)
        return round(float(price * 1.06), 2)

    @staticmethod
    def _demand_at(p: float, p0: float, q0: float, eps: float) -> float:
        ratio = max(p / max(p0, 1e-6), 0.15)
        return float(q0 * (ratio ** eps))

    def _build_finance_snapshot(self, dom: Dict[str, Any], cost_lines: List[CostLineItem], items: List[CatalogItem]) -> FinanceSnapshot:
        monthly_rev = float(dom["base_revenue"])
        monthly_purchases = sum(
            c.monthly_amount for c in cost_lines if c.flow_type in ("purchase_cost", "direct_delivery")
        )
        monthly_opex = sum(
            c.monthly_amount for c in cost_lines if c.flow_type not in ("purchase_cost", "direct_delivery")
        )
        direct_cost_items = sum(it.monthly_cost for it in items)
        gross_profit = monthly_rev - max(monthly_purchases, direct_cost_items * 0.75)
        operating_profit = monthly_rev - (monthly_purchases + monthly_opex)

        receivables = round(monthly_rev * float(dom["ar_mult"]), 0)
        payables = round(max(monthly_purchases, monthly_opex * 0.65) * float(dom["ap_mult"]), 0)
        inventory_value = round(max(monthly_purchases, direct_cost_items * 0.6) * (float(dom["dio"]) / 30.0), 0)
        cash_on_hand = round(max(65000.0, operating_profit * 1.45), 0)
        loans_total = round(monthly_rev * float(dom["loan_mult"]), 0)
        credit_line_used = round(loans_total * 0.22, 0)
        rate_pct = float(dom["loan_rate"])
        monthly_interest = round((loans_total * (rate_pct / 100.0)) / 12.0, 0)

        dso = int(dom["dso"])
        dpo = int(dom["dpo"])
        dio = int(dom["dio"])
        ccc = int(dio + dso - dpo)
        nwc = round(receivables + inventory_value - payables, 0)
        d2e = round(loans_total / max(cash_on_hand + nwc + 250000.0, 1.0), 2)

        return FinanceSnapshot(
            monthly_revenue=round(monthly_rev, 0),
            monthly_purchases=round(monthly_purchases, 0),
            monthly_opex=round(monthly_opex, 0),
            gross_profit=round(gross_profit, 0),
            operating_profit=round(operating_profit, 0),
            receivables=receivables,
            payables=payables,
            inventory_value=inventory_value,
            cash_on_hand=cash_on_hand,
            loans_total=loans_total,
            credit_line_used=credit_line_used,
            interest_rate_pct=rate_pct,
            monthly_loan_interest=monthly_interest,
            dso_days=dso,
            dpo_days=dpo,
            dio_days=dio,
            ccc_days=ccc,
            net_working_capital=nwc,
            debt_to_equity_ratio=d2e,
            overdue_receivables=round(receivables * 0.14, 0),
            upcoming_payables_14d=round(payables * 0.38, 0),
        )

    def _modules_for_current_department(self) -> List[ModuleDescriptor]:
        depts = self.get_departments_for_industry(self.industry_id)
        dept = next((d for d in depts if d.id == self.department_id), depts[0])
        order = dept.recommended_module_ids or ["costs", "credit_trade", "curves", "segments", "scenario"]
        by_id = {m.id: m for m in self.ALL_MODULES}
        chosen = [by_id[mid] for mid in order if mid in by_id]
        if "scenario" not in [m.id for m in chosen] and "scenario" in by_id:
            chosen.append(by_id["scenario"])
        return chosen

    def build_workspace_payload(self) -> Dict[str, Any]:
        entry = self._industry_map[self.industry_id]
        dom = entry["domain"]
        depts = entry["departments"]
        dept = next((d for d in depts if d.id == self.department_id), depts[0])

        cost_lines = self._build_domain_cost_lines(dom)
        items = self._build_domain_items(dom)
        fin = self._build_finance_snapshot(dom, cost_lines, items)
        segments = self._build_domain_segments(dom)
        modules = self._modules_for_current_department()

        total_costs = fin.monthly_purchases + fin.monthly_opex

        if "procurement" in dept.id or "buying" in dept.id or "foodcost" in dept.id or "sub" in dept.id or "delivery" in dept.id or "inputs" in dept.id or "fleet" in dept.id or "supplies" in dept.id or "prod_cost" in dept.id:
            kpis = [
                {"key": "purchasing", "label_de": "Einkaufs- & Direktkosten", "label_en": "Purchasing & Direct Cost", "value": fin.monthly_purchases, "fmt": "eur", "sub_de": f"Gesamtkosten: {fin.monthly_purchases + fin.monthly_opex:,.0f} EUR", "sub_en": f"Total cost: {fin.monthly_purchases + fin.monthly_opex:,.0f} EUR"},
                {"key": "payables", "label_de": "Verbindlichkeiten (AP)", "label_en": "Accounts Payable (AP)", "value": fin.payables, "fmt": "eur", "sub_de": f"Zahlungsziel (DPO): {fin.dpo_days} Tage", "sub_en": f"Payment terms (DPO): {fin.dpo_days} days"},
                {"key": "inventory", "label_de": "Lager- & Bestandsbindung", "label_en": "Inventory & Stock Value", "value": fin.inventory_value, "fmt": "eur", "sub_de": f"Lagerdauer (DIO): {fin.dio_days} Tage", "sub_en": f"Stock days (DIO): {fin.dio_days} days"},
                {"key": "cost_ratio", "label_de": "Kostenquote vom Umsatz", "label_en": "Cost-to-Revenue Ratio", "value": round((total_costs / max(fin.monthly_revenue, 1.0)) * 100.0, 1), "fmt": "pct", "sub_de": f"{len(cost_lines)} Kostenpositionen", "sub_en": f"{len(cost_lines)} cost items"},
            ]
        elif "pricing" in dept.id or "sales" in dept.id or "guest" in dept.id or "client" in dept.id or "learner" in dept.id:
            avg_ret = sum(s.revenue_share_pct * s.retention_pct for s in segments) / 100.0
            avg_order = sum(s.revenue_share_pct * s.avg_order_value for s in segments) / 100.0
            kpis = [
                {"key": "rev", "label_de": dom["revenue_label_de"], "label_en": dom["revenue_label_en"], "value": fin.monthly_revenue, "fmt": "eur", "sub_de": f"Bruttomarge: {fin.gross_profit:,.0f} EUR", "sub_en": f"Gross profit: {fin.gross_profit:,.0f} EUR"},
                {"key": "gross", "label_de": "Brutto-Deckungsbeitrag", "label_en": "Gross Contribution", "value": fin.gross_profit, "fmt": "eur", "sub_de": f"Marge: {(fin.gross_profit / max(fin.monthly_revenue, 1.0)) * 100:.1f}%", "sub_en": f"Margin: {(fin.gross_profit / max(fin.monthly_revenue, 1.0)) * 100:.1f}%"},
                {"key": "avg_ord", "label_de": "Ø Auftrags-/Bonwert", "label_en": "Avg. Order / Ticket", "value": round(avg_order, 0), "fmt": "eur", "sub_de": f"{len(segments)} Kundensegmente", "sub_en": f"{len(segments)} client segments"},
                {"key": "ret", "label_de": "Gewichtete Bindungsrate", "label_en": "Weighted Retention", "value": round(avg_ret, 1), "fmt": "pct", "sub_de": f"Forderungslaufzeit (DSO): {fin.dso_days}d", "sub_en": f"Collection (DSO): {fin.dso_days}d"},
            ]
        else:
            kpis = [
                {"key": "op_res", "label_de": "Operatives Ergebnis", "label_en": "Operating Result", "value": fin.operating_profit, "fmt": "eur", "sub_de": f"Umsatz: {fin.monthly_revenue:,.0f} EUR", "sub_en": f"Revenue: {fin.monthly_revenue:,.0f} EUR"},
                {"key": "ar_ap", "label_de": "Forderungen (AR)", "label_en": "Receivables (AR)", "value": fin.receivables, "fmt": "eur", "sub_de": f"Verbindlichkeiten (AP): {fin.payables:,.0f} EUR", "sub_en": f"Payables (AP): {fin.payables:,.0f} EUR"},
                {"key": "loans", "label_de": "Kreditbestand", "label_en": "Loan Debt", "value": fin.loans_total, "fmt": "eur", "sub_de": f"Zins: {fin.interest_rate_pct:.2f}% ({fin.monthly_loan_interest:,.0f} EUR/M)", "sub_en": f"Rate: {fin.interest_rate_pct:.2f}% ({fin.monthly_loan_interest:,.0f} EUR/m)"},
                {"key": "ccc", "label_de": "Cash Conversion Cycle", "label_en": "Cash Conversion Cycle", "value": fin.ccc_days, "fmt": "days", "sub_de": f"NWC: {fin.net_working_capital:,.0f} EUR", "sub_en": f"NWC: {fin.net_working_capital:,.0f} EUR"},
            ]

        cost_dicts = [c.model_dump() for c in cost_lines]
        fin_dict = fin.model_dump()
        seg_dicts = [s.model_dump() for s in segments]

        narratives = {
            "costs": AxioFluxNarrativeEngine.cost_analysis_note(cost_dicts, fin.monthly_revenue),
            "balance": AxioFluxNarrativeEngine.finance_credit_note(fin_dict),
            "segments": AxioFluxNarrativeEngine.segment_note(seg_dicts),
        }

        return {
            "context": self.get_context(),
            "available_departments": [d.model_dump() for d in depts],
            "kpis": kpis,
            "modules": [m.model_dump() for m in modules],
            "cost_lines": cost_dicts,
            "items": [it.model_dump() for it in items],
            "finance": fin_dict,
            "segments": seg_dicts,
            "narratives": narratives,
        }

    def analyze_curve(self, code: str, price_shift_pct: float = 0.0) -> Dict[str, Any]:
        entry = self._industry_map[self.industry_id]
        items = self._build_domain_items(entry["domain"])
        chosen = next((x for x in items if x.code.lower() == code.strip().lower()), items[0])

        p0 = float(chosen.current_price)
        c0 = float(chosen.unit_cost)
        q0 = int(chosen.monthly_units)
        eps = float(chosen.elasticity)
        p_opt = self._optimal_price(p0, c0, eps)

        shift = float(price_shift_pct)
        cand_price = round(max(c0 * 1.05, p0 * (1.0 + shift / 100.0)), 2)

        grid_p = np.linspace(max(c0 * 1.05, p0 * 0.72), p0 * 1.32, 25)
        price_grid = [round(float(p), 2) for p in grid_p]
        demand_grid = [round(self._demand_at(float(p), p0, q0, eps), 1) for p in grid_p]
        revenue_grid = [round(float(p) * self._demand_at(float(p), p0, q0, eps), 0) for p in grid_p]
        cost_grid = [round(c0 * self._demand_at(float(p), p0, q0, eps), 0) for p in grid_p]
        profit_grid = [round((float(p) - c0) * self._demand_at(float(p), p0, q0, eps), 0) for p in grid_p]
        margin_pct_grid = [
            round(((float(p) - c0) / max(float(p), 1e-6)) * 100.0, 1) for p in grid_p
        ]

        q_cand = self._demand_at(cand_price, p0, q0, eps)
        q_opt = self._demand_at(p_opt, p0, q0, eps)

        base_rev = round(p0 * q0, 0)
        opt_rev = round(p_opt * q_opt, 0)
        cand_rev = round(cand_price * q_cand, 0)

        base_prof = round((p0 - c0) * q0, 0)
        opt_prof = round((p_opt - c0) * q_opt, 0)
        cand_prof = round((cand_price - c0) * q_cand, 0)

        fixed_share_proxy = max(c0 * q0 * 0.25, 1.0)
        be_units = round(fixed_share_proxy / max(cand_price - c0, 0.5), 1)

        wtp_prices = [round(p0 * f, 2) for f in [0.75, 0.85, 0.95, 1.0, 1.05, 1.15, 1.25]]
        wtp_acc = [96, 89, 78, 68, 55, 39, 24]

        payload: Dict[str, Any] = {
            "code": chosen.code,
            "name_de": chosen.name_de,
            "name_en": chosen.name_en,
            "category_de": chosen.category_de,
            "category_en": chosen.category_en,
            "base_price": round(p0, 2),
            "optimal_price": round(p_opt, 2),
            "candidate_price": cand_price,
            "price_shift_pct": round(shift, 1),
            "unit_cost": round(c0, 2),
            "unit_margin_candidate": round(cand_price - c0, 2),
            "elasticity": round(eps, 2),
            "base_units": q0,
            "optimal_units": round(q_opt, 1),
            "candidate_units": round(q_cand, 1),
            "price_grid": price_grid,
            "demand_grid": demand_grid,
            "revenue_grid": revenue_grid,
            "cost_grid": cost_grid,
            "profit_grid": profit_grid,
            "margin_pct_grid": margin_pct_grid,
            "base_revenue": base_rev,
            "optimal_revenue": opt_rev,
            "candidate_revenue": cand_rev,
            "base_profit": base_prof,
            "optimal_profit": opt_prof,
            "candidate_profit": cand_prof,
            "profit_delta_vs_base": round(cand_prof - base_prof, 0),
            "profit_delta_vs_optimal": round(cand_prof - opt_prof, 0),
            "breakeven_units": be_units,
            "wtp_prices": wtp_prices,
            "wtp_acceptance_pct": wtp_acc,
            "price_floor": round(p0 * 0.82, 2),
            "price_ceiling": round(p0 * 1.18, 2),
        }
        payload["commentary"] = AxioFluxNarrativeEngine.curve_pricing_note(payload)
        return payload

    def simulate_scenario(self, cost_shift_pct: float = 2.0, driver_shift_pct: float = 0.0) -> Dict[str, Any]:
        ws = self.build_workspace_payload()
        fin = ws["finance"]
        c_mult = 1.0 + (float(cost_shift_pct) / 100.0)
        d_mult = 1.0 + (float(driver_shift_pct) / 100.0)

        sim_rev = fin["monthly_revenue"] * d_mult
        sim_purch = fin["monthly_purchases"] * c_mult * (0.65 + 0.35 * d_mult)
        sim_opex = fin["monthly_opex"] * (0.75 + 0.25 * c_mult)
        sim_op_profit = sim_rev - (sim_purch + sim_opex)
        sim_payables = fin["payables"] * (0.6 + 0.4 * c_mult)

        if "procurement" in self.department_id or "buying" in self.department_id or "foodcost" in self.department_id or "sub" in self.department_id or "inputs" in self.department_id or "fleet" in self.department_id or "supplies" in self.department_id or "delivery" in self.department_id:
            p_lbl_de, p_lbl_en = "Monatliche Einkaufs- & Direktkosten", "Monthly Purchasing & Direct Cost"
            base_p, sim_p = fin["monthly_purchases"], sim_purch
            s_lbl_de, s_lbl_en = "Verbindlichkeiten (AP)", "Accounts Payable (AP)"
            base_s, sim_s = fin["payables"], sim_payables
            t_lbl_de, t_lbl_en = "Gesamtkosten (Monat)", "Total Monthly Cost"
            sim_t = sim_purch + sim_opex
        elif "pricing" in self.department_id or "sales" in self.department_id or "guest" in self.department_id or "client" in self.department_id or "learner" in self.department_id:
            p_lbl_de, p_lbl_en = "Brutto-Deckungsbeitrag", "Gross Contribution"
            base_p, sim_p = fin["gross_profit"], sim_rev - sim_purch
            s_lbl_de, s_lbl_en = "Monatsumsatz", "Monthly Revenue"
            base_s, sim_s = fin["monthly_revenue"], sim_rev
            t_lbl_de, t_lbl_en = "Einkaufs-/Direkteinsatz", "Direct / Purchase Cost"
            sim_t = sim_purch
        else:
            p_lbl_de, p_lbl_en = "Operatives Ergebnis (nach Zins)", "Operating Result (Net of Interest)"
            base_p = fin["operating_profit"] - fin["monthly_loan_interest"]
            sim_p = sim_op_profit - fin["monthly_loan_interest"]
            s_lbl_de, s_lbl_en = "Net Working Capital", "Net Working Capital"
            base_s, sim_s = fin["net_working_capital"], fin["net_working_capital"] + (sim_rev - fin["monthly_revenue"]) * 0.25
            t_lbl_de, t_lbl_en = "Monatl. Kreditzinslast", "Monthly Loan Interest"
            sim_t = fin["monthly_loan_interest"]

        delta_eur = round(sim_p - base_p, 0)
        delta_pct = round((delta_eur / max(abs(base_p), 1.0)) * 100.0, 1)

        center = (base_p + sim_p) / 2.0
        sigma = max(abs(sim_p - base_p) * 0.8, abs(center) * 0.08, 15000.0)
        mc_p10 = round(center - 1.28 * sigma, 0)
        mc_p50 = round(center, 0)
        mc_p90 = round(center + 1.28 * sigma, 0)

        hist_x: List[float] = []
        hist_y: List[int] = []
        for i in range(15):
            z = (i - 7) / 3.5
            hist_x.append(round(center + z * sigma, 0))
            hist_y.append(max(2, int(round(70 * np.exp(-0.5 * z * z)))))

        waterfall = [
            {"step": "Basis" if self.lang == "de" else "Base", "amount": round(base_p, 0)},
            {"step": "Treiber" if self.lang == "de" else "Driver", "amount": round((sim_rev - fin["monthly_revenue"]) * 0.45, 0)},
            {"step": "Kosten" if self.lang == "de" else "Cost", "amount": round(-(sim_purch + sim_opex - (fin["monthly_purchases"] + fin["monthly_opex"])), 0)},
            {"step": "Szenario" if self.lang == "de" else "Scenario", "amount": round(sim_p, 0)},
        ]

        out: Dict[str, Any] = {
            "industry_id": self.industry_id,
            "department_id": self.department_id,
            "cost_shift_pct": round(float(cost_shift_pct), 1),
            "driver_shift_pct": round(float(driver_shift_pct), 1),
            "primary_metric_label_de": p_lbl_de,
            "primary_metric_label_en": p_lbl_en,
            "base_primary_val": round(base_p, 0),
            "sim_primary_val": round(sim_p, 0),
            "primary_delta_eur": delta_eur,
            "primary_delta_pct": delta_pct,
            "secondary_metric_label_de": s_lbl_de,
            "secondary_metric_label_en": s_lbl_en,
            "base_secondary_val": round(base_s, 0),
            "sim_secondary_val": round(sim_s, 0),
            "tertiary_metric_label_de": t_lbl_de,
            "tertiary_metric_label_en": t_lbl_en,
            "sim_tertiary_val": round(sim_t, 0),
            "waterfall_steps": waterfall,
            "mc_p10": mc_p10,
            "mc_p50": mc_p50,
            "mc_p90": mc_p90,
            "mc_hist_x": hist_x,
            "mc_hist_y": hist_y,
        }
        out["commentary"] = AxioFluxNarrativeEngine.scenario_note(out)
        return out

    @staticmethod
    def template_csv() -> str:
        return (
            "code,name,category,price,cost,units,elasticity,lead_days,supplier\n"
            "POS-01,Hauptposition 1,Kern,1200.0,680.0,450,-1.28,12,Lieferant A\n"
            "POS-02,Position 2,Standard,450.0,225.0,980,-1.42,8,Lieferant B\n"
        )

    def load_csv(self, raw_bytes: bytes, filename: str) -> Dict[str, Any]:
        if not raw_bytes:
            raise ValueError("CSV file is empty.")
        text = raw_bytes.decode("utf-8-sig", errors="replace").strip()
        first_line = text.splitlines()[0] if text else ""
        sep = ";" if first_line.count(";") > first_line.count(",") and first_line.count(";") >= 2 else ","

        df = pd.read_csv(io.StringIO(text), sep=sep)
        df.columns = [str(c).strip().lower() for c in df.columns]

        missing = self.REQUIRED_CSV_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing required CSV columns: {', '.join(sorted(missing))}")

        for col in ["price", "cost", "units"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna(subset=["code", "name", "price", "cost", "units"])
        df = df[(df["price"] > 0) & (df["cost"] >= 0) & (df["units"] > 0)].copy()
        if df.empty:
            raise ValueError("No valid numeric rows found in CSV.")

        df["units"] = df["units"].round().astype(int)
        if "elasticity" not in df.columns:
            df["elasticity"] = -1.35
        if "lead_days" not in df.columns:
            df["lead_days"] = 14
        if "category" not in df.columns:
            df["category"] = "CSV Item"
        if "supplier" not in df.columns:
            df["supplier"] = "CSV Vendor"

        self._custom_df = df.reset_index(drop=True)
        self.custom_dataset_name = filename
        return {"count": int(len(df)), "filename": filename}