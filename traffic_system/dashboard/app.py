from __future__ import annotations

import html
import logging
import sys
import textwrap
from datetime import datetime, timezone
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
from traffic_system.database.db import get_engine
from traffic_system.integrations.waze import BoundingBox, autocomplete_places
from traffic_system.logging_config import setup_logging
from traffic_system.processing.advisor import (
    TrafficAdvice,
    answer_traffic_question,
    build_traffic_advice,
)
from traffic_system.processing.metrics import (
    congestion_index,
    congestion_label,
    fetch_corridor_summary,
    fetch_latest_event_timestamp,
    fetch_live_metrics,
    fetch_minute_rollup,
    fetch_recent_points,
)
from traffic_system.simulator.rabat_corridors import Corridor, rabat_corridors

_CORRIDOR_ALL = "__ALL__"
_FENETRES_TEMPS = {"15 min": 15, "1 h": 60, "6 h": 360, "24 h": 1440}
_ROUTE_POINTS = {
    "Agdal": ["agdal"],
    "Hassan": ["hassan"],
    "Hay Riad": ["hay riad"],
    "Souissi": ["souissi"],
    "Ocean": ["ocean", "corniche", "plage"],
    "Medina": ["medina", "tour hassan", "centre"],
    "Yacoub El Mansour": ["yacoub", "mansour"],
    "Centre-ville": ["centre", "ville", "allal ben abdellah"],
}

_BLEU = "#10233F"
_BLEU_CLAIR = "#EEF5FF"
_ROUGE = "#D92D20"
_VERT = "#067647"
_OR = "#B54708"
_CYAN = "#1570EF"
_TEXTE = "#101828"
_MUTED = "#667085"
_LIGNE = "#EAECF0"
_FOND = "#F7F8FA"
_MAP_CLUSTER_THRESHOLD = 1_200
_MAP_MAX_SCATTER_POINTS = 2_500
_MAP_MAX_SELECTED_CORRIDOR_POINTS = 5_000
_CORRIDOR_PATH_CACHE: dict[str, list[list[float]]] = {}
LOGGER = logging.getLogger(__name__)


def _html(markup: str) -> None:
    st.markdown(textwrap.dedent(markup).strip(), unsafe_allow_html=True)


def _escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def _injecter_style() -> None:
    _html(
        f"""
        <style>
        :root {{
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
            --surface: #FFFFFF;
            --surface-subtle: #F9FAFB;
            --shadow-sm: 0 1px 2px rgba(16, 24, 40, .05);
            --shadow-md: 0 8px 22px rgba(16, 24, 40, .08);
        }}

        .stApp {{
            background: var(--fond);
            color: var(--texte);
        }}

        .block-container {{
            max-width: 1640px;
            padding-top: .75rem;
            padding-bottom: 1.6rem;
        }}

        header[data-testid="stHeader"] {{
            background: rgba(247, 248, 250, .96);
            border-bottom: 1px solid rgba(234, 236, 240, .92);
        }}

        section[data-testid="stSidebar"] {{
            background: #FFFFFF;
            border-right: 1px solid var(--ligne);
        }}

        section[data-testid="stSidebar"] [data-testid="stHeading"] h1,
        section[data-testid="stSidebar"] [data-testid="stHeading"] h2,
        section[data-testid="stSidebar"] [data-testid="stHeading"] h3 {{
            font-size: .86rem;
            letter-spacing: .03em;
            text-transform: uppercase;
        }}

        section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
        section[data-testid="stSidebar"] .stSlider {{
            font-size: .88rem;
        }}

        section[data-testid="stSidebar"] * {{
            color: var(--texte);
        }}

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
            color: var(--muted);
        }}

        .brand-panel {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            padding: .9rem;
            margin-bottom: 1rem;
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

        .topbar {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            align-items: center;
            padding: .72rem .85rem;
            margin-bottom: .75rem;
        }}

        .topbar__label {{
            color: var(--muted);
            font-size: .72rem;
            font-weight: 900;
            letter-spacing: .1em;
            text-transform: uppercase;
        }}

        .topbar__title {{
            color: var(--bleu);
            font-size: 1rem;
            font-weight: 900;
            margin-top: .15rem;
        }}

        .topbar__pill {{
            background: #F2F4F7;
            border: 1px solid var(--ligne);
            border-radius: 999px;
            color: var(--bleu);
            font-size: .78rem;
            font-weight: 800;
            padding: .34rem .58rem;
            white-space: nowrap;
        }}

        .hero {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            padding: .95rem 1rem;
            margin-bottom: .85rem;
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
            font-size: clamp(1.35rem, 1.7vw, 1.85rem);
            font-weight: 950;
            line-height: 1.16;
            margin-top: .18rem;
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
            background: #F9FAFB;
            border: 1px solid var(--ligne);
            border-radius: 999px;
            padding: .3rem .55rem;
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
            gap: .68rem;
            grid-template-columns: 1.35fr repeat(3, minmax(150px, 1fr));
            margin: .65rem 0 .85rem 0;
        }}

        .ops-summary__item {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            min-height: 84px;
            padding: .72rem .82rem;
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
            font-weight: 950;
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
            gap: .68rem;
            grid-template-columns: repeat(5, minmax(150px, 1fr));
            margin: .65rem 0 .85rem 0;
        }}

        .kpi-card {{
            background: #FFFFFF;
            border: 1px solid var(--ligne);
            border-radius: 8px;
            box-shadow: var(--shadow-sm);
            min-height: 116px;
            padding: .82rem .86rem;
            position: relative;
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
            font-size: clamp(1.22rem, 1.6vw, 1.72rem);
            font-weight: 950;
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
            box-shadow: var(--shadow-sm);
            margin: .7rem 0 .9rem 0;
            padding: .88rem .94rem;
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
            background: #FCFCFD;
            border: 1px solid #E1E8F0;
            border-radius: 8px;
            padding: .68rem .76rem;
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
            color: #5E7087;
            font-size: .8rem;
            line-height: 1.45;
            margin: .15rem 0 .8rem 0;
        }}

        .chat-mini-header {{
            align-items: center;
            background: linear-gradient(135deg, #F8FBFF 0%, #EEF7FF 100%);
            border: 1px solid #D8E8F8;
            border-radius: 14px;
            display: flex;
            gap: .6rem;
            margin-bottom: .65rem;
            padding: .7rem .75rem;
        }}

        .chat-mini-avatar {{
            align-items: center;
            background: linear-gradient(135deg, #2D8CFF, #1757B8);
            box-shadow: 0 10px 22px rgba(28, 126, 214, .24);
            border-radius: 999px;
            color: #FFFFFF;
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
            color: #6C7F95;
            font-size: .75rem;
            margin-top: .12rem;
        }}

        .chat-window {{
            background: linear-gradient(180deg, #FFFFFF 0%, #F9FCFF 100%);
            border: 1px solid #E2ECF5;
            border-radius: 14px;
            max-height: 320px;
            overflow-y: auto;
            padding: .7rem .5rem .12rem .6rem;
        }}

        .chat-quick-actions {{
            display: grid;
            gap: .42rem;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            margin: .78rem 0 .75rem 0;
        }}

        .chat-toolbar-note {{
            color: #6B7F95;
            font-size: .75rem;
            margin-top: .1rem;
        }}

        .chat-bubble {{
            border: 1px solid #E3EBF3;
            border-radius: 14px;
            box-shadow: 0 8px 18px rgba(23, 50, 77, .04);
            margin-bottom: .6rem;
            padding: .62rem .72rem;
        }}

        .chat-bubble--assistant {{
            background: linear-gradient(135deg, #F6FBFF 0%, #EEF7FF 100%);
            border-left: 4px solid #56A3FF;
        }}

        .chat-bubble--user {{
            background: #FFFFFF;
            border-left: 4px solid #1D4E89;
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
        }}

        div[data-testid="stPopover"] {{
            bottom: 24px !important;
            left: 24px !important;
            position: fixed !important;
            z-index: 10000 !important;
        }}

        div[data-testid="stPopover"] > button,
        div[data-testid="stPopover"] > div > button {{
            align-items: center !important;
            background: linear-gradient(135deg, #2D8CFF 0%, #1F67D8 100%) !important;
            border: 3px solid rgba(255, 255, 255, .96) !important;
            border-radius: 999px !important;
            box-shadow: 0 18px 38px rgba(31, 103, 216, .28) !important;
            color: #FFFFFF !important;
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

        div[data-testid="stPopover"] > button:hover,
        div[data-testid="stPopover"] > div > button:hover {{
            box-shadow: 0 24px 46px rgba(31, 103, 216, .34) !important;
            transform: translateY(-2px);
        }}

        div[data-testid="stPopover"] > button::after,
        div[data-testid="stPopover"] > div > button::after {{
            background: var(--vert);
            border: 2px solid #FFFFFF;
            border-radius: 999px;
            content: "";
            height: 12px;
            position: absolute;
            right: 6px;
            top: 6px;
            width: 12px;
        }}

        div[data-testid="stPopover"] [data-testid="stPopoverBody"] {{
            max-width: 430px !important;
            width: min(400px, calc(100vw - 34px)) !important;
        }}

        div[data-testid="stPopoverBody"] {{
            background: linear-gradient(180deg, #FFFFFF 0%, #F7FBFF 100%) !important;
            border: 1px solid #DCE8F4 !important;
            border-radius: 18px !important;
            box-shadow: 0 24px 60px rgba(23, 50, 77, .14) !important;
            padding: .2rem !important;
        }}

        div[data-testid="stPopoverBody"] .stButton button {{
            background: #FFFFFF;
            border: 1px solid #D9E7F4;
            border-radius: 12px;
            color: var(--bleu);
            font-size: .8rem;
            font-weight: 800;
        }}

        div[data-testid="stPopoverBody"] .stButton button:hover {{
            background: #F4FAFF;
            border-color: #BFD7EE;
            color: var(--cyan);
        }}

        div[data-testid="stPopoverBody"] .stTextInput input {{
            background: #FFFFFF !important;
            border: 1px solid #D6E4F1 !important;
            border-radius: 12px !important;
        }}

        div[data-testid="stPopoverBody"] .stFormSubmitButton button {{
            background: linear-gradient(135deg, #2D8CFF 0%, #1F67D8 100%) !important;
            border: 0 !important;
            border-radius: 12px !important;
            color: #FFFFFF !important;
            font-weight: 900 !important;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: #FFFFFF;
            border-color: var(--ligne) !important;
            border-radius: 8px !important;
            box-shadow: var(--shadow-sm);
        }}

        div[data-testid="stTabs"] button {{
            color: var(--muted);
            font-size: .86rem;
            font-weight: 800;
        }}

        div[data-testid="stTabs"] button[aria-selected="true"] {{
            color: var(--cyan);
        }}

        div[data-testid="stDataFrame"] {{
            border: 1px solid var(--ligne);
            border-radius: 8px;
            overflow: hidden;
        }}

        .stAlert {{
            border-radius: 8px;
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
            .topbar {{
                align-items: flex-start;
                flex-direction: column;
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
            div[data-testid="stPopover"] {{
                bottom: 18px !important;
                left: 16px !important;
            }}
            div[data-testid="stPopover"] > button,
            div[data-testid="stPopover"] > div > button {{
                min-width: 70px !important;
            }}
            .chat-quick-actions {{
                grid-template-columns: 1fr;
            }}
        }}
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
        return "aucune donnée"
    if seconds < 60:
        return f"{seconds:.0f} s"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.1f} min"
    return f"{minutes / 60:.1f} h"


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


def _topbar() -> None:
    _html(
        """
        <div class="topbar">
            <div>
                <div class="topbar__label">Urban Traffic Intelligence</div>
                <div class="topbar__title">Operations cockpit for urban traffic decisions</div>
            </div>
            <div class="topbar__pill">Live control room</div>
        </div>
        """
    )


def _hero(city: str, corridor: str, periode: str) -> None:
    _html(
        f"""
        <div class="hero">
            <div class="hero__eyebrow">Real-time network intelligence</div>
            <div class="hero__title">Traffic operations dashboard</div>
            <div class="hero__meta">
                <span>Ville : <strong>{_escape(city)}</strong></span>
                <span>Corridor : <strong>{_escape(corridor)}</strong></span>
                <span>Période : <strong>{_escape(periode)}</strong></span>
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
) -> None:
    horodatage = (
        latest_timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        if latest_timestamp is not None
        else "aucun événement"
    )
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
                retard : <strong>{_escape(_format_age(age))}</strong> · rafraîchissement : <strong>{refresh_ms / 1000:.1f} s</strong>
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
) -> None:
    latest = (
        latest_timestamp.strftime("%H:%M:%S UTC")
        if latest_timestamp is not None
        else "no data"
    )
    _html(
        f"""
        <div class="ops-summary">
            <div class="ops-summary__item">
                <div class="ops-summary__label">Recommended action</div>
                <div class="ops-summary__value">{_escape(advice.decision)}</div>
                <div class="ops-summary__meta">Priority corridor: {_escape(advice.priority)}</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">Network state</div>
                <div class="ops-summary__value">{_escape(status)}</div>
                <div class="ops-summary__meta">Risk level: {_escape(advice.risk_level)}</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">Signal quality</div>
                <div class="ops-summary__value">{live.active_vehicles:,} active</div>
                <div class="ops-summary__meta">{live.events_per_min:,.1f} events/min</div>
            </div>
            <div class="ops-summary__item">
                <div class="ops-summary__label">Update cadence</div>
                <div class="ops-summary__value">{refresh_ms / 1000:.1f}s refresh</div>
                <div class="ops-summary__meta">Latest event: {_escape(latest)}</div>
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
                <div class="advisor-block">
                    <div class="advisor-block__label">Ce que l'assistant remarque</div>
                    <div class="advisor-block__text">{_escape(advice.observation)}</div>
                </div>
                <div class="advisor-block">
                    <div class="advisor-block__label">Meilleure décision proposée</div>
                    <div class="advisor-block__text">{_escape(advice.decision)}</div>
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
                    "la congestion, les KPI, la carte ou la décision à prendre."
                ),
            }
        ]


def _traffic_chat_dock(
    *,
    advice: TrafficAdvice,
    live,
    summary: pd.DataFrame,
    total_vehicles: int,
) -> None:
    _init_traffic_chat()

    with st.popover("🤖", use_container_width=False):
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
            '<div class="chat-hint">Je reponds uniquement sur la circulation, la carte, les KPI, la congestion, les predictions et les decisions utiles.</div>'
        )

        _html('<div class="chat-toolbar-note">Questions rapides pour demarrer.</div>')
        quick_left, quick_right = st.columns(2, gap="small")
        with quick_left:
            if st.button("Decision actuelle", key="chat_quick_decision", use_container_width=True):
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
            if st.button("Risque a venir", key="chat_quick_risk", use_container_width=True):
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
            submitted = st.form_submit_button("Envoyer", use_container_width=True)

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

        if st.button("Effacer la conversation", use_container_width=True):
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
    df["congestion_level"] = df["congestion_index"].map(congestion_label)
    df["couleur"] = df["congestion_index"].map(_couleur_congestion)
    df["accent"] = df["congestion_index"].map(_accent_congestion)
    return df.sort_values("events_per_min", ascending=False)


def _resume_par_corridor(summary: pd.DataFrame) -> dict[str, dict]:
    if summary.empty:
        return {}
    return {str(row["corridor_id"]): dict(row) for _, row in summary.iterrows()}


def _recommended_routes(summary: pd.DataFrame) -> pd.DataFrame:
    if summary.empty:
        return pd.DataFrame()

    ranked = summary.copy()
    max_speed = max(1.0, float(ranked["avg_speed_kmh"].max()))
    max_flow = max(1.0, float(ranked["events_per_min"].max()))
    ranked["route_score"] = (
        (1.0 - ranked["congestion_index"].astype(float)) * 0.55
        + (ranked["avg_speed_kmh"].astype(float) / max_speed) * 0.30
        + (1.0 - ranked["events_per_min"].astype(float) / max_flow) * 0.15
    )
    ranked = ranked.sort_values("route_score", ascending=False).head(3).reset_index(drop=True)
    labels = ["Itineraire optimal", "Alternative 1", "Alternative 2"]
    ranked["route_label"] = labels[: len(ranked)]
    return ranked


def _ranked_routes_for_trip(
    summary: pd.DataFrame, origin: str, destination: str
) -> pd.DataFrame:
    routes = _recommended_routes(summary)
    if routes.empty:
        return routes

    ranked = routes.copy()
    ranked["trip_fit"] = ranked["nom"].map(
        lambda name: _route_fit_score(str(name), origin, destination)
    )
    ranked["trip_score"] = (
        ranked["route_score"].astype(float) * 0.7 + ranked["trip_fit"] * 0.3
    )
    ranked = ranked.sort_values("trip_score", ascending=False).reset_index(drop=True)
    labels = ["Itineraire optimal", "Alternative 1", "Alternative 2"]
    ranked["route_label"] = labels[: len(ranked)]
    return ranked


def _route_points() -> list[str]:
    return list(_ROUTE_POINTS.keys())


def _route_fit_score(route_name: str, origin: str, destination: str) -> float:
    text = route_name.lower()
    origin_tokens = _ROUTE_POINTS.get(origin, [])
    destination_tokens = _ROUTE_POINTS.get(destination, [])
    origin_score = 1.0 if any(token in text for token in origin_tokens) else 0.35
    destination_score = 1.0 if any(token in text for token in destination_tokens) else 0.35
    return origin_score + destination_score


def _recommended_route_for_trip(
    summary: pd.DataFrame, origin: str, destination: str
) -> pd.Series | None:
    routes = _ranked_routes_for_trip(summary, origin, destination)
    if routes.empty:
        return None
    return routes.iloc[0]


def _rabat_bounding_box() -> BoundingBox:
    return BoundingBox(south=33.92, west=-6.98, north=34.12, east=-6.68)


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

    components.html(
        f"""
        <div style="border:1px solid #DCE8F4;border-radius:18px;overflow:hidden;background:#fff;">
          <iframe
            src="{iframe_url}"
            width="100%"
            height="{height_px}"
            style="border:0; display:block;"
            loading="lazy"
            referrerpolicy="no-referrer-when-downgrade">
          </iframe>
        </div>
        """,
        height=height_px + 8,
    )

    st.caption(
        "Waze sert au contexte de navigation. La decision prioritaire reste calculee "
        "par les KPI internes du projet."
    )

    col_open, col_go = st.columns(2)
    with col_open:
        st.link_button("Ouvrir Waze", deep_link, use_container_width=True)
    with col_go:
        st.link_button("Demarrer navigation", navigate_link, use_container_width=True)


def _navigation_panel(
    summary: pd.DataFrame,
    settings,
    *,
    route_points: list[str],
) -> tuple[str, str, str | None]:
    _html(
        '<div class="section-title section-title--with-badge">'
        '<span>Navigation intelligente</span>'
        '<span class="section-badge">Route optimale</span>'
        "</div>"
    )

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

    best_trip_name: str | None = None

    if origin == destination:
        st.info("Choisis deux points differents pour calculer un trajet conseille.")
    routes = (
        _ranked_routes_for_trip(summary, origin, destination)
        if origin != destination
        else pd.DataFrame()
    )
    if routes.empty:
        st.info("Pas assez de donnees recentes pour recommander un itineraire.")
    else:
        options = [
            f"{row['route_label']} - {row['nom']}"
            for _, row in routes.iterrows()
        ]
        selected_option = st.selectbox(
            "Itineraire a afficher sur Waze",
            options,
            index=0,
            key="waze_route_choice",
        )
        selected_index = options.index(selected_option)
        selected_trip = routes.iloc[selected_index]
        best_trip_name = str(selected_trip["nom"])

        st.success(
            (
                f"{selected_trip['route_label']} : {origin} -> {destination} via "
                f"{selected_trip['nom']} ({float(selected_trip['avg_speed_kmh']):.1f} km/h, "
                f"congestion {float(selected_trip['congestion_index']):.2f})."
            )
        )

        for _, row in routes.iterrows():
            st.markdown(
                (
                    f"**{row['route_label']} : {row['nom']}**  \n"
                    f"Congestion `{float(row['congestion_index']):.2f}`  |  "
                    f"Vitesse `{float(row['avg_speed_kmh']):.1f} km/h`  |  "
                    f"Flux `{float(row['events_per_min']):.1f}/min`"
                )
            )

    st.caption(
        "La recommandation privilegie les corridors les plus fluides selon la congestion, "
        "la vitesse moyenne et le flux observe."
    )

    query = st.text_input(
        "Recherche de lieu Waze",
        key="waze_autocomplete_query",
        placeholder="Ex : aeroport Rabat, gare Rabat Ville...",
    )
    if not query.strip():
        return origin, destination, best_trip_name

    if not settings.rapidapi_key:
        st.info(
            "Ajoute `RAPIDAPI_KEY` dans ton environnement pour activer la recherche Waze."
        )
        return origin, destination, best_trip_name

    try:
        places = autocomplete_places(
            query=query,
            api_key=settings.rapidapi_key,
            host=settings.waze_api_host,
            bounding_box=_rabat_bounding_box(),
            limit=5,
        )
    except Exception as exc:
        LOGGER.exception("Waze autocomplete failed")
        st.warning("Recherche Waze indisponible pour le moment.")
        with st.expander("Detail Waze"):
            st.code(str(exc), language="text")
        return origin, destination, best_trip_name

    if not places:
        st.info("Aucun lieu Waze retourne pour cette recherche.")
        return origin, destination, best_trip_name

    st.markdown("**Suggestions Waze**")
    for place in places:
        coords = (
            f"({place.lat:.5f}, {place.lon:.5f})"
            if place.lat is not None and place.lon is not None
            else "coordonnees non disponibles"
        )
        subtitle = f" - {place.address}" if place.address else ""
        st.write(f"- {place.name}{subtitle} - {coords}")
    return origin, destination, best_trip_name


def _map_role_cards() -> None:
    _html(
        f"""
        <div class="map-role-grid">
            <div class="map-role" style="--role-accent: {_CYAN}">
                <div class="map-role__label">Carte interne</div>
                <div class="map-role__title">Supervision trafic</div>
                <div class="map-role__text">
                    Corridors, vitesses et véhicules récents calculés depuis PostgreSQL.
                </div>
            </div>
            <div class="map-role" style="--role-accent: {_VERT}">
                <div class="map-role__label">Carte externe</div>
                <div class="map-role__title">Navigation Waze</div>
                <div class="map-role__text">
                    Vue Waze centrée sur le corridor recommandé par les KPI internes.
                </div>
            </div>
        </div>
        """
    )


def _focus_corridor_for_navigation(
    *,
    corridors: list[Corridor],
    best_trip_name: str | None,
    corridor_id: str | None,
) -> Corridor | None:
    if best_trip_name:
        focus = next((c for c in corridors if c.name == best_trip_name), None)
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
    settings,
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

    tab_traffic, tab_waze = st.tabs(["Supervision trafic", "Navigation Waze"])

    origin = route_points[0] if route_points else ""
    destination = route_points[1] if len(route_points) > 1 else origin
    best_trip_name: str | None = None

    with tab_traffic:
        corridors_carte = (
            corridors
            if corridor_id is None
            else [c for c in corridors if c.corridor_id == corridor_id]
        )
        if points.empty:
            st.caption("Aucun vehicule recent. Les corridors restent visibles.")
        _carte_trafic(
            corridors_carte,
            points,
            resume_corridors=resume_corridors,
            hauteur_px=650,
        )

    with tab_waze:
        col_navigation, col_waze = st.columns([0.9, 1.6], gap="large")
        with col_navigation:
            origin, destination, best_trip_name = _navigation_panel(
                summary,
                settings,
                route_points=route_points,
            )

        focus_corridor = _focus_corridor_for_navigation(
            corridors=corridors,
            best_trip_name=best_trip_name,
            corridor_id=corridor_id,
        )

        route_label = (
            f"{origin} -> {destination} via {best_trip_name}"
            if best_trip_name and origin != destination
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
                best_trip_name=best_trip_name,
                origin=origin,
                destination=destination,
                height_px=500,
            )

    return origin, destination, best_trip_name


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
) -> pd.DataFrame:
    rows = []
    for corridor in corridors:
        resume = resume_corridors.get(corridor.corridor_id, {})
        rows.append(
            {
                "nom": corridor.name,
                "id_corridor": corridor.corridor_id,
                "chemin": _corridor_path_for_map(corridor),
                "couleur": resume.get("couleur", [23, 50, 77, 190]),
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
    hauteur_px: int = 720,
) -> None:
    if not corridors_afficher:
        st.warning("Aucun corridor à afficher.")
        return

    couches: list[pdk.Layer] = [
        pdk.Layer(
            "PathLayer",
            data=_lignes_corridors_pour_carte(
                corridors_afficher, resume_corridors
            ).to_dict("records"),
            get_path="chemin",
            get_color="couleur",
            get_width=5,
            width_units="meters",
            width_min_pixels=2,
            width_max_pixels=9,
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
        use_container_width=True,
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
        gridColor="#E7EDF5",
        domainColor="#D8E0EA",
    ).configure_view(strokeWidth=0).configure_legend(
        labelColor=_TEXTE,
        titleColor=_MUTED,
        orient="bottom",
    )


def _graphique_vitesse(rollup: pd.DataFrame) -> alt.Chart:
    chart = (
        alt.Chart(rollup)
        .mark_area(
            color=_VERT,
            opacity=0.15,
            interpolate="monotone",
            line={"color": _VERT, "strokeWidth": 3},
        )
        .encode(
            x=alt.X("minute:T", title="Heure UTC"),
            y=alt.Y("avg_speed_kmh:Q", title="Vitesse moyenne (km/h)"),
            tooltip=[
                alt.Tooltip("minute:T", title="Minute"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
                alt.Tooltip("active_vehicles:Q", title="Véhicules actifs"),
            ],
        )
        .properties(height=220)
    )
    return _chart_style(chart)


def _graphique_congestion(rollup: pd.DataFrame) -> alt.Chart:
    aire = (
        alt.Chart(rollup)
        .mark_area(color=_ROUGE, opacity=0.14, interpolate="monotone")
        .encode(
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
    )
    ligne = (
        alt.Chart(rollup)
        .mark_line(color=_ROUGE, strokeWidth=3, interpolate="monotone")
        .encode(x="minute:T", y="congestion_index:Q")
    )
    seuil = (
        alt.Chart(pd.DataFrame({"y": [0.5]}))
        .mark_rule(color=_OR, strokeDash=[6, 4])
        .encode(y="y:Q")
    )
    return _chart_style((aire + ligne + seuil).properties(height=220))


def _graphique_volume(rollup: pd.DataFrame) -> alt.Chart:
    chart = (
        alt.Chart(rollup)
        .mark_bar(color=_CYAN, opacity=0.84)
        .encode(
            x=alt.X("minute:T", title="Heure UTC"),
            y=alt.Y("events_per_min:Q", title="Événements / min"),
            tooltip=[
                alt.Tooltip("minute:T", title="Minute"),
                alt.Tooltip("events_per_min:Q", title="Événements", format=".0f"),
                alt.Tooltip("active_vehicles:Q", title="Véhicules actifs"),
            ],
        )
        .properties(height=190)
    )
    return _chart_style(chart)


def _graphique_flux_corridors(summary: pd.DataFrame) -> alt.Chart:
    chart = (
        alt.Chart(summary)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X("events_per_min:Q", title="Flux observé (événements/min)"),
            color=alt.Color(
                "congestion_level:N",
                title="Congestion",
                scale=alt.Scale(
                    domain=["FAIBLE", "MOYEN", "ELEVE"],
                    range=[_VERT, _OR, _ROUGE],
                ),
            ),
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
    return _chart_style(chart)


def _graphique_vitesse_corridors(summary: pd.DataFrame) -> alt.Chart:
    barres = (
        alt.Chart(summary)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            y=alt.Y("nom:N", title=None, sort="-x"),
            x=alt.X("avg_speed_kmh:Q", title="Vitesse moyenne (km/h)"),
            color=alt.Color(
                "congestion_level:N",
                title="Congestion",
                scale=alt.Scale(
                    domain=["FAIBLE", "MOYEN", "ELEVE"],
                    range=[_VERT, _OR, _ROUGE],
                ),
            ),
            tooltip=[
                alt.Tooltip("nom:N", title="Corridor"),
                alt.Tooltip("avg_speed_kmh:Q", title="Vitesse", format=".1f"),
                alt.Tooltip("free_flow_speed_kmh:Q", title="Référence libre", format=".0f"),
                alt.Tooltip("congestion_level:N", title="Niveau"),
            ],
        )
    )
    references = (
        alt.Chart(summary)
        .mark_tick(color=_BLEU, thickness=2, size=18)
        .encode(y=alt.Y("nom:N", title=None, sort="-x"), x="free_flow_speed_kmh:Q")
    )
    return _chart_style((barres + references).properties(height=230))


def _afficher_erreur_base(exc: SQLAlchemyError) -> None:
    st.error(
        "Connexion PostgreSQL indisponible. Vérifiez PostgreSQL, DATABASE_URL "
        "et la table traffic_events."
    )
    with st.expander("Détail technique"):
        st.code(str(exc), language="text")


def _charger_donnees(
    *,
    engine,
    city: str,
    corridor_id: str | None,
    live_window: int,
    since_minutes: int,
    free_flow: float,
) -> tuple:
    latest_timestamp = fetch_latest_event_timestamp(
        engine, city=city, corridor_id=corridor_id
    )
    live = fetch_live_metrics(
        engine,
        city=city,
        corridor_id=corridor_id,
        window_minutes=live_window,
        free_flow_speed_kmh=free_flow,
    )
    rollup = fetch_minute_rollup(
        engine,
        city=city,
        corridor_id=corridor_id,
        since_minutes=since_minutes,
        free_flow_speed_kmh=free_flow,
    )
    points = fetch_recent_points(
        engine,
        city=city,
        corridor_id=corridor_id,
        minutes=min(30, since_minutes),
        limit=10000,
    )
    recent = fetch_recent_points(
        engine,
        city=city,
        corridor_id=corridor_id,
        minutes=min(10, since_minutes),
        limit=80,
    )
    summary = fetch_corridor_summary(
        engine,
        city=city,
        window_minutes=max(live_window, 5),
    )

    mode_historique = False
    if latest_timestamp is not None:
        if live.active_vehicles == 0:
            live = fetch_live_metrics(
                engine,
                city=city,
                corridor_id=corridor_id,
                window_minutes=live_window,
                free_flow_speed_kmh=free_flow,
                reference_time=latest_timestamp,
            )
            mode_historique = True
        if rollup.empty:
            rollup = fetch_minute_rollup(
                engine,
                city=city,
                corridor_id=corridor_id,
                since_minutes=since_minutes,
                free_flow_speed_kmh=free_flow,
                reference_time=latest_timestamp,
            )
            mode_historique = True
        if points.empty:
            points = fetch_recent_points(
                engine,
                city=city,
                corridor_id=corridor_id,
                minutes=min(30, since_minutes),
                limit=10000,
                reference_time=latest_timestamp,
            )
            mode_historique = True
        if recent.empty:
            recent = fetch_recent_points(
                engine,
                city=city,
                corridor_id=corridor_id,
                minutes=min(10, since_minutes),
                limit=80,
                reference_time=latest_timestamp,
            )
            mode_historique = True
        if summary.empty:
            summary = fetch_corridor_summary(
                engine,
                city=city,
                window_minutes=max(live_window, 5),
                reference_time=latest_timestamp,
            )
            mode_historique = True

    return latest_timestamp, live, rollup, points, recent, summary, mode_historique


def main() -> None:
    st.set_page_config(
        page_title="Urban Traffic Intelligence",
        layout="wide",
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

    corridors = rabat_corridors()
    ids_corridors = [_CORRIDOR_ALL] + [c.corridor_id for c in corridors]

    with st.sidebar:
        _html(
            """
            <div class="brand-panel">
                <div class="brand-panel__sigle">UTI</div>
                <div class="brand-panel__nom">Urban Traffic Intelligence</div>
                <div class="brand-panel__service">Supervision et aide à la décision</div>
            </div>
            """
        )
        st.header("Paramètres")
        selection_corridor = st.selectbox(
            "Corridor",
            ids_corridors,
            index=0,
            format_func=lambda cid: _libelle_corridor(cid, corridors),
        )
        corridor_id = None if selection_corridor == _CORRIDOR_ALL else selection_corridor

        fenetre = st.selectbox("Période d'analyse", list(_FENETRES_TEMPS.keys()), index=1)
        since_minutes = _FENETRES_TEMPS[fenetre]

        live_window = st.slider(
            "Fenêtre des KPI en direct",
            min_value=1,
            max_value=15,
            value=int(settings.live_window_minutes),
            help="Durée utilisée pour calculer les indicateurs instantanés.",
        )

        st.divider()
        st.header("Exploitation")
        refresh_ms = st.slider(
            "Actualisation",
            min_value=1000,
            max_value=10000,
            step=500,
            value=int(settings.dashboard_refresh_ms),
            format="%d ms",
        )

    st_autorefresh(interval=refresh_ms, key="traffic_refresh")

    libelle_corridor = _libelle_corridor(selection_corridor, corridors)
    free_flow = _corridor_free_flow(corridor_id)

    _topbar()
    _hero(settings.city, libelle_corridor, fenetre)

    try:
        (
            latest_timestamp,
            live,
            rollup,
            points,
            recent,
            summary_corridors,
            mode_historique,
        ) = _charger_donnees(
            engine=engine,
            city=settings.city,
            corridor_id=corridor_id,
            live_window=int(live_window),
            since_minutes=since_minutes,
            free_flow=free_flow,
        )
    except SQLAlchemyError as exc:
        LOGGER.exception("Dashboard data load failed")
        _afficher_erreur_base(exc)
        st.stop()
    except Exception as exc:
        LOGGER.exception("Unexpected dashboard data load failure")
        st.error("Erreur inattendue pendant le chargement des donnees.")
        with st.expander("Detail technique"):
            st.code(str(exc), language="text")
        st.stop()

    summary_corridors = _enrichir_resume_corridors(summary_corridors, corridors)
    resume_corridors = _resume_par_corridor(summary_corridors)
    summary_affichage = (
        summary_corridors
        if corridor_id is None or summary_corridors.empty
        else summary_corridors[summary_corridors["corridor_id"] == corridor_id]
    )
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

    _live_strip(
        etat=etat_flux,
        message=message_flux,
        age=age_flux,
        latest_timestamp=latest_timestamp,
        accent=accent_flux,
        refresh_ms=int(refresh_ms),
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
        refresh_ms=int(refresh_ms),
    )

    _html(
        '<div class="section-title section-title--with-badge">'
        '<span>Tableau de bord operationnel</span>'
        '<span class="section-badge">Temps reel</span>'
        "</div>"
    )
    _kpi_grid(
        [
            _kpi_card(
                "État réseau",
                statut,
                f"niveau calculé : {live.congestion_level}",
                accent=accent_statut,
            ),
            _kpi_card(
                "Véhicules détectés",
                f"{live.active_vehicles} / {total_vehicles}",
                f"progression : {vehicle_progress:.0f} %",
                accent=_CYAN,
                progress_pct=vehicle_progress,
            ),
            _kpi_card(
                "Vitesse moyenne",
                f"{live.avg_speed_kmh:.1f} km/h",
                f"référence libre : {free_flow:.0f} km/h",
                accent=_VERT,
            ),
            _kpi_card(
                "Indice de congestion",
                f"{live.congestion_index:.2f}",
                "échelle opérationnelle 0 à 1",
                accent=_accent_congestion(live.congestion_index),
            ),
            _kpi_card(
                "Flux observé",
                f"{live.events_per_min:.1f}/min",
                "événements reçus",
                accent=_OR,
            ),
        ]
    )

    with st.container(border=True):
        origin, destination, best_trip_name = _map_command_center(
            corridors=corridors,
            corridor_id=corridor_id,
            points=points,
            resume_corridors=resume_corridors,
            summary=summary_affichage,
            settings=settings,
            statut=statut,
            statut_classe=statut_classe,
            route_points=_route_points(),
        )

    _advisor_panel(advice)

    _pilot_strip(
        advice=advice,
        network_status=statut,
        origin=origin,
        destination=destination,
        best_trip_name=best_trip_name,
    )
    _traffic_chat_dock(
        advice=advice,
        live=live,
        summary=summary_affichage,
        total_vehicles=total_vehicles,
    )

    col_tendance_1, col_tendance_2, col_tendance_3 = st.columns(3, gap="large")

    with col_tendance_1:
        with st.container(border=True):
            _html('<div class="section-title">Vitesse en direct</div>')
            if rollup.empty:
                st.info("Aucune donnée disponible pour la période sélectionnée.")
            else:
                st.altair_chart(_graphique_vitesse(rollup), use_container_width=True)

    with col_tendance_2:
        with st.container(border=True):
            _html('<div class="section-title">Congestion</div>')
            if rollup.empty:
                st.info("Aucune donnée disponible pour la période sélectionnée.")
            else:
                st.altair_chart(_graphique_congestion(rollup), use_container_width=True)

    with col_tendance_3:
        with st.container(border=True):
            _html('<div class="section-title">Volume</div>')
            if rollup.empty:
                st.info("Aucune donnée disponible pour la période sélectionnée.")
            else:
                st.altair_chart(_graphique_volume(rollup), use_container_width=True)

    col_flux, col_vitesse = st.columns(2, gap="large")

    with col_flux:
        with st.container(border=True):
            _html('<div class="section-title">Flux par corridor</div>')
            if summary_affichage.empty:
                st.info("Aucun flux récent par corridor.")
            else:
                st.altair_chart(
                    _graphique_flux_corridors(summary_affichage),
                    use_container_width=True,
                )

    with col_vitesse:
        with st.container(border=True):
            _html('<div class="section-title">Vitesse par corridor</div>')
            if summary_affichage.empty:
                st.info("Aucune vitesse récente par corridor.")
            else:
                st.altair_chart(
                    _graphique_vitesse_corridors(summary_affichage),
                    use_container_width=True,
                )

    with st.container(border=True):
        _html('<div class="section-title">Journal opérationnel des événements récents</div>')
        if recent.empty:
            st.write("Aucun événement récent.")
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
                use_container_width=True,
                hide_index=True,
                height=320,
            )


if __name__ == "__main__":
    main()
