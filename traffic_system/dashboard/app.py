from __future__ import annotations

import html
import os
import logging
import sys
import textwrap
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timezone
from pathlib import Path

# Streamlit execute ce fichier comme script : ajouter la racine du projet au PYTHONPATH.
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st
import streamlit.components.v1 as components
from sqlalchemy.exc import SQLAlchemyError
from streamlit_autorefresh import st_autorefresh

from traffic_system.config.settings import get_settings
from traffic_system.dashboard.data import load_dashboard_data
from traffic_system.dashboard.simulation_control import (
    get_simulation_status,
    read_recent_log_lines,
    restart_demo_from_zero,
    restart_simulation,
    start_simulation,
    stop_simulation,
)
from traffic_system.database.db import get_engine
from traffic_system.logging_config import setup_logging
from traffic_system.processing.advisor import (
    TrafficAdvice,
    answer_traffic_question,
    build_traffic_advice,
)
from traffic_system.processing.metrics import (
    congestion_index,
    congestion_label,
    LiveMetrics,
)
from traffic_system.processing.routes import (
    RouteRecommendation,
    route_candidates_for_trip,
    route_points as available_route_points,
)
from traffic_system.simulator.rabat_corridors import Corridor, rabat_corridors

_CORRIDOR_ALL = "__ALL__"
_FENETRES_TEMPS = {"15 min": 15, "1 h": 60, "6 h": 360, "24 h": 1440}
_VILLES_DISPONIBLES = ("Rabat", "Casablanca", "Marrakech", "Tanger", "Fes")
_DATA_TYPES = ("Vitesses", "Congestion", "Volumes", "Positions", "Journal")
_WIDGETS = (
    "Vue exécutive",
    "Carte et navigation",
    "Assistant décisionnel",
    "Analyse avancée",
    "Tendances",
    "Journal",
)
_NAV_ITEMS = ("Vue complète", *_WIDGETS)
_VIEW_ORDERS = {
    "Standard": _WIDGETS,
    "Ops d'abord": (
        "Vue exécutive",
        "Carte et navigation",
        "Assistant décisionnel",
        "Tendances",
        "Analyse avancée",
        "Journal",
    ),
    "Carte d'abord": (
        "Carte et navigation",
        "Vue exécutive",
        "Assistant décisionnel",
        "Tendances",
        "Analyse avancée",
        "Journal",
    ),
    "Analyse d'abord": (
        "Analyse avancée",
        "Tendances",
        "Vue exécutive",
        "Carte et navigation",
        "Assistant décisionnel",
        "Journal",
    ),
}

_BLEU = "#182230"
_BLEU_CLAIR = "#EFF6FF"
_ROUGE = "#DC2626"
_VERT = "#059669"
_OR = "#D97706"
_CYAN = "#2563EB"
_TEXTE = "#182230"
_MUTED = "#64748B"
_LIGNE = "#D8E0EA"
_FOND = "#F5F7FA"
_SURFACE = "#FFFFFF"
_SURFACE_SUBTLE = "#F8FAFC"
_MAP_CLUSTER_THRESHOLD = 1_200
_MAP_MAX_SCATTER_POINTS = 2_500
_MAP_MAX_SELECTED_CORRIDOR_POINTS = 5_000
_CORRIDOR_PATH_CACHE: dict[str, list[list[float]]] = {}
LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class DashboardControls:
    city: str
    selected_date: date
    selection_corridor: str
    corridor_id: str | None
    detail_corridor_id: str | None
    fenetre: str
    since_minutes: int
    live_window: int
    data_types: tuple[str, ...]
    visible_widgets: tuple[str, ...]
    active_section: str
    view_order: str
    auto_refresh: bool
    refresh_ms: int
    dark_mode: bool


def _html(markup: str) -> None:
    st.markdown(textwrap.dedent(markup).strip(), unsafe_allow_html=True)


def _escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def _injecter_style() -> None:
    _html(
        f"""
        <style>
        html,
        body,
        [data-testid="stAppViewContainer"],
        [data-testid="stApp"] {{
            background: var(--fond) !important;
            color: var(--texte);
        }}

        :root {{
            color-scheme: light;
            --bleu: {_BLEU};
            --bleu-clair: {_BLEU_CLAIR};
            --rouge: {_ROUGE};
            --vert: {_VERT};
            --or: {_OR};
            --cyan: {_CYAN};
            --texte: {_TEXTE};
            --muted: {_MUTED};
            --ligne: {_LIGNE};
            --fond: {_FOND};
            --surface: {_SURFACE};
            --surface-subtle: {_SURFACE_SUBTLE};
            --control-border: #7588A2;
            --control-hover: #EAF3FF;
            --control-active: #DBEAFE;
            --control-accent: #1D4ED8;
            --control-accent-hover: #1E40AF;
            --control-accent-active: #1E3A8A;
            --control-accent-ink: #FFFFFF;
            --control-disabled: #EEF2F7;
            --control-disabled-ink: #58697E;
            --control-focus: #2563EB;
            --shadow-sm: 0 1px 2px rgba(15, 23, 42, .05);
            --shadow-md: 0 16px 36px rgba(15, 23, 42, .08);
            --shadow-lg: 0 24px 70px rgba(15, 23, 42, .10);
        }}

        .stApp {{
            background: var(--fond);
            color: var(--texte);
        }}

        .block-container {{
            max-width: 1560px;
            padding-top: 1rem !important;
            padding-bottom: 2rem;
        }}

        header[data-testid="stHeader"] {{
            background: var(--fond);
            border-bottom: 1px solid var(--ligne);
            backdrop-filter: blur(16px);
            height: 2.6rem !important;
            min-height: 2.6rem !important;
            position: sticky !important;
            top: 0 !important;
            z-index: 900 !important;
        }}

        [data-testid="stDecoration"] {{
            display: none;
        }}

        [data-testid="stToolbar"] {{
            display: flex !important;
            visibility: visible !important;
        }}

        button[aria-label="Open sidebar"],
        button[aria-label="Close sidebar"],
        [data-testid="stSidebarCollapsedControl"] button,
        [data-testid="stSidebarCollapseButton"] {{
            align-items: center !important;
            background: var(--surface) !important;
            border: 1px solid var(--control-border) !important;
            border-radius: 8px !important;
            box-shadow: 0 8px 22px rgba(15, 23, 42, .14) !important;
            color: var(--texte) !important;
            display: flex !important;
            height: 38px !important;
            justify-content: center !important;
            left: 10px !important;
            min-width: 38px !important;
            opacity: 1 !important;
            position: fixed !important;
            top: 66px !important;
            visibility: visible !important;
            width: 38px !important;
            z-index: 20000 !important;
        }}

        section[data-testid="stSidebar"] {{
            background: var(--surface);
            border-right: 1px solid var(--ligne);
            height: 100vh;
            overflow: visible;
        }}

        section[data-testid="stSidebar"] > div,
        section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            background: var(--surface) !important;
            height: 100vh;
            overflow-y: auto;
            padding-top: .85rem;
        }}

        section[data-testid="stSidebar"] [data-testid="stHeading"] h1,
        section[data-testid="stSidebar"] [data-testid="stHeading"] h2,
        section[data-testid="stSidebar"] [data-testid="stHeading"] h3 {{
            color: var(--texte);
            font-size: .86rem;
            letter-spacing: .03em;
            text-transform: uppercase;
        }}

        section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
        section[data-testid="stSidebar"] .stSlider {{
            font-size: .88rem;
        }}

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
            color: var(--muted);
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]) {{
            --button-fill: var(--surface);
            --button-ink: var(--texte);
            --button-border: var(--control-border);
            --button-hover: var(--control-hover);
            --button-active: var(--control-active);
            background: var(--button-fill) !important;
            border: 1px solid var(--button-border) !important;
            border-radius: 8px;
            color: var(--button-ink) !important;
            font-weight: 750;
            min-height: 2.6rem;
            transition: background-color .18s ease, border-color .18s ease, box-shadow .18s ease;
        }}

        [data-testid^="stBase"][data-testid$="Button-primary"],
        [data-testid="stPopoverButton"],
        [data-testid="stPopoverBody"] .stFormSubmitButton button {{
            --button-fill: var(--control-accent);
            --button-ink: var(--control-accent-ink);
            --button-border: var(--control-accent);
            --button-hover: var(--control-accent-hover);
            --button-active: var(--control-accent-active);
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]) :is(p, span),
        [data-testid="stPopoverButton"] :is(p, span) {{
            color: inherit !important;
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]):not(:disabled, [aria-disabled="true"]):hover {{
            background: var(--button-hover) !important;
            border-color: var(--control-focus) !important;
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]):not(:disabled, [aria-disabled="true"]):active {{
            background: var(--button-active) !important;
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]):is(:disabled, [aria-disabled="true"]) {{
            background: var(--control-disabled) !important;
            border-color: var(--ligne) !important;
            color: var(--control-disabled-ink) !important;
            opacity: 1;
        }}

        [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]):focus-visible,
        :is([data-testid="stPopoverButton"], [data-testid="stSidebarCollapseButton"] button,
            [data-testid="stSidebarCollapsedControl"] button, [data-testid="stTab"]):focus-visible,
        section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:focus-visible) {{
            outline: 2px solid var(--control-focus) !important;
            outline-offset: 2px;
        }}

        @media (prefers-reduced-motion: reduce) {{
            [data-testid^="stBase"]:is([data-testid$="Button-primary"], [data-testid$="Button-secondary"]) {{
                transition: none;
            }}
        }}

        section[data-testid="stSidebar"] [role="radiogroup"] {{
            display: grid;
            gap: .42rem;
        }}

        section[data-testid="stSidebar"] [role="radiogroup"] label {{
            background: var(--surface);
            border: 1px solid var(--control-border);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            color: var(--texte);
            min-height: 38px;
            padding: .36rem .5rem;
            transition: background .18s ease, border-color .18s ease, box-shadow .18s ease;
        }}

        section[data-testid="stSidebar"] [role="radiogroup"] label:hover {{
            background: var(--control-hover);
            border-color: var(--control-focus);
        }}

        section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
            background: var(--control-active);
            border-color: var(--control-focus);
            box-shadow: 0 10px 24px rgba(37, 99, 235, .10);
        }}

        .brand-panel {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-md);
            padding: 1rem;
            margin-bottom: 1rem;
        }}

        .brand-panel__row {{
            align-items: center;
            display: flex;
            gap: .72rem;
        }}

        .brand-panel__logo {{
            align-items: center;
            background: var(--control-accent);
            border-radius: 8px;
            color: var(--control-accent-ink);
            display: flex;
            font-size: .82rem;
            font-weight: 950;
            height: 38px;
            justify-content: center;
            letter-spacing: .02em;
            width: 38px;
        }}

        .brand-panel__sigle {{
            color: var(--cyan);
            font-size: .78rem;
            font-weight: 900;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .brand-panel__nom {{
            color: var(--bleu);
            font-size: 1.05rem;
            font-weight: 900;
            line-height: 1.2;
            margin-top: .22rem;
        }}

        .brand-panel__service {{
            color: var(--muted);
            font-size: .82rem;
            margin-top: .35rem;
        }}

        .sidebar-nav {{
            display: grid;
            gap: .4rem;
            margin: .85rem 0 1rem 0;
        }}

        .sidebar-nav__item {{
            align-items: center;
            background: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            color: var(--texte);
            display: flex;
            font-size: .84rem;
            font-weight: 850;
            gap: .62rem;
            padding: .54rem .58rem;
            transition: background .18s ease, border-color .18s ease, color .18s ease;
        }}

        .sidebar-nav__item:hover {{
            background: #F8FAFC;
            border-color: #E2E8F0;
        }}

        .sidebar-nav__item--active {{
            background: var(--control-active);
            border-color: var(--control-focus);
            color: var(--cyan);
        }}

        .sidebar-nav__icon {{
            align-items: center;
            background: var(--surface-subtle);
            border: 1px solid var(--ligne);
            border-radius: 7px;
            color: var(--bleu);
            display: flex;
            flex: 0 0 28px;
            font-size: .68rem;
            font-weight: 950;
            height: 28px;
            justify-content: center;
            letter-spacing: .02em;
            width: 28px;
        }}

        .sidebar-nav__item--active .sidebar-nav__icon {{
            background: var(--control-accent);
            border-color: var(--control-accent);
            color: var(--control-accent-ink);
        }}

        .sidebar-section-label {{
            color: var(--muted);
            font-size: .68rem;
            font-weight: 950;
            letter-spacing: .08em;
            margin: 1rem 0 .45rem 0;
            text-transform: uppercase;
        }}

        .filter-note {{
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            color: var(--muted);
            font-size: .78rem;
            line-height: 1.45;
            margin: .8rem 0 .35rem 0;
            padding: .62rem .68rem;
        }}

        .sidebar-mini-status {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            color: var(--muted);
            font-size: .76rem;
            line-height: 1.45;
            margin-top: .75rem;
            padding: .62rem .68rem;
        }}

        section[data-testid="stSidebar"] {{
            display: block !important;
        }}

        section[data-testid="stSidebar"] > div:first-child {{
            background: var(--surface) !important;
        }}

        .content-header {{
            align-items: center;
            background: transparent;
            display: flex;
            gap: 1rem;
            justify-content: space-between;
            margin: .05rem 0 .75rem 0;
        }}

        .content-header__eyebrow {{
            color: var(--cyan);
            font-size: .72rem;
            font-weight: 950;
            letter-spacing: .09em;
            text-transform: uppercase;
        }}

        .content-header__title {{
            color: var(--bleu);
            font-size: 1.12rem;
            font-weight: 900;
            line-height: 1.2;
            margin-top: .08rem;
        }}

        .content-header__meta {{
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.4;
            margin-top: .12rem;
        }}

        .content-header__actions {{
            align-items: center;
            display: flex;
            flex-wrap: wrap;
            gap: .42rem;
            justify-content: flex-end;
        }}

        .content-header__pill {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 999px;
            color: var(--bleu);
            font-size: .76rem;
            font-weight: 850;
            padding: .34rem .58rem;
            white-space: nowrap;
        }}

        .content-header__pill--live {{
            background: var(--control-accent);
            border-color: var(--control-accent);
            color: var(--control-accent-ink);
        }}

        .command-panel {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            margin: .8rem 0 .95rem 0;
            padding: .95rem;
        }}

        .command-panel__head {{
            align-items: flex-start;
            display: flex;
            gap: .75rem;
            justify-content: space-between;
            margin-bottom: .75rem;
        }}

        .command-panel__title {{
            color: var(--bleu);
            font-size: .98rem;
            font-weight: 950;
            line-height: 1.22;
        }}

        .command-panel__subtitle {{
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.42;
            margin-top: .18rem;
        }}

        .alert-stack {{
            display: grid;
            gap: .55rem;
            margin: .55rem 0;
        }}

        .alert-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-left: 4px solid var(--alert-accent, var(--cyan));
            border-radius: 8px;
            padding: .72rem .82rem;
        }}

        .alert-card--danger {{
            --alert-accent: var(--rouge);
            background: #FFF7F7;
        }}

        .alert-card--warning {{
            --alert-accent: var(--or);
            background: #FFFBEB;
        }}

        .alert-card--success {{
            --alert-accent: var(--vert);
            background: #F0FDF4;
        }}

        .alert-card__label {{
            color: var(--muted);
            font-size: .68rem;
            font-weight: 950;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .alert-card__title {{
            color: var(--bleu);
            font-size: .92rem;
            font-weight: 950;
            line-height: 1.28;
            margin-top: .12rem;
        }}

        .alert-card__text {{
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.42;
            margin-top: .16rem;
        }}

        .detail-grid {{
            display: grid;
            gap: .75rem;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            margin-top: .7rem;
        }}

        .detail-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            padding: .82rem .86rem;
        }}

        .detail-card__label {{
            color: var(--muted);
            font-size: .68rem;
            font-weight: 950;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .detail-card__value {{
            color: var(--bleu);
            font-size: 1.15rem;
            font-weight: 950;
            line-height: 1.18;
            margin-top: .22rem;
        }}

        .detail-card__meta {{
            color: var(--muted);
            font-size: .8rem;
            line-height: 1.42;
            margin-top: .18rem;
        }}

        .priority-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            min-height: 136px;
            padding: .85rem;
        }}

        .priority-card__rank {{
            color: var(--cyan);
            font-size: .68rem;
            font-weight: 950;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .priority-card__title {{
            color: var(--bleu);
            font-size: .94rem;
            font-weight: 950;
            line-height: 1.26;
            margin-top: .16rem;
        }}

        .priority-card__meta {{
            color: var(--muted);
            font-size: .8rem;
            line-height: 1.42;
            margin: .18rem 0 .55rem 0;
        }}

        .hero {{
            background:
                linear-gradient(135deg, rgba(255, 255, 255, .96) 0%, rgba(248, 250, 252, .98) 100%);
            border: 1px solid #DDE6F0;
            border-radius: 8px;
            box-shadow: 0 18px 48px rgba(15, 23, 42, .08);
            margin-bottom: .9rem;
            overflow: hidden;
            padding: 1rem 1.08rem;
            position: relative;
        }}

        .hero::before {{
            background: linear-gradient(180deg, var(--cyan), #14B8A6);
            content: "";
            height: 100%;
            left: 0;
            opacity: .95;
            position: absolute;
            top: 0;
            width: 4px;
        }}

        .hero__layout {{
            display: grid;
            gap: 1rem;
            grid-template-columns: minmax(0, 1.3fr) minmax(280px, .7fr);
        }}

        .hero__decision {{
            align-self: stretch;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            display: grid;
            gap: .55rem;
            padding: .85rem .9rem;
            position: relative;
        }}

        .hero__decision::before {{
            background: var(--hero-accent, var(--cyan));
            border-radius: 999px;
            content: "";
            height: 8px;
            position: absolute;
            right: .85rem;
            top: .85rem;
            width: 8px;
        }}

        .hero__eyebrow {{
            color: var(--muted);
            font-size: .74rem;
            font-weight: 900;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .hero__title {{
            color: var(--bleu);
            font-size: 1.9rem;
            font-weight: 900;
            line-height: 1.16;
            margin-top: .18rem;
        }}

        .hero__copy {{
            color: var(--muted);
            font-size: .93rem;
            line-height: 1.48;
            margin-top: .42rem;
            max-width: 860px;
        }}

        .hero__meta {{
            color: var(--muted);
            display: flex;
            flex-wrap: wrap;
            gap: .45rem .55rem;
            font-size: .84rem;
            margin-top: .62rem;
        }}

        .hero__meta span {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 999px;
            padding: .3rem .55rem;
        }}

        .hero__decision-label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .08em;
            text-transform: uppercase;
        }}

        .hero__decision-value {{
            color: var(--bleu);
            font-size: 1.02rem;
            font-weight: 900;
            line-height: 1.32;
        }}

        .hero__decision-foot {{
            color: var(--muted);
            font-size: .83rem;
            line-height: 1.38;
        }}

        .live-strip {{
            align-items: center;
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            display: flex;
            flex-wrap: wrap;
            gap: .65rem 1rem;
            justify-content: space-between;
            margin: .55rem 0 .9rem 0;
            padding: .72rem .85rem;
        }}

        .live-badge {{
            background: var(--live-accent, var(--vert));
            color: #FFFFFF;
            display: inline-block;
            font-size: .74rem;
            font-weight: 950;
            letter-spacing: .08em;
            border-radius: 999px;
            padding: .28rem .52rem;
            text-transform: uppercase;
        }}

        .live-strip__title {{
            color: var(--bleu);
            font-size: .9rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
        }}

        .live-strip__meta {{
            color: var(--muted);
            font-size: .86rem;
            margin-top: .15rem;
        }}

        .section-title {{
            color: var(--bleu);
            font-size: .98rem;
            font-weight: 950;
            margin: .05rem 0 .55rem 0;
        }}

        .section-head {{
            align-items: flex-end;
            display: flex;
            gap: .85rem;
            justify-content: space-between;
            margin: 1.05rem 0 .55rem 0;
        }}

        .section-head__eyebrow {{
            color: var(--cyan);
            font-size: .72rem;
            font-weight: 950;
            letter-spacing: .09em;
            text-transform: uppercase;
        }}

        .section-head__title {{
            color: var(--bleu);
            font-size: 1.05rem;
            font-weight: 950;
            line-height: 1.22;
            margin-top: .1rem;
        }}

        .section-head__subtitle {{
            color: var(--muted);
            font-size: .84rem;
            line-height: 1.45;
            margin-top: .18rem;
        }}

        .section-title--with-badge {{
            align-items: center;
            display: flex;
            gap: .6rem;
            justify-content: space-between;
        }}

        .section-badge {{
            background: #F2F4F7;
            border: 1px solid var(--ligne);
            border-radius: 999px;
            color: var(--bleu);
            font-size: .74rem;
            font-weight: 900;
            padding: .24rem .5rem;
            white-space: nowrap;
        }}

        .ops-summary {{
            display: grid;
            gap: .75rem;
            grid-template-columns: 1.45fr repeat(3, minmax(160px, 1fr));
            margin: .75rem 0 .95rem 0;
        }}

        .ops-summary__item {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            min-height: 84px;
            padding: .85rem .9rem;
            transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
        }}

        .ops-summary__item:hover,
        .kpi-card:hover,
        .advisor-card:hover,
        .pilot-tile:hover {{
            border-color: #BFD0E4;
            box-shadow: var(--shadow-md);
            transform: translateY(-1px);
        }}

        .ops-summary__item:first-child {{
            background: linear-gradient(135deg, #FFFFFF 0%, #F3F8FF 100%);
            border-color: #D7E8FA;
        }}

        .ops-summary__label {{
            color: var(--muted);
            font-size: .7rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
        }}

        .ops-summary__value {{
            color: var(--bleu);
            font-size: .98rem;
            font-weight: 900;
            line-height: 1.22;
            margin-top: .28rem;
        }}

        .ops-summary__meta {{
            color: var(--muted);
            font-size: .8rem;
            line-height: 1.35;
            margin-top: .22rem;
        }}

        .kpi-grid {{
            display: grid;
            gap: .75rem;
            grid-template-columns: repeat(5, minmax(160px, 1fr));
            margin: .75rem 0 1rem 0;
        }}

        .kpi-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            min-height: 126px;
            padding: .9rem .92rem;
            position: relative;
            transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
        }}

        .kpi-card::before {{
            background: var(--accent, var(--bleu));
            border-radius: 999px;
            content: "";
            height: 8px;
            position: absolute;
            right: .82rem;
            top: .82rem;
            width: 8px;
        }}

        .kpi-card__label {{
            color: var(--muted);
            font-size: .7rem;
            font-weight: 850;
            letter-spacing: .04em;
            text-transform: uppercase;
        }}

        .kpi-card__value {{
            color: var(--bleu);
            font-size: 1.58rem;
            font-weight: 900;
            line-height: 1.1;
            margin-top: .46rem;
            overflow-wrap: anywhere;
        }}

        .kpi-card__detail {{
            color: var(--muted);
            font-size: .82rem;
            margin-top: .38rem;
        }}

        .progress-track {{
            background: #E7EDF5;
            border-radius: 999px;
            height: .38rem;
            margin-top: .62rem;
            overflow: hidden;
        }}

        .progress-fill {{
            background: var(--accent, var(--cyan));
            height: 100%;
            width: var(--pct, 0%);
        }}

        .status-badge {{
            display: inline-block;
            font-size: .72rem;
            font-weight: 950;
            letter-spacing: .06em;
            border-radius: 999px;
            padding: .24rem .48rem;
            text-transform: uppercase;
        }}

        .status-good {{
            background: rgba(11, 122, 83, .11);
            color: var(--vert);
        }}

        .status-watch {{
            background: rgba(184, 135, 24, .14);
            color: #815B09;
        }}

        .status-bad {{
            background: rgba(193, 18, 31, .11);
            color: var(--rouge);
        }}

        .advisor-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-md);
            margin: .75rem 0 .95rem 0;
            padding: 1rem;
            transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
        }}

        .advisor-card__top {{
            align-items: flex-start;
            display: flex;
            gap: 1rem;
            justify-content: space-between;
        }}

        .advisor-card__title {{
            color: var(--bleu);
            font-size: 1.05rem;
            font-weight: 950;
            margin-bottom: .25rem;
        }}

        .advisor-card__subtitle {{
            color: var(--muted);
            font-size: .87rem;
            line-height: 1.45;
        }}

        .advisor-pill {{
            background: var(--advisor-accent, var(--cyan));
            color: #FFFFFF;
            font-size: .74rem;
            font-weight: 950;
            letter-spacing: .06em;
            border-radius: 999px;
            padding: .28rem .52rem;
            text-transform: uppercase;
            white-space: nowrap;
        }}

        .advisor-grid {{
            display: grid;
            gap: .75rem;
            grid-template-columns: 1.2fr 1fr;
            margin-top: .85rem;
        }}

        .advisor-block {{
            background: #F8FAFC;
            border: 1px solid #E1E8F0;
            border-radius: 8px;
            padding: .68rem .76rem;
        }}

        .advisor-block--primary {{
            background: #FFFFFF;
            border-color: #C8D8EA;
            grid-column: span 2;
        }}

        .advisor-block__label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
            margin-bottom: .28rem;
        }}

        .advisor-block__text {{
            color: var(--texte);
            font-size: .9rem;
            line-height: 1.45;
        }}

        .advisor-actions {{
            margin: .35rem 0 0 1rem;
            padding: 0;
        }}

        .advisor-actions li {{
            color: var(--texte);
            font-size: .9rem;
            line-height: 1.45;
            margin-bottom: .18rem;
        }}

        .pilot-strip {{
            display: grid;
            gap: .75rem;
            grid-template-columns: 1.3fr 1fr 1fr;
            margin: .3rem 0 1rem 0;
        }}

        .pilot-tile {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            padding: .78rem .86rem;
            position: relative;
            transition: border-color .18s ease, box-shadow .18s ease, transform .18s ease;
        }}

        .empty-state {{
            background: #F8FAFC;
            border: 1px dashed #C9D6E5;
            border-radius: 8px;
            color: var(--muted);
            padding: .9rem .95rem;
        }}

        .empty-state__title {{
            color: var(--bleu);
            font-size: .94rem;
            font-weight: 950;
            margin-bottom: .2rem;
        }}

        .empty-state__text {{
            font-size: .84rem;
            line-height: 1.45;
        }}

        .loading-frame {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            color: var(--muted);
            font-size: .9rem;
            margin: .75rem 0;
            padding: 1rem;
        }}

        .loading-frame__title {{
            color: var(--bleu);
            font-size: .94rem;
            font-weight: 950;
            margin-bottom: .55rem;
        }}

        .loading-frame__bar {{
            animation: loadingShimmer 1.18s linear infinite;
            background: linear-gradient(90deg, #E8EEF6 0%, #F8FAFC 48%, #E8EEF6 100%);
            background-size: 220% 100%;
            border-radius: 999px;
            height: .62rem;
            margin-top: .46rem;
            width: 100%;
        }}

        .loading-frame__bar--short {{
            width: 64%;
        }}

        @keyframes loadingShimmer {{
            0% {{ background-position: 120% 0; }}
            100% {{ background-position: -120% 0; }}
        }}

        .pilot-tile::before {{
            background: var(--tile-accent, var(--cyan));
            border-radius: 999px;
            content: "";
            height: 8px;
            position: absolute;
            right: .78rem;
            top: .78rem;
            width: 8px;
        }}

        .pilot-tile__label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
        }}

        .pilot-tile__title {{
            color: var(--bleu);
            font-size: .98rem;
            font-weight: 950;
            line-height: 1.2;
            margin-top: .28rem;
        }}

        .pilot-tile__text {{
            color: var(--texte);
            font-size: .84rem;
            line-height: 1.45;
            margin-top: .28rem;
        }}

        .map-role-grid {{
            display: grid;
            gap: .72rem;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            margin: .45rem 0 .85rem 0;
        }}

        .map-role {{
            background: #FFFFFF;
            border: 1px solid #E1E8F0;
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            padding: .74rem .82rem;
            position: relative;
        }}

        .map-role::before {{
            background: var(--role-accent, var(--cyan));
            border-radius: 999px;
            content: "";
            height: 8px;
            position: absolute;
            right: .75rem;
            top: .75rem;
            width: 8px;
        }}

        .map-role__label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
        }}

        .map-role__title {{
            color: var(--bleu);
            font-size: .96rem;
            font-weight: 950;
            line-height: 1.22;
            margin-top: .25rem;
        }}

        .map-role__text {{
            color: var(--texte);
            font-size: .84rem;
            line-height: 1.45;
            margin-top: .25rem;
        }}

        .route-summary {{
            background: #FFFFFF;
            border: 1px solid #DCE8F4;
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            margin: .65rem 0 .85rem 0;
            padding: .75rem .85rem;
        }}

        .route-summary__label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .05em;
            text-transform: uppercase;
        }}

        .route-summary__value {{
            color: var(--bleu);
            font-size: 1rem;
            font-weight: 950;
            line-height: 1.25;
            margin-top: .22rem;
        }}

        .chat-hint {{
            color: var(--muted);
            font-size: .8rem;
            line-height: 1.45;
            margin: .15rem 0 .8rem 0;
            max-width: 100%;
            overflow-wrap: anywhere;
        }}

        .chat-mini-header {{
            align-items: center;
            background: var(--surface-subtle);
            border: 1px solid var(--ligne);
            border-radius: 14px;
            display: flex;
            gap: .6rem;
            margin-bottom: .65rem;
            padding: .7rem .75rem;
            width: 100%;
        }}

        .chat-mini-avatar {{
            align-items: center;
            background: var(--control-accent);
            box-shadow: 0 10px 22px rgba(28, 126, 214, .24);
            border-radius: 999px;
            color: var(--control-accent-ink);
            display: flex;
            flex: 0 0 42px;
            font-size: .92rem;
            font-weight: 950;
            height: 42px;
            justify-content: center;
            width: 42px;
        }}

        .chat-mini-title {{
            color: var(--bleu);
            font-size: .96rem;
            font-weight: 950;
            line-height: 1.15;
        }}

        .chat-mini-subtitle {{
            color: var(--muted);
            font-size: .75rem;
            margin-top: .12rem;
        }}

        .chat-window {{
            background: var(--surface);
            border: 1px solid var(--ligne);
            border-radius: 14px;
            max-height: min(300px, 42vh);
            overflow-y: auto;
            padding: .7rem .5rem .12rem .6rem;
            width: 100%;
        }}

        .chat-quick-actions {{
            display: grid;
            gap: .42rem;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            margin: .78rem 0 .75rem 0;
        }}

        .chat-toolbar-note {{
            color: var(--muted);
            font-size: .75rem;
            margin-top: .1rem;
        }}

        .chat-bubble {{
            border: 1px solid var(--ligne);
            border-radius: 14px;
            box-shadow: 0 8px 18px rgba(23, 50, 77, .04);
            margin-bottom: .6rem;
            padding: .62rem .72rem;
            width: 100%;
        }}

        .chat-bubble--assistant {{
            background: var(--surface-subtle);
            border-left: 4px solid var(--cyan);
        }}

        .chat-bubble--user {{
            background: var(--surface);
            border-left: 4px solid var(--control-accent);
        }}

        .chat-bubble__role {{
            color: var(--muted);
            font-size: .68rem;
            font-weight: 900;
            letter-spacing: .06em;
            margin-bottom: .2rem;
            text-transform: uppercase;
        }}

        .chat-bubble__content {{
            color: var(--texte);
            font-size: .87rem;
            line-height: 1.45;
            overflow-wrap: anywhere;
            white-space: normal;
        }}

        div[data-testid="stPopover"] {{
            bottom: calc(24px + env(safe-area-inset-bottom, 0px)) !important;
            left: auto !important;
            position: fixed !important;
            right: calc(24px + env(safe-area-inset-right, 0px)) !important;
            width: max-content !important;
            z-index: 10000 !important;
        }}

        [data-testid="stPopoverButton"] {{
            align-items: center !important;
            background: var(--button-fill) !important;
            border: 3px solid var(--surface) !important;
            border-radius: 999px !important;
            box-shadow: 0 18px 38px rgba(31, 103, 216, .28) !important;
            color: var(--button-ink) !important;
            display: flex !important;
            font-size: 1.55rem !important;
            font-weight: 950 !important;
            height: 74px !important;
            justify-content: center !important;
            letter-spacing: 0 !important;
            min-width: 74px !important;
            padding: 0 !important;
            width: 74px !important;
        }}

        [data-testid="stPopoverButton"]:hover {{
            background: var(--button-hover) !important;
            box-shadow: 0 24px 46px rgba(31, 103, 216, .34) !important;
        }}

        [data-testid="stPopoverButton"]::after {{
            background: var(--vert);
            border: 2px solid var(--surface);
            border-radius: 999px;
            content: "";
            height: 12px;
            position: absolute;
            right: 6px;
            top: 6px;
            width: 12px;
        }}

        div[data-testid="stPopoverBody"] {{
            background: var(--surface) !important;
            border: 1px solid var(--ligne) !important;
            border-radius: 18px !important;
            box-sizing: border-box !important;
            box-shadow: 0 24px 60px rgba(23, 50, 77, .14) !important;
            max-height: calc(100vh - 116px) !important;
            max-width: min(430px, calc(100vw - 32px)) !important;
            overflow-y: auto !important;
            padding: .2rem !important;
            width: min(430px, calc(100vw - 32px)) !important;
        }}

        div[data-testid="stPopoverBody"] * {{
            box-sizing: border-box;
        }}

        div[data-testid="stPopoverBody"] .stButton button {{
            border-radius: 12px;
            font-size: .8rem;
        }}

        div[data-testid="stPopoverBody"] .stTextInput input {{
            background: var(--surface-subtle) !important;
            border: 1px solid var(--control-border) !important;
            border-radius: 12px !important;
            color: var(--texte) !important;
        }}

        div[data-testid="stPopoverBody"] .stFormSubmitButton button {{
            border-radius: 12px !important;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--surface);
            border-color: var(--ligne) !important;
            border-radius: 8px !important;
            box-shadow: var(--shadow-sm);
        }}

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: var(--control-border) !important;
        }}

        div[data-testid="stTabs"] button {{
            color: var(--muted);
            font-size: .86rem;
            font-weight: 800;
        }}

        div[data-testid="stTabs"] button[aria-selected="true"] {{
            color: var(--cyan);
        }}

        div[data-baseweb="tab-highlight"] {{
            background: var(--cyan);
        }}

        .stSelectbox label,
        .stSlider label,
        .stToggle label,
        .stTextInput label {{
            color: var(--texte) !important;
            font-weight: 850 !important;
        }}

        div[data-testid="stDataFrame"] {{
            border: 1px solid var(--ligne);
            border-radius: 8px;
            overflow: hidden;
        }}

        .stAlert {{
            border-radius: 8px;
        }}

        [data-testid="stHeading"] :is(h1, h2, h3, h4) {{
            color: var(--texte);
        }}

        div[data-testid="stAlert"] {{
            border: 1px solid #E3E8EF;
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
        }}

        div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {{
            color: var(--texte);
            font-size: .88rem;
        }}

        @media (max-width: 1180px) {{
            .kpi-grid {{
                grid-template-columns: repeat(2, minmax(150px, 1fr));
            }}
            .ops-summary {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
            .advisor-grid {{
                grid-template-columns: 1fr;
            }}
            .map-role-grid {{
                grid-template-columns: 1fr;
            }}
            .pilot-strip {{
                grid-template-columns: 1fr;
            }}
            .detail-grid {{
                grid-template-columns: 1fr;
            }}
            .content-header {{
                align-items: flex-start;
                flex-direction: column;
            }}
            .content-header__actions {{
                justify-content: flex-start;
                width: 100%;
            }}
            .hero__layout {{
                grid-template-columns: 1fr;
            }}
        }}

        @media (max-width: 680px) {{
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
            .ops-summary {{
                grid-template-columns: 1fr;
            }}
            .hero__title {{
                font-size: 1.55rem;
            }}
            .content-header__title {{
                font-size: 1rem;
            }}
            .section-head {{
                align-items: flex-start;
                flex-direction: column;
            }}
            .hero {{
                padding: .95rem .9rem;
            }}
            div[data-testid="stPopover"] {{
                bottom: calc(16px + env(safe-area-inset-bottom, 0px)) !important;
                right: calc(16px + env(safe-area-inset-right, 0px)) !important;
            }}
            [data-testid="stPopoverButton"] {{
                min-width: 70px !important;
            }}
            .chat-quick-actions {{
                grid-template-columns: 1fr;
            }}
        }}
        </style>
        """
    )


def _inject_theme(*, dark_mode: bool) -> None:
    if not dark_mode:
        return
    _html(
        """
        <style>
        :root {
            color-scheme: dark;
            --bleu: #F8FAFC;
            --texte: #E5E7EB;
            --muted: #AAB6C5;
            --ligne: #263447;
            --fond: #0F172A;
            --surface: #111827;
            --surface-subtle: #162033;
            --cyan: #8FC6FF;
            --control-border: #7186A3;
            --control-hover: #223754;
            --control-active: #2A4666;
            --control-accent: #9CCBFF;
            --control-accent-hover: #BFDDFF;
            --control-accent-active: #7AB2F0;
            --control-accent-ink: #0B2240;
            --control-disabled: #1B293D;
            --control-disabled-ink: #A5B6CA;
            --control-focus: #9CCBFF;
        }

        .brand-panel,
        .command-panel,
        .content-header__pill:not(.content-header__pill--live),
        .hero,
        .hero__decision,
        .ops-summary__item,
        .kpi-card,
        .advisor-card,
        .detail-card,
        .priority-card {
            background: var(--surface) !important;
            border-color: var(--ligne) !important;
        }

        .filter-note,
        .sidebar-mini-status,
        .advisor-block,
        .empty-state {
            background: var(--surface-subtle) !important;
            border-color: var(--ligne) !important;
        }
        </style>
        """
    )


def _libelle_corridor(corridor_id: str, corridors: list[Corridor]) -> str:
    if corridor_id == _CORRIDOR_ALL:
        return "Réseau complet"
    for c in corridors:
        if c.corridor_id == corridor_id:
            return f"{c.name} ({c.corridor_id})"
    return corridor_id


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _format_age(seconds: float | None) -> str:
    if seconds is None:
        return "aucune donnee"
    if seconds < 60:
        return f"{seconds:.0f} s"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.1f} min"
    return f"{minutes / 60:.1f} h"


def _format_number(value: float, decimals: int = 1) -> str:
    return f"{float(value):,.{decimals}f}".replace(",", " ")


def _section_header(title: str, subtitle: str, *, eyebrow: str, badge: str | None = None) -> None:
    badge_markup = (
        f'<span class="section-badge">{_escape(badge)}</span>' if badge else ""
    )
    _html(
        f"""
        <div class="section-head">
            <div>
                <div class="section-head__eyebrow">{_escape(eyebrow)}</div>
                <div class="section-head__title">{_escape(title)}</div>
                <div class="section-head__subtitle">{_escape(subtitle)}</div>
            </div>
            {badge_markup}
        </div>
        """
    )


def _empty_state(title: str, text: str) -> None:
    _html(
        f"""
        <div class="empty-state">
            <div class="empty-state__title">{_escape(title)}</div>
            <div class="empty-state__text">{_escape(text)}</div>
        </div>
        """
    )


def _loading_state(title: str, text: str) -> None:
    _html(
        f"""
        <div class="loading-frame">
            <div class="loading-frame__title">{_escape(title)}</div>
            <div>{_escape(text)}</div>
            <div class="loading-frame__bar"></div>
            <div class="loading-frame__bar loading-frame__bar--short"></div>
        </div>
        """
    )


def _data_type_notice(data_type: str) -> None:
    _empty_state(
        "Type de donnees masque",
        f"Active '{data_type}' dans la sidebar pour afficher ce bloc.",
    )


def _etat_direct(latest_timestamp: datetime | None) -> tuple[str, str, str, float | None]:
    if latest_timestamp is None:
        return "Aucune donnée", _ROUGE, "Base sans événement", None

    age_seconds = max(0.0, (_now_utc() - latest_timestamp).total_seconds())
    if age_seconds <= 20:
        return "Direct", _VERT, "Flux simulateur actif", age_seconds
    if age_seconds <= 180:
        return "Retard court", _OR, "Flux récent mais ralenti", age_seconds
    return "Historique", _ROUGE, "Relancez le simulateur", age_seconds


def _niveau_operationnel(ci: float) -> tuple[str, str, str]:
    if ci < 0.25:
        return "Réseau fluide", "status-good", _VERT
    if ci < 0.5:
        return "Sous surveillance", "status-watch", _OR
    return "Congestion élevée", "status-bad", _ROUGE


def _couleur_congestion(ci: float) -> list[int]:
    if ci < 0.25:
        return [11, 122, 83, 230]
    if ci < 0.5:
        return [184, 135, 24, 230]
    return [193, 18, 31, 235]


def _accent_congestion(ci: float) -> str:
    if ci < 0.25:
        return _VERT
    if ci < 0.5:
        return _OR
    return _ROUGE


def _pct(value: float, total: float) -> float:
    if total <= 0:
        return 0.0
    return max(0.0, min(100.0, (value / total) * 100.0))


def _date_reference(selected_date: date) -> datetime | None:
    today_utc = _now_utc().date()
    if selected_date >= today_utc:
        return None
    return datetime.combine(selected_date, time(23, 59, 59), tzinfo=timezone.utc)


def _widget_enabled(controls: DashboardControls, name: str) -> bool:
    return name in controls.visible_widgets


def _data_enabled(controls: DashboardControls, name: str) -> bool:
    return name in controls.data_types


def _ordered_widgets(controls: DashboardControls) -> tuple[str, ...]:
    selected = set(controls.visible_widgets)
    base_order = _VIEW_ORDERS.get(controls.view_order, _WIDGETS)
    ordered = [name for name in base_order if name in selected]
    ordered.extend(name for name in controls.visible_widgets if name not in ordered)
    return tuple(ordered)


def _widgets_for_active_route(controls: DashboardControls) -> tuple[str, ...]:
    if controls.active_section == "Vue complète":
        return _ordered_widgets(controls)
    if controls.active_section in controls.visible_widgets:
        return (controls.active_section,)
    return ()


def _safe_date(value: object) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return _now_utc().date()


def _sidebar_nav_item(label: str, icon: str, *, active: bool = False) -> str:
    active_class = " sidebar-nav__item--active" if active else ""
    return (
        f'<div class="sidebar-nav__item{active_class}">'
        f'<span class="sidebar-nav__icon">{_escape(icon)}</span>'
        f"<span>{_escape(label)}</span>"
        "</div>"
    )


def _render_simulation_controls() -> None:
    status = get_simulation_status()
    if status.running:
        st.success(f"{status.label} - PID {status.pid}")
    elif "Erreur" in status.label:
        st.error(status.label)
    else:
        st.info(status.label)
    if status.detail:
        st.caption(status.detail)

    col_start, col_stop = st.columns(2)
    with col_start:
        if st.button(
            "Relancer simulateur" if status.running else "Démarrer simulateur",
            width="stretch",
            help=(
                "Relance le simulateur actif sans créer de doublon."
                if status.running
                else "Lance traffic-simulate en arrière-plan."
            ),
        ):
            result = restart_simulation() if status.running else start_simulation()
            if result.running:
                st.success("Simulation relancée." if status.running else "Simulation démarrée.")
            else:
                st.error(result.detail or result.label)
            st.rerun()
    with col_stop:
        if st.button(
            "Arrêter",
            width="stretch",
            disabled=not status.running,
            help="Arrête la simulation lancée depuis le dashboard.",
        ):
            result = stop_simulation()
            if result.running:
                st.error(result.detail or result.label)
            else:
                st.success("Simulation arrêtée.")
            st.rerun()

    with st.expander("Log simulateur", expanded=False):
        st.code(read_recent_log_lines() or "Aucun log pour le moment.", language="text")


def _render_main_simulation_launcher(live: LiveMetrics) -> None:
    status = get_simulation_status()
    label = "Remettre à zéro et lancer le simulateur"

    with st.container(border=True):
        col_state, col_button = st.columns([0.62, 0.38], gap="large")
        with col_state:
            st.markdown("### Simulation temps réel")
            if status.running:
                st.success(f"Simulation en cours - PID {status.pid}")
            elif "Erreur" in status.label:
                st.error(status.detail or status.label)
            else:
                st.info("Simulation arrêtée")
            st.caption(f"Véhicules actifs maintenant : {live.active_vehicles}")
        with col_button:
            st.write("")
            st.write("")
            if st.button(
                label,
                type="primary",
                width="stretch",
                help="Vide les tables temps réel, puis redémarre le simulateur depuis zéro.",
            ):
                result = restart_demo_from_zero()
                if result.running:
                    st.success("Simulation remise à zéro et relancée.")
                else:
                    st.error(result.detail or result.label)
                st.rerun()


def _render_sidebar(
    *,
    corridors: list[Corridor],
    settings: object,
) -> DashboardControls:
    ids_corridors = [_CORRIDOR_ALL] + [c.corridor_id for c in corridors]
    cities = tuple(dict.fromkeys([str(settings.city), *_VILLES_DISPONIBLES]))

    with st.sidebar:
        _html(
            f"""
            <div class="brand-panel">
                <div class="brand-panel__row">
                    <div class="brand-panel__logo">MRD</div>
                    <div>
                        <div class="brand-panel__sigle">MOURCHID</div>
                        <div class="brand-panel__nom">Traffic Command</div>
                    </div>
                </div>
                <div class="brand-panel__service">Supervision, itinéraires et aide à la décision</div>
            </div>
            """
        )
        st.header("Navigation")
        active_section = st.radio(
            "Section active",
            _NAV_ITEMS,
            index=0,
            key="dashboard_active_section",
            label_visibility="collapsed",
            help="Affiche une section precise ou toute la vue selon le besoin operationnel.",
        )
        _html(
            """
            <div class="filter-note">
                Ajuste le périmètre avant lecture : la vue se recalcule sur le corridor,
                la période et la fenêtre KPI sélectionnés.
            </div>
            """
        )
        st.header("Filtres")
        selected_city = st.selectbox(
            "Ville",
            cities,
            index=cities.index(str(settings.city)),
            help="Filtre la base par ville. Les villes sans données affichent un état vide clair.",
        )
        selected_date = _safe_date(
            st.date_input(
                "Date d'exploitation",
                value=_now_utc().date(),
                max_value=_now_utc().date(),
                help="Pour une date passée, le dashboard charge une fenêtre historique terminant à 23:59 UTC.",
            )
        )
        selection_corridor = st.selectbox(
            "Corridor",
            ids_corridors,
            index=0,
            format_func=lambda cid: _libelle_corridor(cid, corridors),
        )
        corridor_id = None if selection_corridor == _CORRIDOR_ALL else selection_corridor

        fenetre = st.selectbox("Période d'analyse", list(_FENETRES_TEMPS.keys()), index=1)
        since_minutes = _FENETRES_TEMPS[fenetre]

        data_types = tuple(
            st.multiselect(
                "Types de données",
                _DATA_TYPES,
                default=list(_DATA_TYPES),
                help="Limite les sections du dashboard aux familles de données utiles pour l'analyse.",
            )
        )
        live_window = st.slider(
            "Fenêtre des KPI en direct",
            min_value=1,
            max_value=15,
            value=int(settings.live_window_minutes),
            help="Durée utilisée pour calculer les indicateurs instantanés.",
        )

        st.divider()
        st.header("Personnalisation")
        visible_widgets = tuple(
            st.multiselect(
                "Widgets affichés",
                _WIDGETS,
                default=list(_WIDGETS),
                help="Choisis les blocs visibles pour adapter la vue au rôle de l'utilisateur.",
            )
        )
        view_order = st.selectbox(
            "Ordre des blocs",
            tuple(_VIEW_ORDERS.keys()),
            index=0,
            help="Reorganise la priorite visuelle selon le role : exploitation, carte ou analyse.",
        )
        target_corridor = st.session_state.pop("detail_corridor_target", None)
        if target_corridor in ids_corridors:
            st.session_state["detail_corridor_select"] = target_corridor
        if "detail_corridor_select" not in st.session_state:
            st.session_state["detail_corridor_select"] = (
                selection_corridor
                if selection_corridor != _CORRIDOR_ALL
                else ids_corridors[1]
                if len(ids_corridors) > 1
                else _CORRIDOR_ALL
            )
        if st.session_state["detail_corridor_select"] not in ids_corridors:
            st.session_state["detail_corridor_select"] = _CORRIDOR_ALL
        detail_selection = st.selectbox(
            "Corridor détaillé",
            ids_corridors,
            format_func=lambda cid: _libelle_corridor(cid, corridors),
            key="detail_corridor_select",
            help="Alimente la vue détail et les actions rapides.",
        )
        detail_corridor_id = None if detail_selection == _CORRIDOR_ALL else detail_selection
        dark_mode = st.toggle(
            "Mode sombre",
            value=False,
            help="Mode de lecture réduit pour postes de supervision ou faible luminosité.",
        )

        st.divider()
        st.header("Exploitation")
        auto_refresh = st.toggle(
            "Actualisation automatique",
            value=True,
            help=(
                "Désactivé par défaut pour éviter le flash visuel. Active-le "
                "pendant une démo live si tu veux un rafraîchissement continu."
            ),
        )
        refresh_ms = st.slider(
            "Cadence auto",
            min_value=1000,
            max_value=30000,
            step=1000,
            value=max(1000, int(settings.dashboard_refresh_ms)),
            format="%d ms",
            disabled=not auto_refresh,
        )
        if st.button("Rafraîchir maintenant", width="stretch"):
            st.rerun()
        _html(
            f"""
            <div class="sidebar-mini-status">
                Vue : <strong>{_escape(selected_city)}</strong><br>
                Date : <strong>{_escape(selected_date.isoformat())}</strong><br>
                Widgets : <strong>{len(visible_widgets)} actifs</strong>
            </div>
            """
        )

    return DashboardControls(
        city=str(selected_city),
        selected_date=selected_date,
        selection_corridor=selection_corridor,
        corridor_id=corridor_id,
        detail_corridor_id=detail_corridor_id,
        fenetre=fenetre,
        since_minutes=since_minutes,
        live_window=int(live_window),
        data_types=data_types,
        visible_widgets=visible_widgets,
        active_section=str(active_section),
        view_order=str(view_order),
        auto_refresh=bool(auto_refresh),
        refresh_ms=int(refresh_ms),
        dark_mode=bool(dark_mode),
    )


def _content_header(
    *,
    city: str,
    corridor: str,
    periode: str,
    active_section: str,
    state: str,
    latest_timestamp: datetime | None,
    auto_refresh: bool,
) -> None:
    latest = (
        latest_timestamp.strftime("%H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucun signal"
    )
    refresh_label = "Auto" if auto_refresh else "Manuel"
    _html(
        f"""
        <div class="content-header">
            <div>
                <div class="content-header__eyebrow">Dashboard trafic</div>
                <div class="content-header__title">Cockpit de supervision opérationnelle</div>
                <div class="content-header__meta">
                    {_escape(city)} - {_escape(corridor)} - {_escape(periode)}
                </div>
            </div>
            <div class="content-header__actions">
                <span class="content-header__pill content-header__pill--live">{_escape(state)}</span>
                <span class="content-header__pill">Vue : {_escape(active_section)}</span>
                <span class="content-header__pill">Signal : {_escape(latest)}</span>
                <span class="content-header__pill">Rafraîchissement : {_escape(refresh_label)}</span>
            </div>
        </div>
        """
    )


def _hero(
    *,
    city: str,
    corridor: str,
    periode: str,
    status: str,
    advice: TrafficAdvice,
    live: LiveMetrics,
    latest_timestamp: datetime | None,
    accent: str,
) -> None:
    latest = (
        latest_timestamp.strftime("%H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucune donnée"
    )
    _html(
        f"""
        <div class="hero" style="--hero-accent: {accent}">
            <div class="hero__layout">
                <div>
                    <div class="hero__eyebrow">Pilotage temps réel du réseau</div>
                    <div class="hero__title">Tableau de bord opérationnel</div>
                    <div class="hero__copy">
                        Vue exécutive pour prioriser les corridors, surveiller les risques
                        et guider les décisions d'exploitation en quelques secondes.
                    </div>
                    <div class="hero__meta">
                        <span>Ville : <strong>{_escape(city)}</strong></span>
                        <span>Corridor : <strong>{_escape(corridor)}</strong></span>
                        <span>Période : <strong>{_escape(periode)}</strong></span>
                        <span>Dernier signal : <strong>{_escape(latest)}</strong></span>
                    </div>
                </div>
                <div class="hero__decision">
                    <div class="hero__decision-label">Décision recommandée</div>
                    <div class="hero__decision-value">{_escape(advice.decision)}</div>
                    <div class="hero__decision-foot">
                        {_escape(status)} - congestion {_escape(f"{live.congestion_index:.2f}")},
                        flux {_escape(_format_number(live.events_per_min))}/min,
                        corridor prioritaire : {_escape(advice.priority)}.
                    </div>
                </div>
            </div>
        </div>
        """
    )


def _live_strip(
    *,
    etat: str,
    message: str,
    age: float | None,
    latest_timestamp: datetime | None,
    accent: str,
    refresh_ms: int,
    auto_refresh: bool,
) -> None:
    horodatage = (
        latest_timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucun événement"
    )
    refresh_label = f"{refresh_ms / 1000:.0f} s" if auto_refresh else "manuel"
    _html(
        f"""
        <div class="live-strip" style="--live-accent: {accent}">
            <div>
                <span class="live-badge">{_escape(etat)}</span>
                <span class="live-strip__title"> Supervision temps réel</span>
                <div class="live-strip__meta">
                    {_escape(message)} · dernière donnée : {_escape(horodatage)}
                </div>
            </div>
            <div class="live-strip__meta">
                retard : <strong>{_escape(_format_age(age))}</strong> - rafraichissement : <strong>{_escape(refresh_label)}</strong>
            </div>
        </div>
        """
    )


def _ops_summary(
    *,
    advice: TrafficAdvice,
    status: str,
    live: LiveMetrics,
    latest_timestamp: datetime | None,
    refresh_ms: int,
    auto_refresh: bool,
) -> None:
    latest = (
        latest_timestamp.strftime("%H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucune donnée"
    )
    refresh_label = f"{refresh_ms / 1000:.0f}s auto" if auto_refresh else "manuel"
    _html(
        f"""
        <div class="ops-summary">
            <div class="ops-summary__item">
                <div class="ops-summary__label">Action prioritaire</div>
                <div class="ops-summary__value">{_escape(advice.decision)}</div>
                <div class="ops-summary__meta">Corridor prioritaire : {_escape(advice.priority)}</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">État réseau</div>
                <div class="ops-summary__value">{_escape(status)}</div>
                <div class="ops-summary__meta">Niveau de risque : {_escape(advice.risk_level)}</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">Qualité du signal</div>
                <div class="ops-summary__value">{_format_number(live.active_vehicles, 0)} actifs</div>
                <div class="ops-summary__meta">{_format_number(live.events_per_min)} événements/min</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">Actualisation</div>
                <div class="ops-summary__value">{_escape(refresh_label)}</div>
                <div class="ops-summary__meta">Dernier événement : {_escape(latest)}</div>
            </div>
        </div>
        """
    )


def _kpi_card(
    label: str,
    value: str,
    detail: str,
    *,
    accent: str,
    progress_pct: float | None = None,
) -> str:
    progress = ""
    if progress_pct is not None:
        progress = (
            f'<div class="progress-track">'
            f'<div class="progress-fill" style="--pct: {progress_pct:.1f}%"></div>'
            f"</div>"
        )
    return (
        f'<div class="kpi-card" style="--accent: {accent}">'
        f'<div class="kpi-card__label">{_escape(label)}</div>'
        f'<div class="kpi-card__value">{_escape(value)}</div>'
        f'<div class="kpi-card__detail">{_escape(detail)}</div>'
        f"{progress}"
        f"</div>"
    )


def _kpi_grid(cards: list[str]) -> None:
    _html('<div class="kpi-grid">' + "".join(cards) + "</div>")


def _priority_rows(summary: pd.DataFrame, limit: int = 3) -> pd.DataFrame:
    ranked = _summary_analytics(summary)
    if ranked.empty:
        return ranked
    return ranked.head(limit).copy()


def _priority_corridor_id(summary: pd.DataFrame) -> str | None:
    ranked = _priority_rows(summary, limit=1)
    if ranked.empty or "corridor_id" not in ranked.columns:
        return None
    return str(ranked.iloc[0]["corridor_id"])


def _alert_markup(kind: str, label: str, title: str, text: str) -> str:
    return (
        f'<div class="alert-card alert-card--{_escape(kind)}">'
        f'<div class="alert-card__label">{_escape(label)}</div>'
        f'<div class="alert-card__title">{_escape(title)}</div>'
        f'<div class="alert-card__text">{_escape(text)}</div>'
        "</div>"
    )


def _alert_center(
    *,
    advice: TrafficAdvice,
    live: LiveMetrics,
    summary: pd.DataFrame,
    etat_flux: str,
    age_flux: float | None,
) -> None:
    alerts: list[str] = []
    ranked = _summary_analytics(summary)
    critical_count = (
        int((ranked["congestion_index"] >= 0.5).sum())
        if not ranked.empty and "congestion_index" in ranked.columns
        else 0
    )

    if live.congestion_index >= 0.5 or advice.risk_level.lower().startswith("ele"):
        alerts.append(
            _alert_markup(
                "danger",
                "Priorité haute",
                "Congestion critique détectée",
                f"{advice.priority} doit être suivi en priorité. {advice.decision}",
            )
        )
    elif live.congestion_index >= 0.25 or advice.risk_level.lower().startswith("moy"):
        alerts.append(
            _alert_markup(
                "warning",
                "Surveillance",
                "Trafic sous pression",
                f"{advice.priority} mérite une observation rapprochée sur les prochaines minutes.",
            )
        )

    if critical_count:
        alerts.append(
            _alert_markup(
                "danger",
                "Corridors",
                f"{critical_count} corridor(s) en niveau élevé",
                "Les axes en rouge doivent être comparés à la carte et au journal opérationnel.",
            )
        )

    if age_flux is None or age_flux > 180 or etat_flux.lower().startswith("historique"):
        alerts.append(
            _alert_markup(
                "warning",
                "Signal",
                "Flux temps réel à vérifier",
                "Le dashboard exploite les dernières données disponibles, mais le flux live n'est pas pleinement frais.",
            )
        )

    if not alerts:
        alerts.append(
            _alert_markup(
                "success",
                "Situation",
                "Aucune alerte prioritaire",
                "Le réseau reste lisible. Maintiens la supervision normale et conserve les exports pour le suivi.",
            )
        )

    _html(
        f"""
        <div class="command-panel">
            <div class="command-panel__head">
                <div>
                    <div class="command-panel__title">Alertes et priorités</div>
                    <div class="command-panel__subtitle">
                        Signaux triés pour réduire le temps entre observation et action.
                    </div>
                </div>
                <span class="content-header__pill">{len(alerts)} signal(aux)</span>
            </div>
            <div class="alert-stack">{''.join(alerts)}</div>
        </div>
        """
    )


def _to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def _pdf_escape(value: object) -> str:
    text = str(value).encode("latin-1", errors="replace").decode("latin-1")
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _simple_pdf(lines: list[str]) -> bytes:
    content_lines = ["BT", "/F1 11 Tf", "50 790 Td", "14 TL"]
    for line in lines[:48]:
        content_lines.append(f"({_pdf_escape(line)}) Tj")
        content_lines.append("T*")
    content_lines.append("ET")
    content = "\n".join(content_lines).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n" + content + b"\nendstream",
    ]
    pdf = b"%PDF-1.4\n"
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{index} 0 obj\n".encode("ascii") + obj + b"\nendobj\n"
    xref_position = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n".encode("ascii")
    pdf += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        pdf += f"{offset:010d} 00000 n \n".encode("ascii")
    pdf += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_position}\n%%EOF\n"
    ).encode("ascii")
    return pdf


def _build_pdf_report(
    *,
    controls: DashboardControls,
    advice: TrafficAdvice,
    live: LiveMetrics,
    latest_timestamp: datetime | None,
    summary: pd.DataFrame,
) -> bytes:
    latest = (
        latest_timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucun signal"
    )
    lines = [
        "MOURCHID - Rapport operationnel",
        f"Ville : {controls.city}",
        f"Date : {controls.selected_date.isoformat()}",
        f"Periode : {controls.fenetre}",
        f"Dernier signal : {latest}",
        "",
        "Synthese",
        f"Decision : {advice.decision}",
        f"Corridor prioritaire : {advice.priority}",
        f"Risque : {advice.risk_level}",
        f"Vitesse moyenne : {live.avg_speed_kmh:.1f} km/h",
        f"Congestion : {live.congestion_index:.2f} ({live.congestion_level})",
        f"Flux : {live.events_per_min:.1f} evenements/min",
        "",
        "Corridors prioritaires",
    ]
    ranked = _priority_rows(summary, limit=8)
    if ranked.empty:
        lines.append("Aucun corridor disponible.")
    else:
        for _, row in ranked.iterrows():
            lines.append(
                f"- {row.get('nom', row.get('corridor_id', 'corridor'))}: "
                f"risque {float(row.get('risk_pct', 0.0)):.0f}%, "
                f"congestion {float(row.get('congestion_index', 0.0)):.2f}, "
                f"vitesse {float(row.get('avg_speed_kmh', 0.0)):.1f} km/h"
            )
    return _simple_pdf(lines)


def _export_actions(
    *,
    controls: DashboardControls,
    advice: TrafficAdvice,
    live: LiveMetrics,
    latest_timestamp: datetime | None,
    summary: pd.DataFrame,
    rollup: pd.DataFrame,
    recent: pd.DataFrame,
) -> None:
    export_summary = _summary_analytics(summary)
    base_name = f"traffic_{controls.city.lower()}_{controls.selected_date.isoformat()}"
    with st.container(border=True):
        _html(
            """
            <div class="command-panel__head">
                <div>
                    <div class="command-panel__title">Actions rapides et exports</div>
                    <div class="command-panel__subtitle">
                        Extraction des données et commandes utiles sans quitter la vue opérationnelle.
                    </div>
                </div>
            </div>
            """
        )
        col_refresh, col_focus, col_summary, col_events, col_pdf = st.columns(5, gap="small")
        with col_refresh:
            if st.button("Rafraîchir", width="stretch", help="Recharge immédiatement les indicateurs."):
                st.rerun()
        with col_focus:
            priority_id = _priority_corridor_id(summary)
            if st.button(
                "Priorite",
                width="stretch",
                disabled=priority_id is None,
                help="Ouvre le detail du corridor le plus sensible.",
            ):
                st.session_state["detail_corridor_target"] = priority_id
                st.rerun()
        with col_summary:
            st.download_button(
                "Synthèse CSV",
                data=_to_csv_bytes(export_summary),
                file_name=f"{base_name}_synthese.csv",
                mime="text/csv",
                width="stretch",
                disabled=export_summary.empty,
                help="Télécharge les KPI par corridor visibles dans le dashboard.",
            )
        with col_events:
            st.download_button(
                "Journal CSV",
                data=_to_csv_bytes(recent),
                file_name=f"{base_name}_journal.csv",
                mime="text/csv",
                width="stretch",
                disabled=recent.empty,
                help="Télécharge les derniers événements véhicules filtrés.",
            )
        with col_pdf:
            st.download_button(
                "Rapport PDF",
                data=_build_pdf_report(
                    controls=controls,
                    advice=advice,
                    live=live,
                    latest_timestamp=latest_timestamp,
                    summary=summary,
                ),
                file_name=f"{base_name}_rapport.pdf",
                mime="application/pdf",
                width="stretch",
                help="Rapport PDF léger généré sans dépendance externe.",
            )
        if not rollup.empty:
            st.download_button(
                "Exporter les tendances CSV",
                data=_to_csv_bytes(rollup),
                file_name=f"{base_name}_tendances.csv",
                mime="text/csv",
                width="stretch",
            )


def _priority_cards(summary: pd.DataFrame) -> None:
    ranked = _priority_rows(summary, limit=3)
    if ranked.empty:
        _empty_state(
            "Aucun corridor prioritaire",
            "Les cartes d'action apparaissent dès que les KPI par corridor sont disponibles.",
        )
        return

    cols = st.columns(len(ranked), gap="small")
    for index, (_, row) in enumerate(ranked.iterrows(), start=1):
        corridor_id = str(row.get("corridor_id", ""))
        with cols[index - 1]:
            _html(
                f"""
                <div class="priority-card">
                    <div class="priority-card__rank">Priorité {index}</div>
                    <div class="priority-card__title">{_escape(row.get("nom", corridor_id))}</div>
                    <div class="priority-card__meta">
                        Risque {float(row.get("risk_pct", 0.0)):.0f}% -
                        congestion {float(row.get("congestion_index", 0.0)):.2f} -
                        vitesse {float(row.get("avg_speed_kmh", 0.0)):.1f} km/h
                    </div>
                </div>
                """
            )
            if st.button("Voir détails", key=f"detail_{corridor_id}", width="stretch"):
                st.session_state["detail_corridor_target"] = corridor_id
                st.rerun()


def _corridor_detail_panel(
    *,
    controls: DashboardControls,
    summary: pd.DataFrame,
    recent: pd.DataFrame,
) -> None:
    if controls.detail_corridor_id is None:
        _empty_state(
            "Sélectionne un corridor",
            "Choisis un corridor dans la sidebar ou depuis une carte de priorité pour afficher le détail.",
        )
        return

    ranked = _summary_analytics(summary)
    if ranked.empty or "corridor_id" not in ranked.columns:
        _empty_state(
            "Détail indisponible",
            "Aucune synthèse corridor ne correspond aux filtres actuels.",
        )
        return

    detail = ranked[ranked["corridor_id"].astype(str) == str(controls.detail_corridor_id)]
    if detail.empty:
        _empty_state(
            "Corridor sans données",
            "Le corridor sélectionné n'a pas encore de données dans la période filtrée.",
        )
        return

    row = detail.iloc[0]
    latest = row.get("latest_timestamp", None)
    latest_text = (
        pd.to_datetime(latest).strftime("%Y-%m-%d %H:%M UTC")
        if pd.notna(latest)
        else "aucun signal"
    )
    _html(
        f"""
        <div class="detail-grid">
            <div class="detail-card">
                <div class="detail-card__label">Corridor</div>
                <div class="detail-card__value">{_escape(row.get("nom", controls.detail_corridor_id))}</div>
                <div class="detail-card__meta">Dernier signal : {_escape(latest_text)}</div>
            </div>
            <div class="detail-card">
                <div class="detail-card__label">Risque</div>
                <div class="detail-card__value">{float(row.get("risk_pct", 0.0)):.0f}%</div>
                <div class="detail-card__meta">Congestion : {float(row.get("congestion_index", 0.0)):.2f}</div>
            </div>
            <div class="detail-card">
                <div class="detail-card__label">Performance</div>
                <div class="detail-card__value">{float(row.get("avg_speed_kmh", 0.0)):.1f} km/h</div>
                <div class="detail-card__meta">Flux : {float(row.get("events_per_min", 0.0)):.1f}/min</div>
            </div>
        </div>
        """
    )

    corridor_events = recent
    if not recent.empty and "corridor_id" in recent.columns:
        corridor_events = recent[
            recent["corridor_id"].astype(str) == str(controls.detail_corridor_id)
        ]
    with st.expander("Journal filtré du corridor", expanded=False):
        if corridor_events.empty:
            _empty_state(
                "Aucun événement récent",
                "Le détail s'affichera dès que ce corridor publiera des positions récentes.",
            )
        else:
            st.dataframe(
                corridor_events.sort_values("timestamp", ascending=False),
                width="stretch",
                hide_index=True,
                height=240,
            )


def _advisor_accent(risk_level: str) -> str:
    if risk_level.lower().startswith("ele"):
        return _ROUGE
    if risk_level.lower().startswith("moy"):
        return _OR
    if risk_level.lower().startswith("fai"):
        return _VERT
    return _CYAN


def _advisor_panel(advice: TrafficAdvice) -> None:
    actions = "".join(
        f"<li>{_escape(action)}</li>" for action in advice.next_actions
    )
    accent = _advisor_accent(advice.risk_level)
    _html(
        f"""
        <div class="advisor-card" style="--advisor-accent: {accent}">
            <div class="advisor-card__top">
                <div>
                    <div class="advisor-card__title">Assistant décisionnel trafic</div>
                    <div class="advisor-card__subtitle">
                        Analyse automatique des KPI, de la carte et des tendances récentes.
                    </div>
                </div>
                <div class="advisor-pill">Risque : {_escape(advice.risk_level)}</div>
            </div>
            <div class="advisor-grid">
                <div class="advisor-block advisor-block--primary">
                    <div class="advisor-block__label">Meilleure décision proposée</div>
                    <div class="advisor-block__text">{_escape(advice.decision)}</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Ce que l'assistant remarque</div>
                    <div class="advisor-block__text">{_escape(advice.observation)}</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Corridor prioritaire</div>
                    <div class="advisor-block__text">{_escape(advice.priority)}</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Pourquoi cette décision</div>
                    <div class="advisor-block__text">{_escape(advice.reason)}</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Anticipation</div>
                    <div class="advisor-block__text">{_escape(advice.prediction)} Confiance : {_escape(advice.confidence)}.</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Actions recommandées</div>
                    <ul class="advisor-actions">{actions}</ul>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">État global</div>
                    <div class="advisor-block__text">{_escape(advice.status)}</div>
                </div>
            </div>
        </div>
        """
    )


def _pilot_strip(
    *,
    advice: TrafficAdvice,
    network_status: str,
    origin: str,
    destination: str,
    best_trip_name: str | None,
) -> None:
    route_text = (
        f"{origin} -> {destination} via {best_trip_name}"
        if best_trip_name and origin != destination
        else "Choisir un depart et une arrivee pour activer la recommandation."
    )
    _html(
        f"""
        <div class="pilot-strip">
            <div class="pilot-tile" style="--tile-accent: {_CYAN}">
                <div class="pilot-tile__label">Decision prioritaire</div>
                <div class="pilot-tile__title">{_escape(advice.decision)}</div>
                <div class="pilot-tile__text">{_escape(advice.reason)}</div>
            </div>
            <div class="pilot-tile" style="--tile-accent: {_VERT}">
                <div class="pilot-tile__label">Trajet recommande</div>
                <div class="pilot-tile__title">{_escape(route_text)}</div>
                <div class="pilot-tile__text">Corridor prioritaire : {_escape(advice.priority)}</div>
            </div>
            <div class="pilot-tile" style="--tile-accent: {_OR}">
                <div class="pilot-tile__label">Lecture reseau</div>
                <div class="pilot-tile__title">{_escape(network_status)}</div>
                <div class="pilot-tile__text">{_escape(advice.prediction)}</div>
            </div>
        </div>
        """
    )


def _chat_message_markup(message: dict[str, str]) -> str:
    role = message.get("role", "assistant")
    role_label = "Vous" if role == "user" else "Assistant trafic"
    role_class = "chat-bubble--user" if role == "user" else "chat-bubble--assistant"
    content = _escape(message.get("content", "")).replace("\n", "<br>")
    return (
        f'<div class="chat-bubble {role_class}">'
        f'<div class="chat-bubble__role">{_escape(role_label)}</div>'
        f'<div class="chat-bubble__content">{content}</div>'
        f"</div>"
    )


def _init_traffic_chat() -> None:
    if "traffic_chat_messages" not in st.session_state:
        st.session_state.traffic_chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Bonjour. Je suis l'assistant trafic. Pose-moi une question sur "
                    "la congestion, les KPI, la carte ou la decision a prendre."
                ),
            }
        ]
    else:
        for message in st.session_state.traffic_chat_messages:
            if message.get("role") == "assistant":
                message["content"] = (
                    message.get("content", "")
                    .replace("décision à prendre", "decision a prendre")
                    .replace("décision à prendre", "decision a prendre")
                )


def _traffic_chat_dock(
    *,
    advice: TrafficAdvice,
    live,
    summary: pd.DataFrame,
    total_vehicles: int,
) -> None:
    _init_traffic_chat()

    with st.popover("AI", width="content"):
        _html(
            """
            <div class="chat-mini-header">
                <div class="chat-mini-avatar">BOT</div>
                <div>
                    <div class="chat-mini-title">Assistant trafic</div>
                    <div class="chat-mini-subtitle">Visible, rapide et oriente decision</div>
                </div>
            </div>
            """
        )
        _html(
            '<div class="chat-hint">Je reponds uniquement aux questions sur le trafic, la carte, les KPI, la congestion, les predictions et les decisions utiles.</div>'
        )

        _html('<div class="chat-toolbar-note">Questions rapides pour demarrer.</div>')
        quick_left, quick_right = st.columns(2, gap="small")
        with quick_left:
            if st.button("Decision actuelle", key="chat_quick_decision", width="stretch"):
                question = "Quelle est la meilleure decision maintenant ?"
                st.session_state.traffic_chat_messages.append({"role": "user", "content": question})
                st.session_state.traffic_chat_messages.append(
                    {
                        "role": "assistant",
                        "content": answer_traffic_question(
                            question=question,
                            advice=advice,
                            live=live,
                            summary=summary,
                            total_vehicles=total_vehicles,
                        ),
                    }
                )
                st.rerun()
        with quick_right:
            if st.button("Risque a venir", key="chat_quick_risk", width="stretch"):
                question = "Quel risque faut-il anticiper sur la carte ?"
                st.session_state.traffic_chat_messages.append({"role": "user", "content": question})
                st.session_state.traffic_chat_messages.append(
                    {
                        "role": "assistant",
                        "content": answer_traffic_question(
                            question=question,
                            advice=advice,
                            live=live,
                            summary=summary,
                            total_vehicles=total_vehicles,
                        ),
                    }
                )
                st.rerun()

        messages = st.session_state.traffic_chat_messages[-8:]
        _html(
            '<div class="chat-window">'
            + "".join(_chat_message_markup(message) for message in messages)
            + "</div>"
        )

        with st.form("traffic_chat_form", clear_on_submit=True):
            question = st.text_input(
                "Votre question",
                placeholder="Ex : Que dois-je faire maintenant ?",
            )
            submitted = st.form_submit_button("Envoyer", width="stretch")

        if submitted and question.strip():
            st.session_state.traffic_chat_messages.append(
                {"role": "user", "content": question}
            )
            answer = answer_traffic_question(
                question=question,
                advice=advice,
                live=live,
                summary=summary,
                total_vehicles=total_vehicles,
            )
            st.session_state.traffic_chat_messages.append(
                {"role": "assistant", "content": answer}
            )
            st.rerun()

        if st.button("Effacer la conversation", width="stretch"):
            del st.session_state.traffic_chat_messages
            st.rerun()


def _enrichir_resume_corridors(
    summary: pd.DataFrame,
    corridors: list[Corridor],
) -> pd.DataFrame:
    if summary.empty:
        return summary

    corridor_info = {
        c.corridor_id: {
            "nom": c.name,
            "free_flow_speed_kmh": float(c.free_flow_speed_kmh),
        }
        for c in corridors
    }

    df = summary.copy()
    df["nom"] = df["corridor_id"].map(
        lambda cid: corridor_info.get(cid, {}).get("nom", cid)
    )
    df["free_flow_speed_kmh"] = df["corridor_id"].map(
        lambda cid: corridor_info.get(cid, {}).get("free_flow_speed_kmh", 45.0)
    )
    df["congestion_index"] = df.apply(
        lambda row: congestion_index(
            float(row["avg_speed_kmh"]), float(row["free_flow_speed_kmh"])
        ),
        axis=1,
    )
    max_flow = max(1.0, float(pd.to_numeric(df["events_per_min"], errors="coerce").fillna(0.0).max()))
    max_vehicles = max(1.0, float(pd.to_numeric(df["active_vehicles"], errors="coerce").fillna(0.0).max()))
    flow_pressure = (
        pd.to_numeric(df["events_per_min"], errors="coerce").fillna(0.0) / max_flow
    ).clip(0.0, 1.0)
    vehicle_pressure = (
        pd.to_numeric(df["active_vehicles"], errors="coerce").fillna(0.0) / max_vehicles
    ).clip(0.0, 1.0)
    operational_floor = (flow_pressure * 0.08 + vehicle_pressure * 0.06).clip(0.0, 0.18)
    df["congestion_index"] = df["congestion_index"].combine(operational_floor, max).clip(0.0, 1.0)
    no_signal = (
        (pd.to_numeric(df["events_per_min"], errors="coerce").fillna(0.0) <= 0)
        & (pd.to_numeric(df["active_vehicles"], errors="coerce").fillna(0.0) <= 0)
    )
    df.loc[no_signal, "congestion_index"] = 0.0
    df["congestion_level"] = df["congestion_index"].map(congestion_label)
    df["couleur"] = df["congestion_index"].map(_couleur_congestion)
    df["accent"] = df["congestion_index"].map(_accent_congestion)
    return df.sort_values("events_per_min", ascending=False)


def _zero_summary_for_corridors(corridors: list[Corridor]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "corridor_id": [c.corridor_id for c in corridors],
            "avg_speed_kmh": [0.0 for _ in corridors],
            "active_vehicles": [0 for _ in corridors],
            "event_count": [0 for _ in corridors],
            "latest_timestamp": [pd.NaT for _ in corridors],
            "events_per_min": [0.0 for _ in corridors],
        }
    )


def _zero_rollup_now() -> pd.DataFrame:
    minute = pd.Timestamp.now(tz="UTC").floor("min")
    return pd.DataFrame(
        {
            "minute": [minute],
            "avg_speed_kmh": [0.0],
            "active_vehicles": [0],
            "event_count": [0],
            "events_per_min": [0.0],
            "congestion_index": [0.0],
            "congestion_level": ["FAIBLE"],
        }
    )


def _live_with_operational_congestion(live: LiveMetrics, summary: pd.DataFrame) -> LiveMetrics:
    if summary.empty or "congestion_index" not in summary.columns:
        return live
    pressure = float(
        pd.to_numeric(summary["congestion_index"], errors="coerce")
        .fillna(0.0)
        .max()
    )
    if pressure <= live.congestion_index:
        return live
    return replace(
        live,
        congestion_index=pressure,
        congestion_level=congestion_label(pressure),
    )


def _resume_par_corridor(summary: pd.DataFrame) -> dict[str, dict]:
    if summary.empty:
        return {}
    return {str(row["corridor_id"]): dict(row) for _, row in summary.iterrows()}


def _route_points() -> list[str]:
    return available_route_points()


def _corridor_center(corridor: Corridor) -> tuple[float, float]:
    pts = corridor.polyline
    if not pts:
        return 34.02, -6.84
    lat = sum(p[0] for p in pts) / len(pts)
    lon = sum(p[1] for p in pts) / len(pts)
    return lat, lon


def _waze_iframe_url(*, lat: float, lon: float, zoom: int = 13, pin: bool = True) -> str:
    zoom = max(3, min(17, int(zoom)))
    pin_value = "&pin=1" if pin else ""
    return f"https://embed.waze.com/fr/iframe?zoom={zoom}&lat={lat:.6f}&lon={lon:.6f}{pin_value}"


def _waze_deeplink(*, lat: float, lon: float, navigate: bool = False) -> str:
    navigate_part = "&navigate=yes" if navigate else ""
    return f"https://www.waze.com/ul?ll={lat:.6f},{lon:.6f}&z=12{navigate_part}"


def _carte_waze(
    *,
    corridor_focus: Corridor | None,
    best_trip_name: str | None,
    origin: str | None = None,
    destination: str | None = None,
    height_px: int = 710,
) -> None:
    focus = corridor_focus
    if focus is None:
        corridors = rabat_corridors()
        focus = corridors[0] if corridors else None

    if focus is None:
        st.warning("Impossible de charger la carte Waze.")
        return

    lat, lon = _corridor_center(focus)
    iframe_url = _waze_iframe_url(lat=lat, lon=lon, zoom=13, pin=True)
    deep_link = _waze_deeplink(lat=lat, lon=lon, navigate=False)
    navigate_link = _waze_deeplink(lat=lat, lon=lon, navigate=True)

    trajet = (
        f"{origin} -> {destination}"
        if origin and destination and origin != destination
        else "Navigation"
    )
    if best_trip_name:
        st.success(f"{trajet} : Waze centre sur {best_trip_name}.")
    else:
        st.info("Waze reste centre sur le corridor actif tant qu'aucun trajet n'est recommande.")

    components.iframe(iframe_url, height=height_px)

    st.caption(
        "Waze sert au contexte de navigation. La decision prioritaire reste calculee "
        "par les KPI internes du projet."
    )

    col_open, col_go = st.columns(2)
    with col_open:
        st.link_button("Ouvrir Waze", deep_link, width="stretch")
    with col_go:
        st.link_button("Demarrer navigation", navigate_link, width="stretch")


def _navigation_panel(
    summary: pd.DataFrame,
    *,
    corridors: list[Corridor],
    route_points: list[str],
) -> tuple[str, str, RouteRecommendation | None]:
    _html(
        '<div class="section-title section-title--with-badge">'
        '<span>1. Choisir dans Waze</span>'
        '<span class="section-badge">Trajet optimal</span>'
        "</div>"
    )

    if st.session_state.get("route_origin") not in route_points:
        st.session_state.pop("route_origin", None)
    if st.session_state.get("route_destination") not in route_points:
        st.session_state.pop("route_destination", None)

    origin = st.selectbox(
        "Depart",
        route_points,
        index=0,
        key="route_origin",
    )
    destination = st.selectbox(
        "Arrivee",
        route_points,
        index=1 if len(route_points) > 1 else 0,
        key="route_destination",
    )
    st.session_state["navigation_origin"] = origin
    st.session_state["navigation_destination"] = destination

    if origin == destination:
        st.info("Choisis deux zones differentes pour calculer le meilleur trajet.")
        st.session_state.pop("selected_navigation_corridor_id", None)
        return origin, destination, None

    routes = _routes_for_waze_choice(
        summary=summary,
        corridors=corridors,
        origin=origin,
        destination=destination,
    )
    if not routes:
        st.info("Aucun corridor disponible pour ce trajet.")
        st.session_state.pop("selected_navigation_corridor_id", None)
        return origin, destination, None

    route_pair_key = f"{origin}->{destination}"
    if st.session_state.get("navigation_route_pair") != route_pair_key:
        st.session_state["navigation_route_pair"] = route_pair_key
        st.session_state.pop("selected_navigation_corridor_id", None)
        st.session_state.pop("selected_navigation_corridor_name", None)
    if st.session_state.get("waze_route_choice") is not None:
        st.session_state.pop("waze_route_choice", None)
    if st.session_state.get("waze_trip_choice") is not None:
        st.session_state.pop("waze_trip_choice", None)

    synced_id = st.session_state.get("selected_navigation_corridor_id")
    selected_route = next(
        (route for route in routes if route.corridor_id == synced_id),
        routes[0],
    )
    is_optimal = selected_route.corridor_id == routes[0].corridor_id
    st.info(
        "Trajet affiche automatiquement : "
        + (
            "optimal selon les donnees trafic."
            if is_optimal
            else "corridor synchronise depuis la carte de flux."
        )
    )
    st.session_state["selected_navigation_corridor_id"] = selected_route.corridor_id
    st.session_state["selected_navigation_corridor_name"] = selected_route.corridor_name

    if selected_route.has_live_data:
        st.success(
            (
                f"{selected_route.trip_label} : "
                f"{selected_route.avg_speed_kmh:.1f} km/h, "
                f"congestion {selected_route.congestion_index:.2f}, "
                f"flux {_format_number(selected_route.events_per_min)}/min."
            )
        )
    else:
        st.warning(f"{selected_route.trip_label} : aucune donnee trafic recente.")

    st.markdown("**Trajets proposes avec donnees trafic**")
    for route in routes:
        detail = (
            f"Congestion `{route.congestion_index:.2f}`  |  "
            f"Vitesse `{route.avg_speed_kmh:.1f} km/h`  |  "
            f"Flux `{_format_number(route.events_per_min)}/min`"
            if route.has_live_data
            else "`Aucune donnee recente`"
        )
        st.markdown(f"**{route.label}** - {route.corridor_name}  \n{detail}")

    st.caption(
        "Le trajet optimal est calcule automatiquement a chaque changement depart/arrivee. "
        "La carte de flux peut aussi synchroniser Waze quand un corridor est inspecte. "
        "Le flux correspond aux evenements simules par minute."
    )
    return origin, destination, selected_route


def _routes_for_waze_choice(
    *,
    summary: pd.DataFrame,
    corridors: list[Corridor],
    origin: str,
    destination: str,
) -> list[RouteRecommendation]:
    return route_candidates_for_trip(
        summary,
        corridors=corridors,
        origin=origin,
        destination=destination,
    )


def _route_for_corridor(
    *,
    summary: pd.DataFrame,
    corridors: list[Corridor],
    origin: str,
    destination: str,
    corridor_id: str,
) -> RouteRecommendation | None:
    routes = _routes_for_waze_choice(
        summary=summary,
        corridors=corridors,
        origin=origin,
        destination=destination,
    )
    return next((route for route in routes if route.corridor_id == corridor_id), None)


def _corridor_inspector(
    *,
    corridors: list[Corridor],
    summary: pd.DataFrame,
    resume_corridors: dict[str, dict],
    route_points: list[str],
    selected_corridor_id: str | None,
) -> str | None:
    if not corridors:
        return selected_corridor_id

    origin = st.session_state.get(
        "navigation_origin",
        route_points[0] if route_points else "",
    )
    destination = st.session_state.get(
        "navigation_destination",
        route_points[1] if len(route_points) > 1 else origin,
    )

    ids = [c.corridor_id for c in corridors]
    default_id = selected_corridor_id if selected_corridor_id in ids else ids[0]
    focus_id = st.select_slider(
        "Explorer le flux par corridor",
        options=ids,
        value=default_id,
        format_func=lambda cid: next((c.name for c in corridors if c.corridor_id == cid), cid),
        key="traffic_corridor_focus_slider",
    )

    focus = next((c for c in corridors if c.corridor_id == focus_id), None)
    if focus is not None:
        st.session_state["selected_navigation_corridor_id"] = focus_id
        st.session_state["selected_navigation_corridor_name"] = focus.name

    resume = resume_corridors.get(focus_id, {})
    route = (
        _route_for_corridor(
            summary=summary,
            corridors=corridors,
            origin=str(origin),
            destination=str(destination),
            corridor_id=focus_id,
        )
        if origin and destination and origin != destination
        else None
    )

    if focus is not None:
        has_data = bool(resume)
        congestion = float(resume.get("congestion_index", 0.0))
        speed = float(resume.get("avg_speed_kmh", 0.0))
        flow = float(resume.get("events_per_min", 0.0))
        vehicles = int(resume.get("active_vehicles", 0))
        route_text = (
            f"{route.label} pour {route.origin} -> {route.destination}"
            if route is not None
            else "Choisis deux points differents dans Navigation Waze."
        )
        metrics_text = (
            f"Flux {flow:.1f}/min | Vitesse {speed:.1f} km/h | "
            f"Congestion {congestion:.2f} | Vehicules {vehicles}"
            if has_data
            else "Aucune donnee trafic recente sur ce corridor."
        )
        _html(
            f"""
            <div class="route-summary">
                <div class="route-summary__label">Flux inspecte</div>
                <div class="route-summary__value">{_escape(focus.name)}</div>
                <div style="color:{_MUTED};font-size:.86rem;margin-top:.35rem;">
                    {_escape(metrics_text)}
                </div>
                <div style="color:{_TEXTE};font-size:.88rem;margin-top:.35rem;">
                    Suggestion Waze : {_escape(route_text)}
                </div>
            </div>
            """
        )
        st.caption("Ce corridor est synchronise automatiquement avec Waze.")

    return str(focus_id)


def _map_role_cards() -> None:
    _html(
        f"""
        <div class="map-role-grid">
            <div class="map-role" style="--role-accent: {_CYAN}">
                <div class="map-role__label">Etape 1</div>
                <div class="map-role__title">Waze : choix encadre</div>
                <div class="map-role__text">
                    Chemins proposes uniquement a partir des corridors disponibles.
                </div>
            </div>
            <div class="map-role" style="--role-accent: {_VERT}">
                <div class="map-role__label">Etape 2</div>
                <div class="map-role__title">Carte interne : flux observe</div>
                <div class="map-role__text">
                    Corridors, vitesses et vehicules recents calcules depuis PostgreSQL.
                </div>
            </div>
        </div>
        """
    )


def _focus_corridor_for_navigation(
    *,
    corridors: list[Corridor],
    selected_route: RouteRecommendation | None,
    corridor_id: str | None,
) -> Corridor | None:
    if selected_route is not None:
        focus = next((c for c in corridors if c.corridor_id == selected_route.corridor_id), None)
        if focus is not None:
            return focus

    if corridor_id is not None:
        return next((c for c in corridors if c.corridor_id == corridor_id), None)

    return corridors[0] if corridors else None


def _map_command_center(
    *,
    corridors: list[Corridor],
    corridor_id: str | None,
    points: pd.DataFrame,
    resume_corridors: dict[str, dict],
    summary: pd.DataFrame,
    statut: str,
    statut_classe: str,
    route_points: list[str],
) -> tuple[str, str, str | None]:
    _html(
        f"""
        <div class="section-title section-title--with-badge">
            <span>Centre cartographique</span>
            <span class="status-badge {statut_classe}">{_escape(statut)}</span>
        </div>
        """
    )
    _map_role_cards()

    tab_waze, tab_traffic = st.tabs(
        ["1. Waze : choisir une zone", "2. Flux : verifier la carte"]
    )
    corridors_visibles = (
        corridors
        if corridor_id is None
        else [c for c in corridors if c.corridor_id == corridor_id]
    )
    ids_visibles = {c.corridor_id for c in corridors_visibles}
    if (
        st.session_state.get("selected_navigation_corridor_id") is not None
        and st.session_state.get("selected_navigation_corridor_id") not in ids_visibles
    ):
        st.session_state.pop("selected_navigation_corridor_id", None)
        st.session_state.pop("selected_navigation_corridor_name", None)

    origin = route_points[0] if route_points else ""
    destination = route_points[1] if len(route_points) > 1 else origin
    selected_route: RouteRecommendation | None = None
    selected_corridor_id = st.session_state.get("selected_navigation_corridor_id")

    with tab_waze:
        col_navigation, col_waze = st.columns([0.9, 1.6], gap="large")
        with col_navigation:
            origin, destination, selected_route = _navigation_panel(
                summary,
                corridors=corridors_visibles,
                route_points=route_points,
            )

        focus_corridor = _focus_corridor_for_navigation(
            corridors=corridors,
            selected_route=selected_route,
            corridor_id=st.session_state.get("selected_navigation_corridor_id")
            or corridor_id,
        )
        synced_corridor_name = st.session_state.get("selected_navigation_corridor_name")

        route_label = (
            selected_route.trip_label
            if selected_route is not None and origin != destination
            else f"Corridor synchronise : {synced_corridor_name}"
            if synced_corridor_name
            else "Selectionnez un trajet pour synchroniser Waze."
        )
        with col_waze:
            _html(
                f"""
                <div class="route-summary">
                    <div class="route-summary__label">Synchronisation Waze</div>
                    <div class="route-summary__value">{_escape(route_label)}</div>
                </div>
                """
            )
            _carte_waze(
                corridor_focus=focus_corridor,
                best_trip_name=(
                    selected_route.corridor_name
                    if selected_route
                    else synced_corridor_name
                ),
                origin=origin,
                destination=destination,
                height_px=500,
            )

    selected_corridor_id = st.session_state.get("selected_navigation_corridor_id")
    with tab_traffic:
        selected_corridor_id = _corridor_inspector(
            corridors=corridors_visibles,
            summary=summary,
            resume_corridors=resume_corridors,
            route_points=route_points,
            selected_corridor_id=selected_corridor_id,
        )
        if points.empty:
            st.caption("Aucun vehicule recent. Les corridors restent visibles.")
        _carte_trafic(
            corridors_visibles,
            points,
            resume_corridors=resume_corridors,
            highlighted_corridor_id=selected_corridor_id,
            hauteur_px=650,
        )

    return origin, destination, selected_route.corridor_name if selected_route else None


def _densifier_polyline(
    points_lat_lon: list[tuple[float, float]], pas_par_segment: int = 24
) -> list[list[float]]:
    if not points_lat_lon:
        return []
    if len(points_lat_lon) == 1:
        lat, lon = points_lat_lon[0]
        return [[lon, lat]]

    out: list[list[float]] = []
    for i in range(len(points_lat_lon) - 1):
        lat1, lon1 = points_lat_lon[i]
        lat2, lon2 = points_lat_lon[i + 1]
        for s in range(pas_par_segment):
            t = s / pas_par_segment
            out.append([lon1 + t * (lon2 - lon1), lat1 + t * (lat2 - lat1)])
    lat_e, lon_e = points_lat_lon[-1]
    out.append([lon_e, lat_e])
    return out


def _polyline_vers_chemin_deck(polyline: list[tuple[float, float]]) -> list[list[float]]:
    if len(polyline) >= 22:
        return [[lon, lat] for lat, lon in polyline]
    pas = max(4, min(20, 240 // max(len(polyline), 2)))
    return _densifier_polyline(polyline, pas_par_segment=pas)


def _corridor_path_for_map(corridor: Corridor) -> list[list[float]]:
    cached = _CORRIDOR_PATH_CACHE.get(corridor.corridor_id)
    if cached is not None:
        return cached
    path = _polyline_vers_chemin_deck(corridor.polyline)
    _CORRIDOR_PATH_CACHE[corridor.corridor_id] = path
    return path


def _lignes_corridors_pour_carte(
    corridors: list[Corridor],
    resume_corridors: dict[str, dict],
    *,
    highlighted_corridor_id: str | None = None,
) -> pd.DataFrame:
    rows = []
    for corridor in corridors:
        resume = resume_corridors.get(corridor.corridor_id, {})
        highlighted = corridor.corridor_id == highlighted_corridor_id
        color = resume.get("couleur", [23, 50, 77, 190])
        if highlighted:
            color = [21, 112, 239, 240]
        rows.append(
            {
                "nom": corridor.name,
                "id_corridor": corridor.corridor_id,
                "chemin": _corridor_path_for_map(corridor),
                "couleur": color,
                "largeur": 9 if highlighted else 5,
                "info_1": corridor.name,
                "info_2": (
                    f"Flux : {resume['events_per_min']:.1f}/min"
                    if resume
                    else "Flux : aucune donnée récente"
                ),
                "info_3": (
                    f"Vitesse : {resume['avg_speed_kmh']:.1f} km/h"
                    if resume
                    else corridor.corridor_id
                ),
            }
        )
    return pd.DataFrame(rows)


def _couleur_vitesse(speed_kmh: float) -> list[int]:
    if speed_kmh < 18:
        return [193, 18, 31, 190]
    if speed_kmh < 32:
        return [184, 135, 24, 185]
    return [11, 122, 83, 180]


def _sample_points_for_map(points: pd.DataFrame, max_points: int) -> pd.DataFrame:
    max_points = max(1, int(max_points))
    if points.empty:
        return points
    if len(points) <= max_points:
        return points
    stride = max(1, len(points) // max_points)
    return points.iloc[::stride].head(max_points)


def _points_pour_carte(points: pd.DataFrame, *, max_points: int) -> pd.DataFrame:
    if points.empty:
        return pd.DataFrame()
    required = {"lon", "lat", "vehicle_id", "corridor_id", "speed_kmh"}
    if not required.issubset(points.columns):
        LOGGER.warning("Map points missing required columns: %s", sorted(required - set(points.columns)))
        return pd.DataFrame()
    pts = _sample_points_for_map(points, max_points)[
        ["lon", "lat", "vehicle_id", "corridor_id", "speed_kmh"]
    ].copy()
    pts["speed_kmh"] = pd.to_numeric(pts["speed_kmh"], errors="coerce").fillna(0.0)
    pts["lon"] = pd.to_numeric(pts["lon"], errors="coerce")
    pts["lat"] = pd.to_numeric(pts["lat"], errors="coerce")
    pts = pts.dropna(subset=["lon", "lat"])
    pts = pts[pts["lon"].between(-180, 180) & pts["lat"].between(-90, 90)]
    if pts.empty:
        return pd.DataFrame()
    pts["couleur"] = pts["speed_kmh"].map(lambda speed: _couleur_vitesse(float(speed)))
    pts["vitesse"] = pts["speed_kmh"].round(1).astype(str) + " km/h"
    pts["info_1"] = pts["vehicle_id"]
    pts["info_2"] = pts["corridor_id"]
    pts["info_3"] = "Vitesse : " + pts["vitesse"]
    return pts


def _cluster_points_for_map(points: pd.DataFrame) -> pd.DataFrame:
    if points.empty:
        return pd.DataFrame()
    required = {"lon", "lat", "speed_kmh"}
    if not required.issubset(points.columns):
        LOGGER.warning("Cluster points missing required columns: %s", sorted(required - set(points.columns)))
        return pd.DataFrame()
    pts = points[["lon", "lat", "speed_kmh"]].copy()
    pts["lon"] = pd.to_numeric(pts["lon"], errors="coerce")
    pts["lat"] = pd.to_numeric(pts["lat"], errors="coerce")
    pts["speed_kmh"] = pd.to_numeric(pts["speed_kmh"], errors="coerce").fillna(0.0)
    pts = pts.dropna(subset=["lon", "lat"])
    pts = pts[pts["lon"].between(-180, 180) & pts["lat"].between(-90, 90)]
    pts["pressure"] = (45.0 - pts["speed_kmh"]).clip(lower=1.0, upper=45.0)
    return pts


def _carte_trafic(
    corridors_afficher: list[Corridor],
    points: pd.DataFrame,
    *,
    resume_corridors: dict[str, dict],
    highlighted_corridor_id: str | None = None,
    hauteur_px: int = 720,
) -> None:
    if not corridors_afficher:
        st.warning("Aucun corridor à afficher.")
        return

    couches: list[pdk.Layer] = [
        pdk.Layer(
            "PathLayer",
            data=_lignes_corridors_pour_carte(
                corridors_afficher,
                resume_corridors,
                highlighted_corridor_id=highlighted_corridor_id,
            ).to_dict("records"),
            get_path="chemin",
            get_color="couleur",
            get_width="largeur",
            width_units="meters",
            width_min_pixels=3,
            width_max_pixels=13,
            pickable=True,
            joint_rounded=True,
            cap_rounded=True,
        )
    ]

    clustered_mode = len(points) > _MAP_CLUSTER_THRESHOLD
    if clustered_mode:
        donnees_cluster = _cluster_points_for_map(points)
        if not donnees_cluster.empty:
            couches.append(
                pdk.Layer(
                    "GridLayer",
                    data=donnees_cluster,
                    get_position=["lon", "lat"],
                    get_color_weight="pressure",
                    get_elevation_weight="pressure",
                    cell_size=85,
                    color_range=[
                        [232, 245, 233, 70],
                        [171, 220, 191, 95],
                        [91, 181, 143, 125],
                        [255, 193, 7, 145],
                        [239, 108, 0, 165],
                        [193, 18, 31, 190],
                    ],
                    elevation_scale=0,
                    extruded=False,
                    opacity=0.42,
                    pickable=False,
                )
            )

    max_points = (
        _MAP_MAX_SELECTED_CORRIDOR_POINTS
        if len(corridors_afficher) == 1
        else _MAP_MAX_SCATTER_POINTS
    )
    donnees_points = _points_pour_carte(points, max_points=max_points)
    if not donnees_points.empty:
        couches.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=donnees_points,
                get_position=["lon", "lat"],
                get_fill_color="couleur",
                stroked=True,
                get_line_color=[255, 255, 255, 220],
                line_width_min_pixels=1,
                filled=True,
                get_radius=22 if clustered_mode else 25,
                radius_units="meters",
                radius_min_pixels=2 if clustered_mode else 3,
                radius_max_pixels=8 if clustered_mode else 11,
                pickable=not clustered_mode,
            )
        )

    st.pydeck_chart(
        pdk.Deck(
            layers=couches,
            initial_view_state=pdk.ViewState(
                latitude=34.02, longitude=-6.84, zoom=11.35, pitch=0, bearing=0
            ),
            map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
            tooltip={
                "html": "<b>{info_1}</b><br/>{info_2}<br/>{info_3}",
                "style": {
                    "backgroundColor": "#17324D",
                    "color": "white",
                    "fontFamily": "Inter, Arial, sans-serif",
                },
            },
        ),
        width="stretch",
        height=hauteur_px,
        key="traffic-supervision-map",
    )


def _corridor_free_flow(corridor_id: str | None) -> float:
    corridors = rabat_corridors()
    if corridor_id is None:
        return float(sum(c.free_flow_speed_kmh for c in corridors) / max(1, len(corridors)))
    for c in corridors:
        if c.corridor_id == corridor_id:
            return float(c.free_flow_speed_kmh)
    return 45.0


def _chart_style(chart: alt.Chart) -> alt.Chart:
    return chart.configure_axis(
        labelColor=_MUTED,
        titleColor=_TEXTE,
        gridColor="#E6EDF5",
        domainColor="#D8E0EA",
        labelFontSize=11,
        titleFontSize=12,
        titleFontWeight=700,
        labelPadding=6,
    ).configure_view(strokeWidth=0).configure_legend(
        labelColor=_TEXTE,
        titleColor=_MUTED,
        labelFontSize=11,
        titleFontSize=11,
        orient="bottom",
    )


def _bar_color_for_level(level: object) -> str:
    value = str(level).upper()
    if value == "ELEVE":
        return _ROUGE
    if value == "MOYEN":
        return _OR
    return _VERT


def _graphique_vitesse(rollup: pd.DataFrame) -> alt.Chart:
    base = alt.Chart(rollup).encode(
        x=alt.X("minute:T", title="Heure UTC"),
        y=alt.Y("avg_speed_kmh:Q", title="Vitesse moyenne (km/h)"),
        tooltip=[
            alt.Tooltip("minute:T", title="Minute"),
            alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
            alt.Tooltip("active_vehicles:Q", title="Véhicules actifs"),
        ],
    )
    area = base.mark_area(color=_VERT, opacity=0.13, interpolate="monotone")
    line = base.mark_line(color=_VERT, strokeWidth=3, interpolate="monotone")
    points = base.mark_circle(color=_VERT, opacity=0.72, size=42)
    return _chart_style((area + line + points).properties(height=220))


def _graphique_congestion(rollup: pd.DataFrame) -> alt.Chart:
    base = alt.Chart(rollup).encode(
        x=alt.X("minute:T", title="Heure UTC"),
        y=alt.Y(
            "congestion_index:Q",
            title="Indice de congestion",
            scale=alt.Scale(domain=[0, 1]),
        ),
        tooltip=[
            alt.Tooltip("minute:T", title="Minute"),
            alt.Tooltip("congestion_index:Q", title="Indice", format=".2f"),
            alt.Tooltip("congestion_level:N", title="Niveau"),
        ],
    )
    aire = base.mark_area(color=_ROUGE, opacity=0.14, interpolate="monotone")
    ligne = base.mark_line(color=_ROUGE, strokeWidth=3, interpolate="monotone")
    points = base.mark_circle(color=_ROUGE, opacity=0.72, size=42)
    seuil = (
        alt.Chart(pd.DataFrame({"y": [0.5]}))
        .mark_rule(color=_OR, strokeDash=[6, 4])
        .encode(y="y:Q")
    )
    return _chart_style((aire + ligne + points + seuil).properties(height=220))


def _graphique_volume(rollup: pd.DataFrame) -> alt.Chart:
    df = rollup.copy()
    df["events_per_min"] = pd.to_numeric(
        df["events_per_min"] if "events_per_min" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["event_count"] = pd.to_numeric(
        df["event_count"] if "event_count" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["active_vehicles"] = pd.to_numeric(
        df["active_vehicles"] if "active_vehicles" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["events_per_min_display"] = df["events_per_min"].where(
        df["events_per_min"] > 0,
        df[["event_count", "active_vehicles"]].max(axis=1),
    )
    max_y = max(1.0, float(df["events_per_min_display"].max()) * 1.10)
    chart = (
        alt.Chart(df)
        .mark_bar(
            color=_CYAN,
            opacity=1.0,
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5,
            size=38,
        )
        .encode(
            x=alt.X("minute:T", title="Heure UTC"),
            y=alt.Y(
                "events_per_min_display:Q",
                title="Événements / min",
                scale=alt.Scale(domain=[0, max_y]),
            ),
            tooltip=[
                alt.Tooltip("minute:T", title="Minute"),
                alt.Tooltip("events_per_min:Q", title="Événements", format=".0f"),
                alt.Tooltip("active_vehicles:Q", title="Véhicules actifs"),
            ],
        )
        .properties(height=220)
    )
    return _chart_style(chart)


def _graphique_flux_corridors(summary: pd.DataFrame) -> alt.Chart:
    df = _summary_analytics(summary)
    df["events_per_min"] = pd.to_numeric(
        df["events_per_min"] if "events_per_min" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["event_count"] = pd.to_numeric(
        df["event_count"] if "event_count" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["active_vehicles"] = pd.to_numeric(
        df["active_vehicles"] if "active_vehicles" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["events_per_min_display"] = df["events_per_min"].where(
        df["events_per_min"] > 0,
        df[["event_count", "active_vehicles"]].max(axis=1),
    )
    df["bar_color"] = df["congestion_level"].map(_bar_color_for_level)
    max_x = max(1.0, float(df["events_per_min_display"].max()) * 1.08)
    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=6, opacity=1.0, size=30)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X(
                "events_per_min_display:Q",
                title="Flux observé (événements/min)",
                scale=alt.Scale(domain=[0, max_x]),
            ),
            color=alt.Color("bar_color:N", scale=None, legend=None),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("events_per_min:Q", title="Flux/min", format=".1f"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
                alt.Tooltip("active_vehicles:Q", title="Véhicules actifs"),
                alt.Tooltip("congestion_index:Q", title="Indice", format=".2f"),
            ],
        )
        .properties(height=230)
    )
    return _chart_style(bars.properties(height=230))


def _graphique_vitesse_corridors(summary: pd.DataFrame) -> alt.Chart:
    df = _summary_analytics(summary)
    df["avg_speed_kmh"] = pd.to_numeric(
        df["avg_speed_kmh"] if "avg_speed_kmh" in df.columns else pd.Series(0.0, index=df.index),
        errors="coerce",
    ).fillna(0.0)
    df["bar_color"] = df["congestion_level"].map(_bar_color_for_level)
    max_x = max(60.0, float(df["avg_speed_kmh"].max()) * 1.12)
    barres = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=6, opacity=1.0, size=30)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X(
                "avg_speed_kmh:Q",
                title="Vitesse moyenne (km/h)",
                scale=alt.Scale(domain=[0, max_x]),
            ),
            color=alt.Color("bar_color:N", scale=None, legend=None),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
                alt.Tooltip("free_flow_speed_kmh:Q", title="Référence libre", format=".0f"),
                alt.Tooltip("congestion_level:N", title="Niveau"),
            ],
        )
        .properties(height=230)
    )
    return _chart_style(barres)


def _summary_analytics(summary: pd.DataFrame) -> pd.DataFrame:
    if summary.empty:
        return pd.DataFrame()
    df = summary.copy()
    if "nom" not in df.columns:
        if "corridor_name" in df.columns:
            df["nom"] = df["corridor_name"].astype(str)
        elif "corridor_id" in df.columns:
            df["nom"] = df["corridor_id"].astype(str)
        else:
            df["nom"] = "Corridor"
    for col in [
        "avg_speed_kmh",
        "free_flow_speed_kmh",
        "events_per_min",
        "active_vehicles",
        "congestion_index",
    ]:
        source = df[col] if col in df.columns else pd.Series(0.0, index=df.index)
        df[col] = pd.to_numeric(source, errors="coerce").fillna(0.0)
    if "congestion_level" not in df.columns:
        df["congestion_level"] = df["congestion_index"].map(
            lambda ci: "ELEVE" if ci >= 0.5 else "MOYEN" if ci >= 0.25 else "FAIBLE"
        )
    max_flow = max(1.0, float(df["events_per_min"].max()))
    max_vehicles = max(1.0, float(df["active_vehicles"].max()))
    no_signal = (df["events_per_min"] <= 0) & (df["active_vehicles"] <= 0)
    df["speed_gap_kmh"] = (df["free_flow_speed_kmh"] - df["avg_speed_kmh"]).clip(lower=0.0)
    df.loc[no_signal, "speed_gap_kmh"] = 0.0
    df["flow_index"] = (df["events_per_min"] / max_flow).clip(0.0, 1.0)
    df["vehicle_index"] = (df["active_vehicles"] / max_vehicles).clip(0.0, 1.0)
    df["risk_score"] = (
        df["congestion_index"] * 0.55
        + df["flow_index"] * 0.25
        + df["vehicle_index"] * 0.20
    ).clip(0.0, 1.0)
    df["risk_pct"] = df["risk_score"] * 100.0
    return df.sort_values("risk_score", ascending=False)


def _prepare_rollup_for_charts(rollup: pd.DataFrame, *, free_flow: float) -> pd.DataFrame:
    if rollup.empty or "minute" not in rollup.columns:
        return pd.DataFrame()

    df = rollup.copy()
    df["minute"] = pd.to_datetime(df["minute"], utc=True, errors="coerce")
    df = df.dropna(subset=["minute"]).sort_values("minute")
    if df.empty:
        return pd.DataFrame()

    for column in ("avg_speed_kmh", "active_vehicles", "event_count", "events_per_min"):
        if column not in df.columns:
            df[column] = 0.0
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0.0)

    if (df["events_per_min"] <= 0).all() and "event_count" in df.columns:
        df["events_per_min"] = df["event_count"].astype(float)

    if "congestion_index" not in df.columns:
        df["congestion_index"] = df["avg_speed_kmh"].map(
            lambda speed: congestion_index(float(speed), float(free_flow))
        )
    else:
        df["congestion_index"] = (
            pd.to_numeric(df["congestion_index"], errors="coerce")
            .fillna(0.0)
            .clip(lower=0.0, upper=1.0)
        )

    if "congestion_level" not in df.columns:
        df["congestion_level"] = df["congestion_index"].map(congestion_label)

    df["active_vehicles"] = df["active_vehicles"].round().astype(int)
    return df


def _graphique_risque_corridors(summary: pd.DataFrame) -> alt.Chart:
    df = _summary_analytics(summary)
    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=5, opacity=0.92)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X("risk_pct:Q", title="Score de risque (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "congestion_level:N",
                title="Niveau",
                scale=alt.Scale(
                    domain=["FAIBLE", "MOYEN", "ELEVE"],
                    range=[_VERT, _OR, _ROUGE],
                ),
            ),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("risk_pct:Q", title="Risque", format=".0f"),
                alt.Tooltip("congestion_index:Q", title="Congestion", format=".2f"),
                alt.Tooltip("events_per_min:Q", title="Flux/min", format=".1f"),
                alt.Tooltip("active_vehicles:Q", title="Vehicules"),
            ],
        )
        .properties(height=260)
    )
    return _chart_style(chart)


def _graphique_matrice_flux_congestion(summary: pd.DataFrame) -> alt.Chart:
    df = _summary_analytics(summary)
    base = (
        alt.Chart(df)
        .mark_circle(opacity=0.88, stroke="#FFFFFF", strokeWidth=1.8)
        .encode(
            x=alt.X("events_per_min:Q", title="Flux observe (evenements/min)"),
            y=alt.Y(
                "congestion_index:Q",
                title="Indice de congestion",
                scale=alt.Scale(domain=[0, 1]),
            ),
            size=alt.Size(
                "active_vehicles:Q",
                title="Vehicules actifs",
                scale=alt.Scale(range=[140, 1200]),
            ),
            color=alt.Color(
                "congestion_level:N",
                title="Niveau",
                scale=alt.Scale(
                    domain=["FAIBLE", "MOYEN", "ELEVE"],
                    range=[_VERT, _OR, _ROUGE],
                ),
            ),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("events_per_min:Q", title="Flux/min", format=".1f"),
                alt.Tooltip("congestion_index:Q", title="Congestion", format=".2f"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
                alt.Tooltip("active_vehicles:Q", title="Vehicules"),
            ],
        )
    )
    seuil = (
        alt.Chart(pd.DataFrame({"y": [0.5]}))
        .mark_rule(color=_OR, strokeDash=[6, 4])
        .encode(y="y:Q")
    )
    return _chart_style((base + seuil).properties(height=260))


def _graphique_ecart_vitesse(summary: pd.DataFrame) -> alt.Chart:
    df = _summary_analytics(summary)
    df["speed_gap_display"] = df["speed_gap_kmh"].where(
        df["speed_gap_kmh"] > 0,
        (df["active_vehicles"] > 0).astype(float) * 0.5,
    )
    df["bar_color"] = df["congestion_level"].map(_bar_color_for_level)
    max_x = max(18.0, float(df["speed_gap_display"].max()) * 1.18)
    barres = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=6, opacity=1.0, size=30)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X(
                "speed_gap_display:Q",
                title="Perte vs vitesse libre (km/h)",
                scale=alt.Scale(domain=[0, max_x]),
            ),
            color=alt.Color("bar_color:N", scale=None, legend=None),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("speed_gap_kmh:Q", title="Perte", format=".1f"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse observee", format=".1f"),
                alt.Tooltip("free_flow_speed_kmh:Q", title="Reference libre", format=".0f"),
            ],
        )
        .properties(height=240)
    )
    return _chart_style(barres)


def _graphique_distribution_congestion(summary: pd.DataFrame) -> alt.Chart:
    if summary.empty:
        return alt.Chart(pd.DataFrame())
    df = summary.groupby("congestion_level", as_index=False).agg(corridors=("corridor_id", "count"))
    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=54, outerRadius=94, stroke="#FFFFFF", strokeWidth=2)
        .encode(
            theta=alt.Theta("corridors:Q", title="Corridors"),
            color=alt.Color(
                "congestion_level:N",
                title="Congestion",
                scale=alt.Scale(
                    domain=["FAIBLE", "MOYEN", "ELEVE"],
                    range=[_VERT, _OR, _ROUGE],
                ),
            ),
            tooltip=[
                alt.Tooltip("congestion_level:N", title="Niveau"),
                alt.Tooltip("corridors:Q", title="Corridors"),
            ],
        )
        .properties(height=240)
    )
    return _chart_style(chart)


def _rollup_analytics(rollup: pd.DataFrame) -> pd.DataFrame:
    if rollup.empty:
        return pd.DataFrame()
    df = rollup.copy()
    df["events_per_min"] = pd.to_numeric(df.get("events_per_min", 0.0), errors="coerce").fillna(0.0)
    df["congestion_index"] = pd.to_numeric(df.get("congestion_index", 0.0), errors="coerce").fillna(0.0)
    max_flow = max(1.0, float(df["events_per_min"].max()))
    df["volume_index"] = (df["events_per_min"] / max_flow).clip(0.0, 1.0)
    df["pressure_index"] = (df["congestion_index"] * 0.70 + df["volume_index"] * 0.30).clip(0.0, 1.0)
    return df


def _graphique_indice_operationnel(rollup: pd.DataFrame) -> alt.Chart:
    df = _rollup_analytics(rollup)
    base = alt.Chart(df).encode(
        x=alt.X("minute:T", title="Heure UTC"),
        y=alt.Y(
            "pressure_index:Q",
            title="Indice opérationnel",
            scale=alt.Scale(domain=[0, 1]),
        ),
        tooltip=[
            alt.Tooltip("minute:T", title="Minute"),
            alt.Tooltip("pressure_index:Q", title="Indice", format=".2f"),
            alt.Tooltip("congestion_index:Q", title="Congestion", format=".2f"),
            alt.Tooltip("events_per_min:Q", title="Flux/min", format=".1f"),
        ],
    )
    area = base.mark_area(color=_CYAN, opacity=0.14, interpolate="monotone")
    line = base.mark_line(color=_CYAN, strokeWidth=3, interpolate="monotone")
    points = base.mark_circle(color=_CYAN, opacity=0.72, size=42)
    return _chart_style((area + line + points).properties(height=240))


def _render_executive_widget(
    *,
    controls: DashboardControls,
    advice: TrafficAdvice,
    status: str,
    live: LiveMetrics,
    latest_timestamp: datetime | None,
    summary: pd.DataFrame,
    rollup: pd.DataFrame,
    recent: pd.DataFrame,
    free_flow: float,
    total_vehicles: int,
    vehicle_progress: float,
    accent_status: str,
    etat_flux: str,
    age_flux: float | None,
) -> None:
    _section_header(
        "Tableau de bord opérationnel",
        "Les indicateurs essentiels sont regroupés pour décider vite, sans parcourir tout le rapport.",
        eyebrow="Vue exécutive",
        badge="Temps réel",
    )

    cards: list[str] = []
    if _data_enabled(controls, "Congestion"):
        cards.extend(
            [
                _kpi_card(
                    "État réseau",
                    status,
                    f"niveau calculé : {live.congestion_level}",
                    accent=accent_status,
                ),
                _kpi_card(
                    "Indice de congestion",
                    f"{live.congestion_index:.2f}",
                    "échelle opérationnelle 0 à 1",
                    accent=_accent_congestion(live.congestion_index),
                ),
            ]
        )
    if _data_enabled(controls, "Positions"):
        cards.append(
            _kpi_card(
                "Véhicules détectés",
                f"{live.active_vehicles}",
                "véhicules actifs en temps réel",
                accent=_CYAN,
            )
        )
    if _data_enabled(controls, "Vitesses"):
        cards.append(
            _kpi_card(
                "Vitesse moyenne",
                f"{live.avg_speed_kmh:.1f} km/h",
                f"référence libre : {free_flow:.0f} km/h",
                accent=_VERT,
            )
        )
    if _data_enabled(controls, "Volumes"):
        cards.append(
            _kpi_card(
                "Flux observé",
                f"{live.events_per_min:.1f}/min",
                "événements reçus",
                accent=_OR,
            )
        )

    if cards:
        _kpi_grid(cards)
    else:
        _empty_state(
            "Aucun KPI visible",
            "Active au moins un type de données dans la sidebar pour afficher les indicateurs.",
        )

    _alert_center(
        advice=advice,
        live=live,
        summary=summary,
        etat_flux=etat_flux,
        age_flux=age_flux,
    )

    _section_header(
        "Priorités et détails",
        "Les cartes ouvrent directement le détail du corridor à suivre.",
        eyebrow="Action rapide",
        badge="Cliquable",
    )
    with st.container(border=True):
        _priority_cards(summary)
        _corridor_detail_panel(controls=controls, summary=summary, recent=recent)

    _export_actions(
        controls=controls,
        advice=advice,
        live=live,
        latest_timestamp=latest_timestamp,
        summary=summary,
        rollup=rollup,
        recent=recent,
    )


def _render_map_widget(
    *,
    controls: DashboardControls,
    corridors: list[Corridor],
    points: pd.DataFrame,
    resume_corridors: dict[str, dict],
    summary: pd.DataFrame,
    status: str,
    status_class: str,
) -> tuple[str, str, str | None]:
    _section_header(
        "Navigation et carte de flux",
        "Waze donne le contexte de trajet, la carte interne vérifie la pression réelle des corridors.",
        eyebrow="Centre cartographique",
        badge="Interactif",
    )

    map_points = points

    with st.container(border=True):
        return _map_command_center(
            corridors=corridors,
            corridor_id=controls.corridor_id,
            points=map_points,
            resume_corridors=resume_corridors,
            summary=summary,
            statut=status,
            statut_classe=status_class,
            route_points=_route_points(),
        )


def _render_assistant_widget(
    *,
    advice: TrafficAdvice,
    status: str,
    live: LiveMetrics,
    summary: pd.DataFrame,
    total_vehicles: int,
    origin: str,
    destination: str,
    best_trip_name: str | None,
) -> None:
    _section_header(
        "Assistant décisionnel",
        "Synthèse automatique des signaux pour clarifier l'action à mener.",
        eyebrow="Expérience utilisateur",
        badge=advice.risk_level,
    )
    _advisor_panel(advice)
    _pilot_strip(
        advice=advice,
        network_status=status,
        origin=origin,
        destination=destination,
        best_trip_name=best_trip_name,
    )
    _traffic_chat_dock(
        advice=advice,
        live=live,
        summary=summary,
        total_vehicles=total_vehicles,
    )


def _render_analysis_widget(
    *,
    controls: DashboardControls,
    summary: pd.DataFrame,
    rollup: pd.DataFrame,
) -> None:
    _section_header(
        "Analyse avancée",
        "Scores, tendances et comparaisons pour expliquer la recommandation opérationnelle.",
        eyebrow="Data visualization",
        badge="Vue décisionnelle",
    )

    col_risque, col_matrice = st.columns([1.05, 1.2], gap="large")
    with col_risque:
        with st.container(border=True):
            _html('<div class="section-title">Score de risque par corridor</div>')
            if summary.empty:
                _empty_state(
                    "Aucun corridor à scorer",
                    "Les scores apparaîtront dès que des données récentes seront disponibles.",
                )
            else:
                st.altair_chart(_graphique_risque_corridors(summary), width="stretch")

    with col_matrice:
        with st.container(border=True):
            _html('<div class="section-title">Matrice flux / congestion</div>')
            if summary.empty:
                _empty_state(
                    "Matrice indisponible",
                    "La comparaison flux/congestion nécessite au moins un corridor alimenté.",
                )
            else:
                st.altair_chart(_graphique_matrice_flux_congestion(summary), width="stretch")

    col_ecart, col_distribution, col_indice = st.columns([1.1, 0.8, 1.15], gap="large")
    with col_ecart:
        with st.container(border=True):
            _html('<div class="section-title">Perte de vitesse</div>')
            if summary.empty:
                _empty_state(
                    "Aucune vitesse récente",
                    "La perte de vitesse sera calculée par rapport à la vitesse libre des corridors.",
                )
            else:
                st.altair_chart(_graphique_ecart_vitesse(summary), width="stretch")

    with col_distribution:
        with st.container(border=True):
            _html('<div class="section-title">Répartition congestion</div>')
            if summary.empty:
                _empty_state(
                    "Aucun niveau à afficher",
                    "La répartition apparaîtra quand les corridors auront un niveau de congestion.",
                )
            else:
                st.altair_chart(_graphique_distribution_congestion(summary), width="stretch")

    with col_indice:
        with st.container(border=True):
            _html('<div class="section-title">Indice opérationnel</div>')
            if rollup.empty:
                _empty_state(
                    "Aucune tendance disponible",
                    "L'indice opérationnel se construit avec les agrégats minute.",
                )
            else:
                st.altair_chart(_graphique_indice_operationnel(rollup), width="stretch")


def _render_trends_widget(*, controls: DashboardControls, rollup: pd.DataFrame, summary: pd.DataFrame) -> None:
    _section_header(
        "Tendances opérationnelles",
        "Lecture temporelle et comparaison par corridor pour détecter les bascules.",
        eyebrow="Monitoring",
        badge=controls.fenetre,
    )

    panels = [
        ("Vitesse en direct", "Aucune série temporelle", _graphique_vitesse, rollup),
        ("Congestion", "Aucune congestion temporelle", _graphique_congestion, rollup),
        ("Volume", "Aucun volume récent", _graphique_volume, rollup),
    ]

    if not panels:
        _empty_state(
            "Aucune tendance visible",
            "Active Vitesses, Congestion ou Volumes pour afficher les courbes temporelles.",
        )
    else:
        cols = st.columns(len(panels), gap="large")
        for col, (title, empty_title, chart_func, data) in zip(cols, panels):
            with col:
                with st.container(border=True):
                    _html(f'<div class="section-title">{_escape(title)}</div>')
                    if data.empty:
                        _empty_state(
                            empty_title,
                            "Sélectionne une période alimentée ou relance le simulateur.",
                        )
                    else:
                        st.altair_chart(chart_func(data), width="stretch")

    col_flux, col_vitesse = st.columns(2, gap="large")
    with col_flux:
        with st.container(border=True):
            _html('<div class="section-title">Flux par corridor</div>')
            if summary.empty:
                _empty_state(
                    "Aucun flux par corridor",
                    "Les flux apparaîtront dès que les véhicules simulés publieront des événements.",
                )
            else:
                st.altair_chart(_graphique_flux_corridors(summary), width="stretch")

    with col_vitesse:
        with st.container(border=True):
            _html('<div class="section-title">Vitesse par corridor</div>')
            if summary.empty:
                _empty_state(
                    "Aucune vitesse par corridor",
                    "Les vitesses seront comparées à la référence libre dès réception des données.",
                )
            else:
                st.altair_chart(_graphique_vitesse_corridors(summary), width="stretch")


def _render_journal_widget(*, controls: DashboardControls, recent: pd.DataFrame) -> None:
    if not _data_enabled(controls, "Journal"):
        return

    _section_header(
        "Journal opérationnel",
        "Derniers événements filtrés pour audit, contrôle et export.",
        eyebrow="Traçabilité",
        badge="Evenements",
    )
    with st.container(border=True):
        _html('<div class="section-title">Journal opérationnel des événements récents</div>')
        if recent.empty:
            _empty_state(
                "Journal vide",
                "Les derniers événements véhicules s'afficheront ici en ordre chronologique inverse.",
            )
        else:
            affichage = recent.sort_values("timestamp", ascending=False).rename(
                columns={
                    "timestamp": "horodatage",
                    "vehicle_id": "id_vehicule",
                    "corridor_id": "id_corridor",
                    "lat": "latitude",
                    "lon": "longitude",
                    "speed_kmh": "vitesse_kmh",
                }
            )
            st.dataframe(
                affichage,
                width="stretch",
                hide_index=True,
                height=320,
            )


def _afficher_erreur_base(exc: SQLAlchemyError) -> None:
    st.error(
        "Connexion PostgreSQL indisponible. Vérifiez PostgreSQL, DATABASE_URL "
        "et la table traffic_events."
    )
    with st.expander("Détail technique"):
        st.code(str(exc), language="text")


def main() -> None:
    st.set_page_config(
        page_title="MOURCHID",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "About": "MOURCHID - supervision opérationnelle du trafic urbain.",
        },
    )

    try:
        settings = get_settings()
        setup_logging(settings.log_level)
        engine = get_engine(settings.database_url)
    except Exception as exc:
        _injecter_style()
        LOGGER.exception("Application configuration failed")
        st.error("Configuration invalide. Verifiez le fichier .env et DATABASE_URL.")
        with st.expander("Detail technique"):
            st.code(str(exc), language="text")
        st.stop()

    _injecter_style()

    if os.getenv("TRAFFIC_DEMO_EPHEMERAL") == "1":
        st.info(
            "Démo autonome : les positions sont simulées. L’historique couvre les "
            "10 dernières minutes et est effacé au redémarrage de l’hébergement. "
            "Chaque instance de démonstration dispose de ses propres données."
        )

    corridors = rabat_corridors()
    controls = _render_sidebar(corridors=corridors, settings=settings)
    # Option to force light theme (ignore user toggle)
    if os.getenv("FORCE_LIGHT_THEME", "").lower() in ("1", "true", "yes", "y"):
        controls = replace(controls, dark_mode=False)
    _inject_theme(dark_mode=controls.dark_mode)

    if controls.auto_refresh:
        st_autorefresh(interval=controls.refresh_ms, key="traffic_refresh")

    if not controls.visible_widgets:
        _empty_state(
            "Aucun widget sélectionné",
            "Active au moins un widget dans la sidebar pour composer la vue de supervision.",
        )
        st.stop()

    libelle_corridor = _libelle_corridor(controls.selection_corridor, corridors)
    free_flow = _corridor_free_flow(controls.corridor_id)
    reference_time = _date_reference(controls.selected_date)

    load_params = {
        "engine": engine,
        "city": controls.city,
        "corridor_id": controls.corridor_id,
        "live_window": int(controls.live_window),
        "since_minutes": controls.since_minutes,
        "free_flow_speed_kmh": free_flow,
        "reference_time": reference_time,
    }
    loading_slot = st.empty()
    try:
        if controls.auto_refresh:
            dashboard_data = load_dashboard_data(**load_params)
        else:
            with loading_slot.container():
                _loading_state(
                    "Chargement des indicateurs trafic",
                    "Lecture PostgreSQL, agrégats minute, positions et synthèse corridor.",
                )
            with st.spinner("Chargement des indicateurs trafic..."):
                dashboard_data = load_dashboard_data(
                    **load_params,
                )
            loading_slot.empty()
    except SQLAlchemyError as exc:
        loading_slot.empty()
        LOGGER.exception("Dashboard data load failed")
        _afficher_erreur_base(exc)
        st.stop()
    except Exception as exc:
        loading_slot.empty()
        LOGGER.exception("Unexpected dashboard data load failure")
        st.error("Erreur inattendue pendant le chargement des donnees.")
        with st.expander("Detail technique"):
            st.code(str(exc), language="text")
        st.stop()

    latest_timestamp = dashboard_data.latest_timestamp
    live = dashboard_data.live
    rollup = _prepare_rollup_for_charts(dashboard_data.rollup, free_flow=free_flow)
    if rollup.empty:
        rollup = _zero_rollup_now()
    points = dashboard_data.points
    recent = dashboard_data.recent
    summary_corridors = dashboard_data.summary
    if summary_corridors.empty:
        summary_corridors = _zero_summary_for_corridors(corridors)
    mode_historique = dashboard_data.historical_mode

    summary_corridors = _enrichir_resume_corridors(summary_corridors, corridors)
    resume_corridors = _resume_par_corridor(summary_corridors)
    summary_affichage = (
        summary_corridors
        if controls.corridor_id is None or summary_corridors.empty
        else summary_corridors[summary_corridors["corridor_id"] == controls.corridor_id]
    )
    live = _live_with_operational_congestion(live, summary_affichage)
    advice = build_traffic_advice(
        live=live,
        summary=summary_affichage,
        rollup=rollup,
        total_vehicles=int(settings.simulator_vehicle_count),
    )

    statut, statut_classe, accent_statut = _niveau_operationnel(live.congestion_index)
    etat_flux, accent_flux, message_flux, age_flux = _etat_direct(latest_timestamp)
    total_vehicles = max(1, int(settings.simulator_vehicle_count))
    vehicle_progress = _pct(live.active_vehicles, total_vehicles)

    _content_header(
        city=controls.city,
        corridor=libelle_corridor,
        periode=controls.fenetre,
        active_section=controls.active_section,
        state=etat_flux,
        latest_timestamp=latest_timestamp,
        auto_refresh=controls.auto_refresh,
    )

    _hero(
        city=controls.city,
        corridor=libelle_corridor,
        periode=controls.fenetre,
        status=statut,
        advice=advice,
        live=live,
        latest_timestamp=latest_timestamp,
        accent=accent_statut,
    )

    _render_main_simulation_launcher(live)

    _live_strip(
        etat=etat_flux,
        message=message_flux,
        age=age_flux,
        latest_timestamp=latest_timestamp,
        accent=accent_flux,
        refresh_ms=controls.refresh_ms,
        auto_refresh=controls.auto_refresh,
    )

    if mode_historique and latest_timestamp is not None:
        st.warning(
            "Mode historique automatique : le dashboard affiche le dernier paquet "
            "disponible parce que la fenêtre directe est vide."
        )

    _ops_summary(
        advice=advice,
        status=statut,
        live=live,
        latest_timestamp=latest_timestamp,
        refresh_ms=controls.refresh_ms,
        auto_refresh=controls.auto_refresh,
    )

    if latest_timestamp is None and summary_corridors.empty:
        _empty_state(
            "Aucune donnée exploitable",
            "Lance le simulateur ou vérifie PostgreSQL pour alimenter les KPI, cartes et graphiques.",
        )

    route_points = _route_points()
    origin = st.session_state.get("navigation_origin", route_points[0] if route_points else "")
    destination = st.session_state.get(
        "navigation_destination",
        route_points[1] if len(route_points) > 1 else origin,
    )
    best_trip_name = st.session_state.get("selected_navigation_corridor_name")

    widgets_to_render = _widgets_for_active_route(controls)
    if not widgets_to_render:
        _empty_state(
            "Section masquée",
            "Cette section est désactivée dans les widgets affichés. Active-la dans Personnalisation.",
        )
        st.stop()

    if "Vue exécutive" not in widgets_to_render:
        _export_actions(
            controls=controls,
            advice=advice,
            live=live,
            latest_timestamp=latest_timestamp,
            summary=summary_affichage,
            rollup=rollup,
            recent=recent,
        )

    for widget in widgets_to_render:
        if widget == "Vue exécutive":
            _render_executive_widget(
                controls=controls,
                advice=advice,
                status=statut,
                live=live,
                latest_timestamp=latest_timestamp,
                summary=summary_affichage,
                rollup=rollup,
                recent=recent,
                free_flow=free_flow,
                total_vehicles=total_vehicles,
                vehicle_progress=vehicle_progress,
                accent_status=accent_statut,
                etat_flux=etat_flux,
                age_flux=age_flux,
            )
        elif widget == "Carte et navigation":
            origin, destination, best_trip_name = _render_map_widget(
                controls=controls,
                corridors=corridors,
                points=points,
                resume_corridors=resume_corridors,
                summary=summary_affichage,
                status=statut,
                status_class=statut_classe,
            )
        elif widget == "Assistant décisionnel":
            _render_assistant_widget(
                advice=advice,
                status=statut,
                live=live,
                summary=summary_affichage,
                total_vehicles=total_vehicles,
                origin=str(origin),
                destination=str(destination),
                best_trip_name=best_trip_name,
            )
        elif widget == "Analyse avancée":
            _render_analysis_widget(
                controls=controls,
                summary=summary_affichage,
                rollup=rollup,
            )
        elif widget == "Tendances":
            _render_trends_widget(
                controls=controls,
                rollup=rollup,
                summary=summary_affichage,
            )
        elif widget == "Journal":
            _render_journal_widget(controls=controls, recent=recent)


if __name__ == "__main__":
    main()
