# -*- coding: utf-8 -*-
"""
라이나원(직영) 단일 브랜드 매거진 컴플라이언스 포스터 24종(9케이스 · 54슬롯) HTML5+CSS3 일괄 생성기
- 단일 브랜드 시스템(24/24 통일): 딥 포레스트 에메랄드(#0D3B2E~#07231B) x 샴페인 골드(#E6C26B~#C99B3B) x 웜 아이보리(#FDFBF5) x 크림슨(#B8293D)
- Chrome Headless (2x HiDPI 1792x2400) -> Pillow Lanczos 다운샘플링 -> 896x1200 JPEG (quality=94)
- assets_v5/ 내장 비주얼 기반, 외부 PC 독립 재실행 지원
- --notice-no "L-2026-12-004" (대표님 확정 공고번호 우상단 단일 배지 각인 · "" 지정 시 미표기)
"""

import argparse
import concurrent.futures
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
from string import Template
from typing import Any, Dict, List, Optional

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DESIGNS_DIR = os.path.join(BASE_DIR, "designs")
ASSETS_DIR = os.path.join(BASE_DIR, "assets_v5")
MANIFEST_PATH = os.path.join(BASE_DIR, "campaigns_manifest.json")

CANVAS_W = 896
CANVAS_H = 1200
FOOTER_FONT_PX = 22
FOOTER_MIN_PX = 22

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    shutil.which("chrome") or "",
    shutil.which("msedge") or "",
]

MANDATORY_FOOTER_LINES = [
    "보험설계사 위촉 모집(근로자 채용 공고 아님 · 개인사업자 위촉계약)",
    "※ 실제 소득은 실적에 따라 달라질 수 있습니다.",
    "※ 교육비 및 각종 지원 혜택은 교육이수·위촉 후 1차월 등 일정 조건 충족 시 적용됩니다.",
]

# 3대 공고 크리스마스 컨셉 컬러·에셋 매트릭스 (공고별 컨셉 차별화 · 공고 내부 100% 통일)
THEMES: Dict[str, Dict[str, Any]] = {
    "THEME_A_EMERALD": {
        "design_system": "emerald_dark",
        "label": "에메랄드 · 프로신입",
        "name": "크리스마스 포레스트 에메랄드 × 샴페인 골드 (정통 임팩트 볼드)",
        "model_gender": "female",
        "dark": "#07231B",
        "mid": "#0D3B2E",
        "mid_light": "#124B3B",
        "glass": "rgba(7, 35, 27, 0.88)",
        "footer_bg": "rgba(6, 26, 20, 0.96)",
        "badge_bg": "rgba(13, 59, 46, 0.94)",
        "gold_bright": "#E6C26B",
        "gold_display": "#F5D276",
        "gold_deep": "#C99B3B",
        "gold_border": "rgba(212, 175, 55, 0.55)",
        "gold_border_strong": "rgba(230, 194, 107, 0.84)",
        "ivory": "#FDFBF5",
        "ivory_text": "#FFFDF7",
        "card_light": "rgba(253, 251, 245, 0.97)",
        "scrim_light_top": "253, 251, 245",
        "scrim_light_bot": "253, 251, 245",
        "scrim_dark_rgb": "7, 35, 27",
        "scrim_deep_rgb": "5, 20, 16",
        "body_text": "#1c2b25",
        "sub_text": "#384d45",
        "accent": "#B8293D",
        "accent_bg": "#A82435",
        "cta_bg": "#E6C26B",
        "cta_border": "#FFF2C6",
        "cta_fg": "#07231B",
        "num_pop_bg": "rgba(230, 194, 107, 0.28)",
        "font_display": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "font_body": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "display_weight": 900,
        "display_tracking": "-0.04em",
        "sub_tracking": "-0.015em",
        "radius_banner": "20px",
        "radius_card": "18px",
        "radius_pill": "999px",
        "radius_badge": "12px",
        "radius_cta": "14px",
        "radius_footer": "12px",
        "light_head_extra": "",
        "dark_head_extra": "",
        "light_card_extra": "",
        "qa_card_extra": "border-left: 7px solid #0D3B2E;",
        "dark_card_extra": "",
        "assets": {
            "p0": "detail_p4_santa_model.jpg",
            "p1": "detail_p1_frame.jpg",
            "p2": "detail_p4_wreath.jpg",
            "p3": "detail_p3_giftbox.jpg",
            "p4": "detail_p4_wreath.jpg",
            "p5": "detail_p1_frame.jpg",
        },
        "p3_vignette": "",
        "snow_decor": False,
        "head_top_margin": 144,
        "model_obj_pos": "center top",
        "p0_scrim_fade_start": 48,
        "p0_card_pad": "11px 14px",
        "p0_mid_gap": 8,
        "p0_scrim_h_mid": 38,
        "p0_scrim_h_end": 54,
    },
    "THEME_B_MAGAZINE": {
        "design_system": "magazine_voucher_table",
        "label": "웜아이보리 매거진 · 경력 6000%",
        "name": "밝은 웜 아이보리 매거진 × 딥 포레스트 그린 × 바우처·비교표 (아웃라인 원형 아이콘)",
        "model_gender": "female",
        "dark": "#0E2D22",
        "mid": "#134E3A",
        "mid_light": "#1B634B",
        "glass": "rgba(255, 255, 255, 0.96)",
        "footer_bg": "#0E2D22",
        "badge_bg": "#FFFFFF",
        "gold_bright": "#134E3A",
        "gold_display": "#134E3A",
        "gold_deep": "#0E2D22",
        "gold_border": "rgba(19, 78, 58, 0.35)",
        "gold_border_strong": "#134E3A",
        "ivory": "#FAF7F0",
        "ivory_text": "#FFFFFF",
        "card_light": "#FFFFFF",
        "scrim_light_top": "250, 247, 240",
        "scrim_light_bot": "250, 247, 240",
        "scrim_dark_rgb": "19, 78, 58",
        "scrim_deep_rgb": "14, 45, 34",
        "body_text": "#263830",
        "sub_text": "#4A6358",
        "accent": "#A82435",
        "accent_bg": "#A82435",
        "cta_bg": "#134E3A",
        "cta_border": "#134E3A",
        "cta_fg": "#FFFFFF",
        "num_pop_bg": "rgba(19, 78, 58, 0.12)",
        "font_display": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "font_body": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "display_weight": 900,
        "display_tracking": "-0.04em",
        "sub_tracking": "-0.015em",
        "radius_banner": "14px",
        "radius_card": "12px",
        "radius_pill": "999px",
        "radius_badge": "10px",
        "radius_cta": "12px",
        "radius_footer": "12px",
        "light_head_extra": "",
        "dark_head_extra": "",
        "light_card_extra": "",
        "qa_card_extra": "",
        "dark_card_extra": "",
        "assets": {
            "p0": "case2_bob_light_model.jpg",
            "p1": "detail_p1_frame.jpg",
            "p2": "detail_p4_wreath.jpg",
            "p3": "detail_p4_wreath.jpg",
            "p4": "detail_p1_frame.jpg",
            "p5": "detail_p4_wreath.jpg",
        },
        "p3_vignette": "",
        "snow_decor": False,
        "head_top_margin": 138,
        "model_obj_pos": "left top",
    },
    "THEME_C_HOLIDAY": {
        "design_system": "holiday_red_cardnews",
        "label": "홀리데이 레드×순백 · 주5일 영업",
        "name": "홀리데이 딥 레드 × 순백 카드뉴스 × 포레스트 그린 (56px 채움형 빅원형 아이콘)",
        "model_gender": "female",
        "dark": "#181B20",
        "mid": "#9B1B30",
        "mid_light": "#14533C",
        "glass": "#FFFFFF",
        "footer_bg": "#181B20",
        "badge_bg": "#14533C",
        "gold_bright": "#FFFFFF",
        "gold_display": "#FFFFFF",
        "gold_deep": "#14533C",
        "gold_border": "#E2E6EA",
        "gold_border_strong": "#9B1B30",
        "ivory": "#F6F7F8",
        "ivory_text": "#FFFFFF",
        "card_light": "#FFFFFF",
        "scrim_light_top": "246, 247, 248",
        "scrim_light_bot": "246, 247, 248",
        "scrim_dark_rgb": "155, 27, 48",
        "scrim_deep_rgb": "24, 27, 32",
        "body_text": "#2D333B",
        "sub_text": "#4E5661",
        "accent": "#9B1B30",
        "accent_bg": "#14533C",
        "cta_bg": "#9B1B30",
        "cta_border": "#9B1B30",
        "cta_fg": "#FFFFFF",
        "num_pop_bg": "rgba(155, 27, 48, 0.11)",
        "font_display": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "font_body": "'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif",
        "display_weight": 900,
        "display_tracking": "-0.035em",
        "sub_tracking": "-0.015em",
        "radius_banner": "22px",
        "radius_card": "20px",
        "radius_pill": "999px",
        "radius_badge": "14px",
        "radius_cta": "16px",
        "radius_footer": "16px",
        "light_head_extra": "",
        "dark_head_extra": "",
        "light_card_extra": "",
        "qa_card_extra": "",
        "dark_card_extra": "",
        "assets": {
            "p0": "case3_holiday_wavy_model.jpg",
            "p1": "concept_b_cream_frame.jpg",
            "p2": "concept_c_light_frame.jpg",
            "p3": "concept_b_cream_frame.jpg",
            "p4": "concept_c_light_frame.jpg",
            "p5": "concept_b_cream_frame.jpg",
        },
        "p3_vignette": "",
        "snow_decor": False,
        "head_top_margin": 134,
        "model_obj_pos": "right top",
    },
}

BRAND = THEMES["THEME_A_EMERALD"]

CASE_THEME_PREFIX = {
    "case1_": "THEME_A_EMERALD",
    "case4_": "THEME_A_EMERALD",
    "case7_": "THEME_A_EMERALD",
    "case2_": "THEME_B_MAGAZINE",
    "case5_": "THEME_B_MAGAZINE",
    "case8_": "THEME_B_MAGAZINE",
    "case3_": "THEME_C_HOLIDAY",
    "case6_": "THEME_C_HOLIDAY",
    "case9_": "THEME_C_HOLIDAY",
}


def _theme_id_for_file(fname: str) -> str:
    for prefix, tid in CASE_THEME_PREFIX.items():
        if fname.startswith(prefix):
            return tid
    return "THEME_A_EMERALD"


def _theme_asset(fname: str, slot: str) -> str:
    return THEMES[_theme_id_for_file(fname)]["assets"][slot]

SVGS = {
    "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l7 3v6c0 5-3.4 9.4-7 11-3.6-1.6-7-6-7-11V5l7-3z"/><polyline points="9 12 11 14 15 10"/></svg>',
    "award": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="9" r="6"/><path d="M8.2 14.3L7 22l5-2.5L17 22l-1.2-7.7"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    "building": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="9" y1="6" x2="9" y2="6.01"/><line x1="15" y1="6" x2="15" y2="6.01"/><line x1="9" y1="10" x2="9" y2="10.01"/><line x1="15" y1="10" x2="15" y2="10.01"/><line x1="9" y1="14" x2="9" y2="14.01"/><line x1="15" y1="14" x2="15" y2="14.01"/><path d="M9 22v-4h6v4"/></svg>',
    "headset": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="8.5 12.5 11 15 15.8 9.5"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
}

# 공고 2 전용(#103340 매거진): 아웃라인 1.8px 섬세 선형 SVG 아이콘 세트
SVGS_OUTLINE = {
    "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.1 8.6 22 9.3 17 14.1 18.2 21 12 17.7 5.8 21 7 14.1 2 9.3 8.9 8.6 12 2"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="3"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/><path d="M12 14v3l2 1"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9.5 12.2l1.8 1.8 3.6-3.8"/></svg>',
    "award": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8.5" r="5.5"/><polyline points="8.5 13.5 7 22 12 19.5 17 22 15.5 13.5"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 5a2 2 0 0 1 2-2h7v18H4a2 2 0 0 1-2-2z"/><path d="M22 5a2 2 0 0 0-2-2h-7v18h7a2 2 0 0 0 2-2z"/></svg>',
    "building": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><rect x="9.5" y="13" width="5" height="8"/></svg>',
    "headset": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13a8 8 0 0 1 16 0"/><rect x="2" y="13" width="4" height="6" rx="2"/><rect x="18" y="13" width="4" height="6" rx="2"/><path d="M18 19c0 1.8-2.2 3-5 3h-1"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.3 3.1-5.5 7-5.5s7 2.2 7 5.5"/><circle cx="17" cy="9" r="2.5"/><path d="M17.5 14.8c2.6.4 4.5 2 4.5 4.7"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="2" width="12" height="20" rx="2.5"/><line x1="10" y1="18.5" x2="14" y2="18.5"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="8 12.5 11 15.5 16.5 9.5"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="9" width="18" height="4" rx="1"/><rect x="5" y="13" width="14" height="8" rx="1"/><line x1="12" y1="9" x2="12" y2="21"/><path d="M12 9H8.2a2.2 2.2 0 1 1 0-4.4C10.8 4.6 12 9 12 9z"/><path d="M12 9h3.8a2.2 2.2 0 1 0 0-4.4C13.2 4.6 12 9 12 9z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s7-7.2 7-12.5a7 7 0 1 0-14 0C5 14.8 12 22 12 22z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
}

# 공고 3 전용(#103341 홀리데이 레드×순백 카드뉴스): 56px 채움형 빅원형 내 굵은 솔리드 아이콘
SVGS_FILLED_BIG = {
    "spark": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 1.5l2.8 6.4 6.7.8-4.9 4.7 1.3 6.8L12 17l-5.9 3.2 1.3-6.8-4.9-4.7 6.7-.8L12 1.5z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm-1 4.5a1 1 0 1 1 2 0V12l3.8 2.2a1 1 0 1 1-1 1.73l-4.3-2.5A1 1 0 0 1 11 12.6V6.5z"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M12 2l8 3v6.5c0 5.3-3.5 9.8-8 11.5-4.5-1.7-8-6.2-8-11.5V5l8-3zm3.8 7.3a1 1 0 0 0-1.4-1.4L11 11.3 9.6 9.9a1 1 0 0 0-1.4 1.4l2.1 2.1a1 1 0 0 0 1.4 0l4.1-4.1z"/></svg>',
    "award": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM7.6 15.6L6 22l6-2.4L18 22l-1.6-6.4a8.2 8.2 0 0 1-8.8 0z"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M5 2a2 2 0 0 0-2 2v15.5A2.5 2.5 0 0 0 5.5 22H19a1 1 0 0 0 1-1V4a2 2 0 0 0-2-2H5zm3 4h8a1 1 0 1 1 0 2H8a1 1 0 0 1 0-2zm0 4h8a1 1 0 1 1 0 2H8a1 1 0 0 1 0-2zM5.5 18H18v2H5.5a.5.5 0 0 1 0-1z"/></svg>',
    "building": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M4 3a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v19h-6v-4h-4v4H4V3zm4 3v2h2V6H8zm6 0v2h2V6h-2zm-6 4v2h2v-2H8zm6 0v2h2v-2h-2zm-6 4v2h2v-2H8zm6 0v2h2v-2h-2z"/></svg>',
    "headset": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3a9 9 0 0 0-9 9v6a3 3 0 0 0 3 3h2v-7H5v-2a7 7 0 0 1 14 0v2h-3v7h2a3 3 0 0 0 3-3v-6a9 9 0 0 0-9-9z"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm7-1a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM2 20c0-3.3 3.1-6 7-6s7 2.7 7 6v1H2v-1zm15.5-5.6c2.6.5 4.5 2.4 4.5 4.8V21h-4v-1c0-2-.7-3.9-2-5.3.5-.1 1-.3 1.5-.3z"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 2.2a2 2 0 0 1 2.4 1.3l.9 2.7a2 2 0 0 1-.5 2L8 9.6a14 14 0 0 0 6.4 6.4l1.4-1.4a2 2 0 0 1 2-.5l2.7.9a2 2 0 0 1 1.3 2.4l-.6 2.6a2 2 0 0 1-2.1 1.5C10.2 21 3 13.8 2.5 4.9a2 2 0 0 1 1.5-2.1l2.6-.6z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm4.7 7.7a1 1 0 0 0-1.4-1.4L10.5 13l-1.8-1.8a1 1 0 1 0-1.4 1.4l2.5 2.5a1 1 0 0 0 1.4 0l5.5-5.4z"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8.5 3A3 3 0 0 0 5.7 7H3v5h8V3.5C10.2 3.2 9.3 3 8.5 3zm7 0c-.8 0-1.7.2-2.5.5V12h8V7h-2.7A3 3 0 0 0 15.5 3zM4 14v7a1 1 0 0 0 1 1h6v-8H4zm9 0v8h6a1 1 0 0 0 1-1v-7h-7z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" d="M12 2a7.5 7.5 0 0 0-7.5 7.5c0 5.4 7.5 12.5 7.5 12.5s7.5-7.1 7.5-12.5A7.5 7.5 0 0 0 12 2zm0 10a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z"/></svg>',
}


def find_browser_exe() -> str:
    for cand in CHROME_CANDIDATES:
        if cand and os.path.exists(cand):
            return cand
    raise RuntimeError("Headless Chrome/Edge 실행 파일을 찾을 수 없습니다.")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _asset_uri(rel_name: str) -> str:
    p = os.path.join(ASSETS_DIR, rel_name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"내장 비주얼 에셋 누락: {p}")
    return "file:///" + p.replace("\\", "/")


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


_KEY_NUM_RE = re.compile(
    r"(최대\s*1,600만(?:원)?|총\s*6,000%|6,000%|월\s*150만(?:원)?|200~280만(?:원)?|200만(?:원)?|10:00~17:30|100%|90만(?:원)?|40만(?:원)?)"
)


def _pop_numbers_html(val: Any) -> str:
    return _KEY_NUM_RE.sub(r'<span class="num-pop">\1</span>', _esc(val))


def build_poster_specs(manifest: Dict[str, Any], notice_no: str = "") -> Dict[str, Dict[str, Any]]:
    """
    24개 고유 포스터 JPEG(case1~9_p0 + case1~3_p1~p5)에 대한 3색 크리스마스 홍보 포스터 명세 생성.
    - THEME_A_EMERALD (#103339·텔레몬 #20003·case4·case7): 포레스트 에메랄드 × 샴페인 골드 (합격 기준본)
    - THEME_B_MAGAZINE (#103340·case5·case8): 밝은 웜아이보리 매거진 × 딥 포레스트 그린 × 바우처·표(Table) · 아웃라인 원형 아이콘
    - THEME_C_HOLIDAY (#103341·case6·case9): 홀리데이 딥 레드 × 순백 카드뉴스 × 16:9 중앙 포토카드 × 56px 채움형 빅원형 아이콘
    - 사람 모델: p0(첫 페이지 9종) 전용 / 상세 p1~p5 모델 0% · AI 가짜 오피스 사진 0%
    """
    contact = manifest.get("contact") or {}
    phone = str(contact.get("phone", "")).strip()

    def fmt_cta(role_suffix: str = "위촉담당자") -> str:
        if phone and role_suffix:
            return f"지원 문의  {phone} · {role_suffix}"
        if phone:
            return f"지원 문의  {phone}"
        return f"지원 문의 · {role_suffix or '위촉담당자'}"

    cta_staff = fmt_cta("위촉담당자")
    specs: Dict[str, Dict[str, Any]] = {}

    # ── 9종 p0 메인 커버 포스터 (각 테마별 스튜디오 모델 · 72~92px 홍보 포스터 대형 타이포) ────
    specs["case1_p0.jpg"] = {
        "file": "case1_p0.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p0_promo_model",
        "asset": _theme_asset("case1_p0.jpg", "p0"),
        "badge_left": "라이나생명 OB채널 · 라이나원(직영)",
        "notice_no": notice_no,
        "kicker": "27년 1월 프로신입 특별 정착",
        "hero_lines": ["프로신입 전직소득 지원", "최대 1,600만"],
        "mega_px": 84,
        "sub_line": "월 150만 보장(월 1건·조건 충족 시) · 교육비 200만(교육이수·1차월 지급, 조건 충족 시)",
        "kpi_badges": [
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
            {"label": "전직소득 구간별", "value": "최대 1,600만"},
        ],
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "교육비 200만원 지급", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "프로신입 월 150만 보장", "text": "1~12차월 보장(월 1건 이상·조건 충족 시) · 전직소득 최대 1,600만원", "icon": "shield"},
            {"pill": "03", "badge": "7차월 보너스 & 추천", "text": "연속달성 최대 200만 (조건 충족 시) · 지인추천 프로신입 90만 / 경력 40만", "icon": "gift"},
            {"pill": "04", "badge": "경력 6,000% & 직영 DB", "text": "1차년 50% + 2차년 350% + 3차년 100% · 동의콜·미체결 DB 100% 배정", "icon": "award"},
        ],
        "highlight_box": "광화문 라이나타워 7층 · 10:00~17:30 중심 영업 (유사시 재택 가능)",
        "cta": cta_staff,
    }

    specs["case2_p0.jpg"] = {
        "file": "case2_p0.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p0_promo_model",
        "asset": _theme_asset("case2_p0.jpg", "p0"),
        "badge_left": "라이나생명 OB채널 · 27년 1월 경력 위촉",
        "notice_no": notice_no,
        "kicker": "생·손보 경력자 특별 시책",
        "hero_lines": ["1~3차년 생·손보 경력 우대", "총 6,000%!"],
        "mega_px": 90,
        "sub_line": "1차년 매월 50% · 2차년 350% · 3차년 100% + 직영 미체결 DB 배정",
        "kpi_badges": [
            {"label": "1~3차년 경력 우대", "value": "총 6,000%"},
            {"label": "1차년 매월 지급", "value": "MMP 50%"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "1차년 매월 50% (연 600%)", "text": "실적 1~12차월 매월 정착 우대 · 2차년 350% + 3차년 100%", "icon": "award"},
            {"pill": "02", "badge": "교육비 200만원 지급", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "03", "badge": "프로신입 월 150만 보장", "text": "월 1건 이상·조건 충족 시 보장수당 + 전직소득 최대 1,600만원", "icon": "shield"},
            {"pill": "04", "badge": "지인추천 & 미체결 DB", "text": "지인추천 프로신입 90만 / 경력 40만 · 직영 동의콜 DB 100% 배정", "icon": "gift"},
        ],
        "highlight_box": "생·손보 경력 총 6,000% 우대  |  동의콜·미체결 DB 100% 배정",
        "cta": cta_staff,
    }

    specs["case3_p0.jpg"] = {
        "file": "case3_p0.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p0_promo_model",
        "asset": _theme_asset("case3_p0.jpg", "p0"),
        "badge_left": "라이나원(직영) IMC센터 · 주 5일 영업",
        "notice_no": notice_no,
        "kicker": "아침 여유 · 광화문 주 5일!",
        "hero_lines": ["라이나원 영업 타임", "10:00~17:30"],
        "mega_px": 78,
        "sub_line": "센터 운영시간 내 활동 · 광화문 라이나타워 7층 · 직영 DB 배정",
        "kpi_badges": [
            {"label": "주 5일 영업", "value": "10시~17시30분"},
            {"label": "지인영업 부담 ZERO", "value": "직영DB 100%"},
        ],
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "주 5일 영업", "text": "10:00~17:30 중심 활동 · 광화문 7층 · 유사시 재택 가능", "icon": "clock"},
            {"pill": "02", "badge": "교육비 200만원 지급", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "03", "badge": "프로신입 월 150만 보장", "text": "월 1건 이상·조건 충족 시 보장수당 + 전직소득 최대 1,600만원", "icon": "shield"},
            {"pill": "04", "badge": "경력 6,000% & 직영 DB", "text": "1~3차년 총 6,000%(50%+350%+100%) · 동의콜·미체결 DB 배정", "icon": "award"},
        ],
        "highlight_box": "광화문 라이나타워 7층 · 10:00~17:30 중심 영업 (유사시 재택 가능)",
        "cta": cta_staff,
    }

    specs["case4_p0.jpg"] = {
        "file": "case4_p0.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p0_promo_model",
        "asset": _theme_asset("case4_p0.jpg", "p0"),
        "badge_left": "라이나원(직영) · 1월 프로신입 위촉",
        "notice_no": notice_no,
        "kicker": "보험 처음이어도 걱정 ZERO!",
        "hero_lines": ["월 1건만 계약해도 보장!", "월 150만원!"],
        "mega_px": 84,
        "sub_line": "1~12차월 보장(월 1건 이상·일정 조건 충족 시) + 전직소득 최대 1,600만원",
        "kpi_badges": [
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
            {"label": "전직 소득 증빙 시", "value": "최대 1,600만"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "교육비 · 신입 정착", "text": "교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "1~12차월 보장수당", "text": "월 1건 이상 계약 시 월 150만원 보장수당 (일정 조건 충족 시)", "icon": "shield"},
            {"pill": "03", "badge": "전직 소득 증빙 지원", "text": "1·2차월 구간별 최대 1,600만원 분할 지원 (증빙 불가 시 최소 280만원)", "icon": "award"},
            {"pill": "04", "badge": "연속 달성 추가 보너스", "text": "1~6차월 연속 달성 시 7차월 최대 200만원 추가 (조건 충족 시)", "icon": "gift"},
        ],
        "highlight_box": "지인추천 프로신입 90만 / 경력 40만  |  본사 직영 DB 100% 배정",
        "cta": cta_staff,
    }

    specs["case5_p0.jpg"] = {
        "file": "case5_p0.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p0_promo_model",
        "asset": _theme_asset("case5_p0.jpg", "p0"),
        "badge_left": "라이나생명 OB채널 · 27년 1월 VIP 경력",
        "notice_no": notice_no,
        "kicker": "생·손보 경력 위촉자 특별 우대",
        "hero_lines": ["VIP 장기 정착 특별 우대!", "경력 6,000%"],
        "mega_px": 84,
        "sub_line": "1~3차년 연속 정착 시책 + 지점 검증 DB 100% 배정",
        "kpi_badges": [
            {"label": "1~3차년 경력 우대", "value": "총 6,000%"},
            {"label": "1차년 매월(연 600%)", "value": "MMP 50%"},
        ],
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "1차년 매월 50% 지급", "text": "실적 1~12차월 → 2~13차월 매월 50% 정착 우대 (연 600%)", "icon": "award"},
            {"pill": "02", "badge": "2~3차년 장기 정착", "text": "2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000% 우대", "icon": "spark"},
            {"pill": "03", "badge": "체계적 영업시스템", "text": "법인폰 · 말하는TM · 보이는TM 지원 및 직영 검증 DB 100% 배정", "icon": "headset"},
            {"pill": "04", "badge": "교육비 · 지인 추천", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 추천 90만/40만", "icon": "book"},
        ],
        "highlight_box": "말하는TM · 보이는TM · 법인폰 지원  |  직영 검증 DB 100% 배정",
        "cta": cta_staff,
    }

    specs["case6_p0.jpg"] = {
        "file": "case6_p0.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p0_promo_model",
        "asset": _theme_asset("case6_p0.jpg", "p0"),
        "badge_left": "라이나원(직영) 광화문 · 주 5일 영업",
        "notice_no": notice_no,
        "kicker": "아침 여유와 저녁이 있는 영업",
        "hero_lines": ["주 5일 영업 · 유사시 재택!", "10:00~17:30"],
        "mega_px": 78,
        "sub_line": "센터 운영시간 내 활동 · 광화문 라이나타워 7층 · DB 지원",
        "kpi_badges": [
            {"label": "센터 운영시간 내 활동", "value": "10시~17시30분"},
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "주 5일 영업", "text": "10:00~17:30 중심 영업 (주 5일 · 유사시 재택영업 가능)", "icon": "clock"},
            {"pill": "02", "badge": "본사 직영 DB 배정", "text": "검증된 동의콜·미체결 DB 100% 본사 제공 (지인 영업 부담 ZERO)", "icon": "headset"},
            {"pill": "03", "badge": "프로신입 정착지원", "text": "월 150만 보장(월 1건 이상·조건 충족 시) + 최대 1,600만원 정착지원", "icon": "shield"},
            {"pill": "04", "badge": "교육비 · 경력 우대", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 경력 총 6,000%", "icon": "book"},
        ],
        "highlight_box": "광화문 7층 영업 · 지인 영업 부담 ZERO · 직영 DB 100% 배정",
        "cta": cta_staff,
    }

    specs["case7_p0.jpg"] = {
        "file": "case7_p0.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p0_promo_model",
        "asset": _theme_asset("case7_p0.jpg", "p0"),
        "badge_left": "라이나원(직영) · 1월 커리어 전환 위촉",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 · 교육 경력자 환영!",
        "hero_lines": ["전직 소득 증빙 시 지원", "최대 1,600만"],
        "mega_px": 84,
        "sub_line": "타 업종 상담·세일즈 경력자도 체계적 교육으로 안착 가능",
        "kpi_badges": [
            {"label": "전직 소득 구간별", "value": "최대 1,600만"},
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "교육비 · 신입 정착", "text": "교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "1~2차월 전직 지원", "text": "전직소득 구간별 280만원 ~ 최대 1,600만원 정착지원 (1·2차월 분할)", "icon": "award"},
            {"pill": "03", "badge": "1~12차월 보장수당", "text": "월 1건 이상·조건 충족 시 월 150만원 보장수당 + 7차월 최대 200만원", "icon": "shield"},
            {"pill": "04", "badge": "경력 6,000% & 추천", "text": "경력 위촉 시 1~3차년 총 6,000% · 지인추천 프로신입 90만 / 경력 40만", "icon": "gift"},
        ],
        "highlight_box": "광화문 라이나타워 7층 · 10:00~17:30 중심 영업 (유사시 재택 가능)",
        "cta": cta_staff,
    }

    specs["case8_p0.jpg"] = {
        "file": "case8_p0.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p0_promo_model",
        "asset": _theme_asset("case8_p0.jpg", "p0"),
        "badge_left": "27년 1월 위촉 특별 프로모션",
        "notice_no": notice_no,
        "kicker": "1월 위촉 차수 집중 지원",
        "hero_lines": ["경력 6,000% 동시 혜택!", "최대 1,600만"],
        "mega_px": 84,
        "sub_line": "신입 · 프로신입 · 경력 위촉자 전 분야 맞춤 정착 지원",
        "kpi_badges": [
            {"label": "프로신입 정착지원", "value": "최대 1,600만"},
            {"label": "경력 1~3차년 우대", "value": "총 6,000%"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 200만원", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "신입 · 연속 보너스", "text": "4·7차월 분할 지원 · 1~6차월 연속 달성 시 7차월 최대 200만 (조건 충족 시)", "icon": "shield"},
            {"pill": "03", "badge": "프로신입 보장수당", "text": "월 1건 이상·조건 충족 시 월 150만원 보장 + 전직소득 최대 1,600만", "icon": "award"},
            {"pill": "04", "badge": "경력 6,000% · 추천", "text": "1~3차년 총 6,000%(50%+350%+100%) · 지인추천 90만 / 40만", "icon": "gift"},
        ],
        "highlight_box": "1월 위촉 차수 집중 지원  |  신입 · 프로신입 · 경력 전 부문 동시 적용",
        "cta": cta_staff,
    }

    specs["case9_p0.jpg"] = {
        "file": "case9_p0.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p0_promo_model",
        "asset": _theme_asset("case9_p0.jpg", "p0"),
        "badge_left": "라이나원(직영) IMC센터 · DB 전액 지원",
        "notice_no": notice_no,
        "kicker": "지인 영업 NO! 고객 발굴 걱정 ZERO!",
        "hero_lines": ["동의콜 · 미체결 100% 제공", "직영DB 100%"],
        "mega_px": 78,
        "sub_line": "검증된 가망고객 DB에 집중하는 고효율 아웃바운드 영업",
        "kpi_badges": [
            {"label": "지인 영업 부담 ZERO", "value": "직영DB 100%"},
            {"label": "경력 1~3차년 우대", "value": "총 6,000%"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "매일 검증 DB 100% 배정", "text": "동의콜 · 미체결 · 기계약 가망고객 DB 무료 공급으로 상담 집중", "icon": "headset"},
            {"pill": "02", "badge": "경력 총 6,000% 우대", "text": "1차년 매월 50%(600%) + 2차년 350% + 3차년 100% 장기 정착 시책", "icon": "award"},
            {"pill": "03", "badge": "교육비 · 신입 정착", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "04", "badge": "프로신입 월 150만 보장", "text": "월 1건 이상·조건 충족 시 보장수당 + 전직소득 증빙 시 최대 1,600만", "icon": "shield"},
        ],
        "highlight_box": "지인영업 ZERO · 검증 DB 100% 배정  |  광화문 라이나타워 7층",
        "cta": cta_staff,
    }

    # ── 그룹 1 상세 p1~p5 (THEME_A_EMERALD · 인물 0% · 대형 홍보 타이포 · 통일 테두리 프레임) ──
    specs["case1_p1.jpg"] = {
        "file": "case1_p1.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p1_timeline",
        "asset": _theme_asset("case1_p1.jpg", "p1"),
        "badge_left": "생보 OB채널 · 27년 1월 프로신입 위촉",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 · 교육 경력자 위촉 안내",
        "hero_lines": ["라이나의 프로신입으로", "새로운 도전 시작!"],
        "sub_line": "전화응대 경험과 커뮤니케이션 역량을 가진 분과 함께합니다",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "STEP 01 · 교육비", "big": "200만원", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "STEP 02 · 1~2차월", "big": "최대 1,600만", "text": "전직소득 구간별 분할 지급 (증빙 불가 시 최소 280만원 지원)", "icon": "award"},
            {"pill": "STEP 03 · 1~12차월", "big": "월 150만원", "text": "월 1건 이상·조건 충족 시 보장수당 지급", "icon": "shield"},
            {"pill": "STEP 04 · 7차월", "big": "최대 200만", "text": "1~6차월 연속 달성 시 7차월 추가 보너스 지급 (조건 충족 시)", "icon": "spark"},
        ],
        "highlight_box": "경력 위촉 시 1~3차년 총 6,000% · 지인추천 프로신입 90만원 / 경력 40만원",
        "cta": cta_staff,
    }

    specs["case1_p2.jpg"] = {
        "file": "case1_p2.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p2_qna_frame",
        "asset": _theme_asset("case1_p2.jpg", "p2"),
        "badge_left": "[직영] 라이나ONE IMC센터 Q&A 안내",
        "notice_no": notice_no,
        "kicker": "27년 1월 리쿠르팅 핵심 팩트",
        "hero_lines": ["생·손보 경력 & 신입", "라이나원 직영 위촉!"],
        "sub_line": "본사 제공 미체결DB · 마케팅동의 DB 전폭 지원",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q1. 초기 교육비와 신입·프로신입 정착 지원 기준은?", "big": "최대 1,600만", "text": "A. 교육비 200만원(교육이수 및 위촉 후 1차월 지급, 일정 조건 충족 시), 신입 200~280만 / 프로신입 월 150만원 보장(월 1건·조건 충족 시)+최대 1,600만 지원."},
            {"badge": "Q2. 생·손보 경력 위촉자 및 추천 프로모션은?", "big": "총 6,000%", "text": "A. 경력 총 6,000%(1차년 50% · 2차년 350% · 3차년 100%) 장기 정착 우대와 지인추천 90만/40만이 적용됩니다."},
            {"badge": "Q3. 영업지 위치와 활동시간 운영 방식은?", "big": "주 5일 영업", "text": "A. 광화문 라이나타워 7층(삼봉로 48, 청진동 188)에서 10:00~17:30 중심 영업으로 운영됩니다(센터 운영시간 내 활동 · 유사시 재택 가능)."},
        ],
        "highlight_box": "지인영업 ZERO · 검증된 동의콜·미체결 DB 100% 무상 배정",
        "cta": cta_staff,
    }

    specs["case1_p3.jpg"] = {
        "file": "case1_p3.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p3_dark_bignum",
        "asset": _theme_asset("case1_p3.jpg", "p3"),
        "badge_left": "라이나ONE · 정착 지원 & 경력 시책",
        "notice_no": notice_no,
        "kicker": "신입부터 경력까지 압도적 정착 혜택",
        "hero_lines": ["프로신입 정착지원금", "빅넘버 상세 안내!"],
        "sub_line": "교육비(교육이수·위촉 후 1차월 지급) 및 수당은 일정 조건 충족 시 지급됩니다",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"tag": "프로신입 · 전직소득 구간별 지원", "num": "최대 1,600만", "sub": "월 150만 보장(월 1건·조건 충족 시)  |  경력 1~3차년 총 6,000%", "px": 106},
        ],
        "cards": [
            {"badge": "신입 교육비 지급", "big": "200만원", "sub": "교육이수·위촉 후 1차월 지급 (조건 충족 시)", "icon": "book"},
            {"badge": "신입 정착지원비", "big": "200~280만", "sub": "4·7차월 분할 지급 (조건 충족 시)", "icon": "shield"},
            {"badge": "프로신입 보장수당", "big": "월 150만원", "sub": "월 1건 이상·조건 충족 시 + 7차월 200만", "icon": "award"},
            {"badge": "경력 · 추천 우대", "big": "6,000%", "sub": "50%+350%+100% · 추천 90만 / 40만", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case1_p4.jpg"] = {
        "file": "case1_p4.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p4_summary_frame",
        "asset": _theme_asset("case1_p4.jpg", "p4"),
        "badge_left": "라이나생명 · 27년 1월 위촉 요약",
        "notice_no": notice_no,
        "kicker": "한눈에 보는 라이나원 직영 위촉 조건",
        "hero_lines": ["프로신입 최대 1,600만", "경력 총 6,000% 요약!"],
        "sub_line": "지점 제공 미체결동의 · 마케팅동의 DB로 안정적 영업 활동",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 & 정착", "big": "200만원", "text": "신입 교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "프로신입 · 경력 우대", "big": "1,600만", "text": "프로신입 월 150만원 보장(월 1건 이상·조건 충족 시) + 최대 1,600만원 / 경력 총 6,000%", "icon": "award"},
            {"pill": "03", "badge": "광화문 직영 영업지", "big": "7F 센터", "text": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터", "icon": "building"},
            {"pill": "04", "badge": "영업 활동시간", "big": "주5일 영업", "text": "10:00~17:30 중심 영업 (센터 운영시간 내 활동 · 유사시 재택영업 가능)", "icon": "clock"},
        ],
        "highlight_box": "프로신입 최대 1,600만  |  경력 총 6,000%  |  월 150만 보장(조건 충족 시)",
        "cta": cta_staff,
    }

    specs["case1_p5.jpg"] = {
        "file": "case1_p5.jpg",
        "theme": "THEME_A_EMERALD",
        "template": "p5_infra_frame",
        "asset": _theme_asset("case1_p5.jpg", "p5"),
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "위촉 설계사를 위한 최첨단 인프라",
        "hero_lines": ["최첨단 TM 영업시스템", "센터 인프라 · 7층"],
        "sub_line": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 직영 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "big": "TM 풀세트", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "big": "재택 가능", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 편의시설", "icon": "building"},
            {"badge": "투명한 정착·수수료 체계", "big": "최대 1,600만", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "location_bar": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 · 광화문역 도보 5분",
        "cta": cta_staff,
    }

    # ── 그룹 2 상세 p1~p5 (THEME_B_MAGAZINE · 밝은 웜아이보리 매거진 · 바우처/표 · 아웃라인 원형 아이콘) ─
    specs["case2_p1.jpg"] = {
        "file": "case2_p1.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p1_timeline",
        "asset": _theme_asset("case2_p1.jpg", "p1"),
        "badge_left": "라이나생명 OB채널 · 27년 1월 경력 위촉",
        "notice_no": notice_no,
        "kicker": "생·손보 경력 & 프로신입 로드맵",
        "hero_lines": ["경력 6,000%·1,600만", "단계별 정착 로드맵!"],
        "sub_line": "전직소득 구간별 지원 + 1~3차년 장기 경력 우대 동시 적용",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "STEP 01 · 교육비", "big": "200만원", "text": "신입 교육비 200만: 교육이수·위촉 후 1차월 지급(조건 충족 시)", "icon": "book"},
            {"pill": "STEP 02 · 1~2차월", "big": "최대 1,600만", "text": "전직소득 증빙 시 분할 지급 (증빙 불가 시 최소 280만원 지원)", "icon": "award"},
            {"pill": "STEP 03 · 1~12차월", "big": "월 150만원", "text": "월 1건 이상·조건 충족 시 보장수당 지급", "icon": "shield"},
            {"pill": "STEP 04 · 1~3차년", "big": "총 6,000%", "text": "1차년 50% + 2차년 350% + 3차년 100% 장기 경력 정착 우대", "icon": "spark"},
        ],
        "highlight_box": "생·손보 경력 총 6,000% · 광화문 라이나타워 7층 중심 영업",
        "cta": cta_staff,
    }

    specs["case2_p2.jpg"] = {
        "file": "case2_p2.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p2_qna_frame",
        "asset": _theme_asset("case2_p2.jpg", "p2"),
        "badge_left": "라이나ONE · 경력 위촉 Q&A 팩트체크",
        "notice_no": notice_no,
        "kicker": "경력 · 상담 위촉자가 가장 많이 묻는 질문",
        "hero_lines": ["가장 많이 묻는 질문", "핵심 3가지 팩트체크"],
        "sub_line": "지인영업 부담 없는 본사 직영 미체결 DB · 체계적 온보딩 지원",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q. 생·손보 경력자 6,000% 시책은 어떻게 적용되나요?", "big": "총 6,000%", "text": "A. 1차년 매월 50%(연 600%) + 2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000% 우대가 적용됩니다."},
            {"badge": "Q. 초기 정착과 교육비 지원이 있나요?", "big": "최대 1,600만", "text": "A. 교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시), 신입 200~280만, 프로신입 월 150만 보장(조건 충족 시)·최대 1,600만원이 지원됩니다."},
            {"badge": "Q. 지인영업 없이 직영 DB만으로도 충분한가요?", "big": "직영DB 100%", "text": "A. 지인영업 ZERO! 미체결동의·마케팅동의·기계약 등 100% 직영 DB와 말하는TM·보이는TM이 완비되어 있습니다."},
        ],
        "highlight_box": "10:00~17:30 중심 활동 · 유사시 재택영업 가능",
        "cta": cta_staff,
    }

    specs["case2_p3.jpg"] = {
        "file": "case2_p3.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p3_dark_bignum",
        "asset": _theme_asset("case2_p3.jpg", "p3"),
        "badge_left": "라이나ONE · 27년 1월 경력 특별 시책",
        "notice_no": notice_no,
        "kicker": "첫 달부터 3차년까지 압도적 경력 우대",
        "hero_lines": ["생·손보 경력 위촉자", "장기 정착 빅넘버 시책!"],
        "sub_line": "광화문 라이나타워 7층 · 미체결동의 DB · 마케팅동의 DB 100% 배정",
        "big_numbers": [
            {"tag": "생·손보 경력 1~3차년 우대", "num": "총 6,000%", "sub": "1차년 매월 50% + 2차년 350% + 3차년 100%  |  최대 1,600만 지원", "px": 112},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "1차년 · 매월 지급", "big": "MMP 50%", "sub": "실적 1~12차월 매월 지급 (연 600%)", "icon": "award"},
            {"badge": "2~3차년 · 장기 정착", "big": "350%+100%", "sub": "2차년 4,200% · 3차년 1,200% 우대", "icon": "spark"},
            {"badge": "프로신입 · 교육비", "big": "월 150만원", "sub": "월 1건·조건 충족 시 · 교육비 200만(교육이수·1차월 지급, 조건 충족 시)", "icon": "shield"},
            {"badge": "지인추천 · 직영DB", "big": "최대 90만", "sub": "프로신입 90만·경력 40만 · DB 100%", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case2_p4.jpg"] = {
        "file": "case2_p4.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p4_summary_frame",
        "asset": _theme_asset("case2_p4.jpg", "p4"),
        "badge_left": "라이나생명 · 27년 1월 경력 위촉 요약",
        "notice_no": notice_no,
        "kicker": "생·손보 경력 및 신입 통합 안내",
        "hero_lines": ["생·손보 경력 총 6,000%", "직영 DB · 광화문 7층!"],
        "sub_line": "미체결동의 DB · 마케팅동의 DB 무상 배정으로 영업 효율 극대화",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 지급기준", "big": "200만원", "text": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "02", "badge": "프로신입 & 경력 시책", "big": "6,000%", "text": "신입 200~280만 / 프로신입 월 150만 보장(월 1건 이상·조건 충족 시) + 최대 1,600만 / 경력 6,000%", "icon": "award"},
            {"pill": "03", "badge": "영업지 위치 안내", "big": "7F 센터", "text": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터", "icon": "building"},
            {"pill": "04", "badge": "활동시간 운영", "big": "주5일 영업", "text": "10:00~17:30 중심 영업 (센터 운영시간 내 활동 · 유사시 재택 가능)", "icon": "clock"},
        ],
        "highlight_box": "1차년 50% · 2차년 350% · 3차년 100%  |  지인추천 90만·40만",
        "cta": cta_staff,
    }

    specs["case2_p5.jpg"] = {
        "file": "case2_p5.jpg",
        "theme": "THEME_B_MAGAZINE",
        "template": "p5_infra_frame",
        "asset": _theme_asset("case2_p5.jpg", "p5"),
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "위촉 파트너 중심 영업 지원",
        "hero_lines": ["최첨단 영업지원 시스템", "센터 편의·영업 인프라"],
        "sub_line": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "big": "TM 풀세트", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "big": "재택 가능", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 이용", "icon": "building"},
            {"badge": "안정적 · 높은 수수료 체계", "big": "총 6,000%", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "location_bar": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 · 광화문역 도보 5분",
        "cta": cta_staff,
    }

    # ── 그룹 3 상세 p1~p5 (THEME_C_HOLIDAY · 홀리데이 레드×순백 카드뉴스 · 56px 채움형 빅원형 아이콘) ─
    specs["case3_p1.jpg"] = {
        "file": "case3_p1.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p1_timeline",
        "asset": _theme_asset("case3_p1.jpg", "p1"),
        "badge_left": "27년 1월 라이나ONE 주 5일 영업 위촉",
        "notice_no": notice_no,
        "kicker": "여유롭게 시작하는 광화문 영업",
        "hero_lines": ["10:00~17:30 중심 영업", "광화문 주 5일 운영!"],
        "sub_line": "여유로운 영업활동과 든든한 초기 정착 지원을 함께 누려보세요",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "10:00 시작", "big": "10시~17시30", "text": "10:00~17:30 중심 영업 (센터 운영시간 내 활동 · 유사시 재택 가능)", "icon": "clock"},
            {"pill": "혜택 01", "big": "월 150만원", "text": "월 1건만 계약해도 월 150만원 보장수당 (일정 조건 충족 시) + 최대 1,600만", "icon": "shield"},
            {"pill": "혜택 02", "big": "200만원", "text": "교육비 200만원은 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "혜택 03", "big": "최대 1,600만", "text": "신입 200~280만 · 7차월 최대 200만 (조건 충족 시) · 추천 90만/40만", "icon": "award"},
        ],
        "highlight_box": "지인영업 ZERO · 검증된 동의콜·미체결 DB 100% 본사 무상 배정",
        "cta": cta_staff,
    }

    specs["case3_p2.jpg"] = {
        "file": "case3_p2.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p2_qna_frame",
        "asset": _theme_asset("case3_p2.jpg", "p2"),
        "badge_left": "라이나ONE · 여유로운 영업 Q&A",
        "notice_no": notice_no,
        "kicker": "일과 삶의 균형을 지키는 주 5일 영업",
        "hero_lines": ["10:00~17:30 중심 영업", "광화문 주 5일 운영!"],
        "sub_line": "혼잡한 시간대를 피해서 여유롭게 시작하는 영업 · 광화문 라이나타워 7층",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q. 하루 활동 시간은 어떻게 운영되나요?", "big": "10시~17시30", "text": "A. 10:00~17:30 중심 영업 (1·5호선 광화문역 도보 5분 · 유사시 재택영업 가능)."},
            {"badge": "Q. 본사 지원 DB와 영업 시스템은 어떤가요?", "big": "직영DB 100%", "text": "A. 동의콜·미체결 DB 100% 무상 배정과 법인폰 · 말하는TM · 보이는TM을 전폭 지원합니다."},
            {"badge": "Q. 신입 교육비와 프로신입 · 경력 혜택은?", "big": "총 6,000%", "text": "A. 교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시), 월 150만 보장(조건 충족 시)+최대 1,600만, 경력 총 6,000%가 적용됩니다."},
        ],
        "highlight_box": "신입 교육비 200만(교육이수·1차월 지급, 조건 충족 시) · 월 150만 보장(조건 충족 시) · 총 6,000%",
        "cta": cta_staff,
    }

    specs["case3_p3.jpg"] = {
        "file": "case3_p3.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p3_dark_bignum",
        "asset": _theme_asset("case3_p3.jpg", "p3"),
        "badge_left": "이런 분께 딱 맞는 라이나ONE 위촉",
        "notice_no": notice_no,
        "kicker": "지인 영업 부담 ZERO · 본사 직영 DB 100%",
        "hero_lines": ["동의콜 · 미체결 DB만으로", "고효율 아웃바운드 영업!"],
        "sub_line": "100% 본사 직영 동의콜·미체결·기계약 DB만으로 가망고객 상담",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"tag": "본사 직영 가망고객 100% 무료 공급", "num": "지인영업 0%", "sub": "동의콜 · 미체결 DB 100% 배정  |  경력 1~3차년 총 6,000% 우대", "px": 106},
        ],
        "cards": [
            {"badge": "직영 DB 제공", "big": "DB 100%", "sub": "미체결동의·마케팅동의·기계약 무료 배정", "icon": "headset"},
            {"badge": "신입 교육비", "big": "200만원", "sub": "교육이수·위촉 후 1차월 지급 (조건 충족 시)", "icon": "book"},
            {"badge": "주 5일 영업", "big": "10시 시작", "sub": "10:00~17:30 중심 영업 · 재택 가능", "icon": "clock"},
            {"badge": "프로신입 · 경력", "big": "1,600만", "sub": "월 150만 보장(월 1건·조건 충족 시) · 경력 6,000%", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case3_p4.jpg"] = {
        "file": "case3_p4.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p4_summary_frame",
        "asset": _theme_asset("case3_p4.jpg", "p4"),
        "badge_left": "27년 1월 라이나생명 리쿠르팅 요약",
        "notice_no": notice_no,
        "kicker": "신입 · 프로신입 · 경력 전 부문 혜택",
        "hero_lines": ["프로신입 · 경력 우대", "광화문 직영 위촉 요약!"],
        "sub_line": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 지급", "big": "200만원", "text": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "02", "badge": "프로신입 · 정착지원", "big": "1,600만", "text": "신입 200~280만 / 월 150만 보장(월 1건 이상·조건 충족 시) + 최대 1,600만", "icon": "shield"},
            {"pill": "03", "badge": "경력 1~3차년 우대", "big": "6,000%", "text": "1차년 50%(600%) + 2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000%", "icon": "award"},
            {"pill": "04", "badge": "광화문 IMC센터", "big": "10시~17:30", "text": "삼봉로 48 라이나타워 7층 · 10:00~17:30 중심 영업 (유사시 재택 가능)", "icon": "building"},
        ],
        "highlight_box": "교육비 200만(교육이수·1차월 지급, 조건 충족 시)  |  최대 1,600만  |  경력 총 6,000%",
        "cta": cta_staff,
    }

    specs["case3_p5.jpg"] = {
        "file": "case3_p5.jpg",
        "theme": "THEME_C_HOLIDAY",
        "template": "p5_infra_frame",
        "asset": _theme_asset("case3_p5.jpg", "p5"),
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "최첨단 영업지원 · 센터 편의시설·영업 인프라",
        "hero_lines": ["최첨단 영업시스템 · 인프라", "투명한 정착·수수료"],
        "sub_line": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "big": "TM 풀세트", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "big": "재택 가능", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 이용", "icon": "building"},
            {"badge": "안정적 · 높은 수수료 체계", "big": "최대 1,600만", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "location_bar": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 · 광화문역 도보 5분",
        "cta": cta_staff,
    }

    return specs


def _base_css(theme: Dict[str, Any]) -> str:
    return f"""
@font-face {{
  font-family: 'NotoKR';
  src: url('file:///C:/Windows/Fonts/NotoSansKR-VF.ttf') format('truetype');
  font-weight: 100 900;
  font-style: normal;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 896px;
  height: 1200px;
  overflow: hidden;
  font-family: {theme['font_body']};
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;
}}
.poster {{
  position: relative;
  width: 896px;
  height: 1200px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.bg-photo {{
  position: absolute;
  inset: 0;
  width: 896px;
  height: 1200px;
  object-fit: cover;
  z-index: 0;
}}
.scrim {{
  position: absolute;
  inset: 0;
  z-index: 1;
}}
.layer {{
  position: relative;
  z-index: 2;
  width: 100%;
  height: 100%;
  padding: 22px 30px 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.topbar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}}
.badge-pill {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 16px 5px 7px;
  border-radius: {theme['radius_pill']};
  background: {theme['badge_bg']};
  border: 1.5px solid {theme['gold_border_strong']};
  color: {theme['gold_bright']};
  font-size: 18px;
  font-weight: 800;
  letter-spacing: -0.3px;
  white-space: nowrap;
  flex-shrink: 0;
  box-shadow: 0 6px 18px rgba(0,0,0,0.28);
  backdrop-filter: blur(10px);
}}
.notice-pill {{
  padding: 8px 16px;
  border-radius: {theme['radius_pill']};
  background: {theme['footer_bg']};
  border: 1.5px solid {theme['gold_border_strong']};
  color: {theme['gold_bright']};
  font-size: 16.5px;
  font-weight: 800;
  letter-spacing: -0.2px;
  white-space: nowrap;
  flex-shrink: 0;
  box-shadow: 0 6px 18px rgba(0,0,0,0.34);
  backdrop-filter: blur(8px);
}}
.edu-strip {{
  width: 100%;
  padding: 9px 16px;
  border-radius: {theme['radius_badge']};
  background: {theme['accent_bg']};
  border: 1.5px solid {theme['gold_bright']};
  color: {theme['ivory_text']};
  text-align: center;
  font-size: 17.5px;
  font-weight: 800;
  letter-spacing: -0.3px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.26);
}}
.cta-bar {{
  width: 100%;
  height: 52px;
  border-radius: {theme['radius_cta']};
  background: {theme['cta_bg']};
  border: 2px solid {theme['cta_border']};
  color: {theme['cta_fg']};
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 24px;
  font-weight: 900;
  letter-spacing: -0.3px;
  box-shadow: 0 10px 26px rgba(0,0,0,0.34);
}}
.cta-bar svg {{ width: 22px; height: 22px; flex-shrink: 0; }}
.legal-footer {{
  width: 100%;
  padding: 11px 18px;
  border-radius: {theme['radius_footer']};
  background: {theme['footer_bg']};
  border: 1.5px solid {theme['gold_border_strong']};
  color: {theme['ivory_text']};
  font-family: 'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
  font-size: 22px;
  font-weight: 700;
  line-height: 1.30;
  letter-spacing: -0.55px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.36);
  backdrop-filter: blur(10px);
}}
.legal-footer p + p {{ margin-top: 2px; }}
.bottom-dock {{
  display: flex;
  flex-direction: column;
  gap: 9px;
  margin-top: auto;
}}
.gold-text {{
  color: {theme['gold_display']};
  text-shadow: 0 3px 0 rgba(0,0,0,0.72), 0 8px 18px rgba(0,0,0,0.84);
}}
.gold-text-mega {{
  color: {theme['gold_display']};
  text-shadow: 0 4px 0 rgba(0,0,0,0.80), 0 12px 24px rgba(0,0,0,0.92);
}}
.num-pop {{
  font-family: {theme['font_display']};
  font-weight: 900;
  font-size: 1.09em;
  letter-spacing: {theme['display_tracking']};
  color: {theme['dark']};
  background: {theme['num_pop_bg']};
  border-bottom: 2px solid {theme['gold_deep']};
  border-radius: 3px;
  padding: 0 1px;
}}
.winter-decor {{
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 2;
}}
.p3-tint {{
  position: absolute;
  inset: 0;
  z-index: 1;
}}
"""


def _winter_svg_decor(theme: Dict[str, Any], mode: str = "p0") -> str:
    if not theme.get("snow_decor"):
        return ""
    sf_lg = """<svg viewBox="0 0 64 64" fill="none" stroke="rgba(255,255,255,0.88)" stroke-width="2.2" stroke-linecap="round"><line x1="32" y1="6" x2="32" y2="58"/><line x1="6" y1="32" x2="58" y2="32"/><line x1="13.6" y1="13.6" x2="50.4" y2="50.4"/><line x1="50.4" y1="13.6" x2="13.6" y2="50.4"/><polyline points="26 12 32 18 38 12"/><polyline points="26 52 32 46 38 52"/><polyline points="12 26 18 32 12 38"/><polyline points="52 26 46 32 52 38"/><circle cx="32" cy="32" r="4.5" fill="rgba(242,210,128,0.85)" stroke="none"/></svg>"""
    star = """<svg viewBox="0 0 32 32" fill="#F2D280"><path d="M16 2 L19.2 12.8 L30 16 L19.2 19.2 L16 30 L12.8 19.2 L2 16 L12.8 12.8 Z"/></svg>"""
    if mode == "p0":
        return f"""
        <div class="winter-decor">
          <div style="position:absolute; top:14px; right:26px; width:74px; height:74px; opacity:0.88; filter:drop-shadow(0 0 10px rgba(242,210,128,0.55));">{sf_lg}</div>
          <div style="position:absolute; top:38px; right:118px; width:46px; height:46px; opacity:0.78;">{sf_lg}</div>
          <div style="position:absolute; top:96px; right:38px; width:24px; height:24px; opacity:0.92;">{star}</div>
          <div style="position:absolute; top:22px; right:196px; width:22px; height:22px; opacity:0.86;">{star}</div>
          <div style="position:absolute; top:20px; left:448px; width:40px; height:40px; opacity:0.65;">{sf_lg}</div>
          <div style="position:absolute; top:76px; left:492px; width:18px; height:18px; opacity:0.80;">{star}</div>
        </div>"""
    return f"""
    <div class="winter-decor">
      <div style="position:absolute; top:28px; left:32px; width:56px; height:56px; opacity:0.82;">{sf_lg}</div>
      <div style="position:absolute; top:30px; right:34px; width:58px; height:58px; opacity:0.82;">{sf_lg}</div>
      <div style="position:absolute; top:94px; left:102px; width:22px; height:22px; opacity:0.88;">{star}</div>
      <div style="position:absolute; top:98px; right:104px; width:22px; height:22px; opacity:0.88;">{star}</div>
      <div style="position:absolute; top:280px; left:16px; width:34px; height:34px; opacity:0.48;">{sf_lg}</div>
      <div style="position:absolute; top:282px; right:18px; width:34px; height:34px; opacity:0.48;">{sf_lg}</div>
    </div>"""


_LINA_LOGO_URI_CACHE: Optional[str] = None


def _get_lina_logo_uri() -> str:
    """Embed official 라이나원.PNG logo as base64 data URI (zero external fallback)."""
    global _LINA_LOGO_URI_CACHE
    if _LINA_LOGO_URI_CACHE is not None:
        return _LINA_LOGO_URI_CACHE
    import base64
    logo_path = os.path.join(BASE_DIR, "라이나원.PNG")
    if not os.path.isfile(logo_path):
        raise FileNotFoundError(f"Missing official logo file: {logo_path}")
    with open(logo_path, "rb") as fp:
        encoded = base64.b64encode(fp.read()).decode("ascii")
    _LINA_LOGO_URI_CACHE = f"data:image/png;base64,{encoded}"
    return _LINA_LOGO_URI_CACHE


def _lina_logo_chip_html(on_dark: bool = True) -> str:
    """Render official LI|NA 라이나ONE brand mark inside top header badges."""
    uri = _get_lina_logo_uri()
    if on_dark:
        return (
            '<span style="display:inline-flex; align-items:center; background:#FFFFFF; '
            'border-radius:999px; padding:3px 10px; flex-shrink:0; line-height:1;">'
            f'<img src="{uri}" alt="라이나원" style="height:20px; width:auto; display:block;" />'
            '</span>'
        )
    return (
        '<span style="display:inline-flex; align-items:center; gap:7px; flex-shrink:0; line-height:1;">'
        f'<img src="{uri}" alt="라이나원" style="height:19px; width:auto; display:block;" />'
        '<span style="width:1.5px; height:14px; background:#C5D4CC; display:inline-block; flex-shrink:0;"></span>'
        '</span>'
    )


def _topbar_html(spec: Dict[str, Any], justify: str = "space-between") -> str:
    notice_val = str(spec.get("notice_no", "") or "").strip()
    eff_justify = "space-between" if notice_val else justify
    notice_html = f'<div class="notice-pill">공고번호 {_esc(notice_val)}</div>' if notice_val else ""
    return f"""
    <div class="topbar" style="justify-content:{eff_justify};">
      <div class="badge-pill">{_lina_logo_chip_html(on_dark=True)}<span>{_esc(spec['badge_left'])}</span></div>
      {notice_html}
    </div>"""


def _bottom_dock_html(spec: Dict[str, Any], phone_svg: Optional[str] = None) -> str:
    lines_html = "".join(f"<p>{_esc(line)}</p>" for line in MANDATORY_FOOTER_LINES)
    p_svg = phone_svg or SVGS['phone']
    return f"""
    <div class="bottom-dock">
      <div class="cta-bar">
        {p_svg}
        <span>{_esc(spec['cta'])}</span>
      </div>
      <div class="legal-footer">{lines_html}</div>
    </div>"""


def _magazine_common_css(theme: Dict[str, Any]) -> str:
    return Template("""
@font-face {
  font-family: 'NotoKR';
  src: url('file:///C:/Windows/Fonts/NotoSansKR-VF.ttf') format('truetype');
  font-weight: 100 900;
  font-style: normal;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 896px;
  height: 1200px;
  overflow: hidden;
  background: #FAF7F0;
  color: #0E2D22;
  font-family: 'NotoKR', 'Malgun Gothic', sans-serif;
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;
}
.poster { position: relative; width: 896px; height: 1200px; overflow: hidden; background: #FAF7F0; display: flex; flex-direction: column; }
.bg-photo { position: absolute; inset: 0; width: 896px; height: 1200px; object-fit: cover; object-position: center top; z-index: 0; }
.scrim { position: absolute; inset: 0; z-index: 1; background: linear-gradient(180deg, rgba(250,247,240,0.0) 0%, rgba(250,247,240,0.0) 20%, rgba(250,247,240,0.92) 33%, #FAF7F0 45%); }
.layer { position: relative; z-index: 2; width: 100%; height: 100%; padding: 20px 28px 15px; display: flex; flex-direction: column; justify-content: space-between; }
.mag-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; border-bottom: 2px solid #134E3A; padding-bottom: 9px; }
.mag-issue { display: inline-flex; align-items: center; gap: 7px; font-size: 16px; font-weight: 800; color: #134E3A; background: #FFFFFF; border: 1.5px solid #134E3A; border-radius: 999px; padding: 4px 13px 4px 10px; white-space: nowrap; flex-shrink: 0; }
.mag-issue svg { width: 16px; height: 16px; color: #134E3A; }
.mag-notice { font-size: 14.5px; font-weight: 800; color: #FFFFFF; background: #134E3A; border: 1.5px solid #134E3A; border-radius: 999px; padding: 5px 13px; white-space: nowrap; flex-shrink: 0; }
.mag-voucher-strip { display: flex; align-items: center; gap: 12px; background: #FFFFFF; border: 2px dashed #A82435; border-radius: 12px; padding: 8px 14px; color: #0E2D22; font-size: 17px; font-weight: 800; }
.mag-stub { background: #A82435; color: #FFFFFF; font-size: 13.5px; font-weight: 900; padding: 4px 10px; border-radius: 6px; letter-spacing: 0.03em; flex-shrink: 0; }
.mag-circle-ico { width: 42px; height: 42px; border-radius: 50%; border: 2px solid #134E3A; background: transparent; color: #134E3A; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }
.mag-circle-ico svg { width: 21px; height: 21px; }
.num-pop { font-weight: 900; color: #134E3A; background: rgba(19,78,58,0.11); border-bottom: 2px solid #134E3A; border-radius: 3px; padding: 0 2px; }
.bottom-dock { display: flex; flex-direction: column; gap: 8px; margin-top: auto; }
.cta-bar { width: 100%; height: 50px; border-radius: 12px; background: #134E3A; border: 2px solid #134E3A; color: #FFFFFF; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 23px; font-weight: 900; letter-spacing: -0.3px; }
.cta-bar svg { width: 22px; height: 22px; color: #FFFFFF; flex-shrink: 0; }
.legal-footer { width: 100%; padding: 10px 16px; border-radius: 12px; background: #0E2D22; border: 1.5px solid #2C6E58; color: #FFFFFF; font-family: 'NotoKR', 'Malgun Gothic', sans-serif; font-size: 22px; font-weight: 700; line-height: 1.28; letter-spacing: -0.55px; }
.legal-footer p + p { margin-top: 2px; }
""").substitute()


def _render_magazine_html(spec: Dict[str, Any], theme: Dict[str, Any]) -> str:
    tpl = spec["template"]
    asset_uri = _asset_uri(spec["asset"])
    css = _magazine_common_css(theme)
    notice_val = str(spec.get("notice_no", "") or "").strip()
    date_chip = '<div class="mag-issue" style="border-style:dashed; background:rgba(255,255,255,0.94); font-size:13.5px; padding:5px 10px;">LINA ONE · 2027.01</div>'
    if notice_val:
        right_html = f'<div style="display:inline-flex; align-items:center; gap:7px; flex-shrink:0;">{date_chip}<div class="mag-notice">공고번호 {_esc(notice_val)}</div></div>'
    else:
        right_html = date_chip
    top_html = f"""
    <div class="mag-top">
      <div class="mag-issue">{_lina_logo_chip_html(on_dark=False)}<span>{_esc(spec['badge_left'])}</span></div>
      {right_html}
    </div>"""
    dock_html = _bottom_dock_html(spec, phone_svg=SVGS_OUTLINE['phone'])

    if tpl == "p0_promo_model":
        mega_px = min(72, int(spec.get("mega_px", 72)))
        kpis = spec.get("kpi_badges", [])
        vouchers_html = "".join(
            f'<div class="mk-box"><span class="mk-l">{_esc(k["label"])}</span><strong class="mk-v">{_esc(k["value"])}</strong></div>'
            for k in kpis[:2]
        )
        col3_html = "".join(
            f"""<div class="mc-card">
              <div class="mc-head">
                <div class="mag-circle-ico">{SVGS_OUTLINE.get(c.get('icon','check'), SVGS_OUTLINE['check'])}</div>
                <span class="mc-no">NO.{_esc(c['pill'])}</span>
              </div>
              <strong class="mc-title">{_esc(c['badge'])}</strong>
              <div class="mc-rule"></div>
              <p class="mc-txt">{_pop_numbers_html(c['text'])}</p>
            </div>"""
            for c in spec["cards"][:3]
        )
        c4 = spec["cards"][3] if len(spec["cards"]) > 3 else None
        c4_html = (
            f"""<div class="mc4-row">
              <div class="mag-circle-ico" style="width:36px; height:36px;">{SVGS_OUTLINE.get(c4.get('icon','gift'), SVGS_OUTLINE['gift'])}</div>
              <div class="mc4-tag">{_esc(c4['pill'])} · {_esc(c4['badge'])}</div>
              <p>{_pop_numbers_html(c4['text'])}</p>
            </div>"""
            if c4
            else ""
        )
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .bg-p0-photo {{ position: absolute; inset: 0; width: 896px; height: 1200px; object-fit: cover; object-position: left top; z-index: 0; }}
        .hero-right-wrap {{ display: flex; justify-content: flex-end; margin-top: 72px; }}
        .right-editorial {{ width: 486px; display: flex; flex-direction: column; justify-content: center; background: rgba(255,255,255,0.95); border: 2px solid #134E3A; border-radius: 20px; padding: 15px 16px; box-shadow: 0 8px 22px rgba(19,78,58,0.08); }}
        .mag-kicker {{ display: inline-block; align-self: flex-start; background: #A82435; color: #FFFFFF; font-size: 15.5px; font-weight: 800; padding: 5px 14px; border-radius: 999px; margin-bottom: 8px; }}
        .mag-eyebrow {{ font-size: 27px; font-weight: 900; line-height: 1.15; letter-spacing: -0.04em; color: #0E2D22; }}
        .mag-mega {{ display: block; font-size: {mega_px}px; font-weight: 900; line-height: 1.02; letter-spacing: -0.045em; color: #134E3A; margin-top: 3px; white-space: nowrap; }}
        .mag-sub {{ margin-top: 8px; font-size: 14.2px; font-weight: 600; color: #364B41; line-height: 1.36; }}
        .mk-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-top: 12px; }}
        .mk-box {{ background: #FAF7F0; border: 2px dashed #134E3A; border-radius: 12px; padding: 7px 8px; text-align: center; }}
        .mk-l {{ display: block; font-size: 12px; font-weight: 700; color: #4A6358; margin-bottom: 2px; white-space: nowrap; }}
        .mk-v {{ font-size: 20px; font-weight: 900; color: #134E3A; letter-spacing: -0.03em; white-space: nowrap; }}
        .mc-mid {{ display: flex; flex-direction: column; gap: 10px; margin-top: auto; margin-bottom: 10px; }}
        .mc-grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
        .mc-card {{ background: #FFFFFF; border: 1.8px solid #134E3A; border-top: 5px solid #134E3A; border-radius: 14px; padding: 14px 13px; display: flex; flex-direction: column; }}
        .mc-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }}
        .mc-no {{ font-size: 13px; font-weight: 900; color: #A82435; border: 1.5px dashed #A82435; border-radius: 999px; padding: 2px 8px; }}
        .mc-title {{ font-size: 16px; font-weight: 900; color: #0E2D22; letter-spacing: -0.03em; line-height: 1.24; }}
        .mc-rule {{ border-top: 1.5px dashed #C7D4CD; margin: 6px 0; }}
        .mc-txt {{ font-size: 14px; font-weight: 600; color: #263830; line-height: 1.36; }}
        .mc4-row {{ display: flex; align-items: center; gap: 10px; background: #FFFFFF; border: 2px dashed #134E3A; border-radius: 12px; padding: 7px 13px; }}
        .mc4-tag {{ font-size: 14.5px; font-weight: 900; color: #134E3A; white-space: nowrap; flex-shrink: 0; }}
        .mc4-row p {{ font-size: 14px; font-weight: 600; color: #263830; line-height: 1.32; }}
        .mag-hl-line {{ background: #EFEAE0; border: 1.5px solid #134E3A; color: #0E2D22; border-radius: 10px; padding: 7px 14px; text-align: center; font-size: 15.5px; font-weight: 800; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-p0-photo" src="{_esc(asset_uri)}" alt="">
          <div class="layer">
            {top_html}
            <div class="hero-right-wrap">
              <div class="right-editorial">
                <div class="mag-kicker">{_esc(spec['kicker'])}</div>
                <h1><span class="mag-eyebrow">{_esc(spec['hero_lines'][0])}</span><span class="mag-mega">{_esc(spec['hero_lines'][1])}</span></h1>
                <p class="mag-sub">{_esc(spec['sub_line'])}</p>
                <div class="mk-row">{vouchers_html}</div>
              </div>
            </div>
            <div class="mc-mid">
              <div class="mag-voucher-strip"><span class="mag-stub">COUPON</span><span>{_esc(spec['banner_strip'])}</span></div>
              <div class="mc-grid3">{col3_html}</div>
              {c4_html}
              {f'<div class="mag-hl-line">{_esc(hl_box)}</div>' if hl_box else ''}
            </div>
            {dock_html}
          </div>
        </div>"""

    elif tpl in ("p1_timeline", "p4_summary_frame"):
        rows_html = ""
        for idx, c in enumerate(spec["cards"][:4], 1):
            ico_svg = SVGS_OUTLINE.get(c.get("icon", "check"), SVGS_OUTLINE["check"])
            sub_lbl = c.get("pill") or f"0{idx}"
            big_v = c.get("big") or c.get("badge")
            detail_v = c.get("text") or ""
            title_cell = f"{sub_lbl}" if tpl == "p1_timeline" else f"{sub_lbl}. {c['badge']}"
            rows_html += f"""
            <tr>
              <td class="td-step">
                <div class="td-step-wrap">
                  <div class="mag-circle-ico">{ico_svg}</div>
                  <div><strong>{_esc(title_cell)}</strong></div>
                </div>
              </td>
              <td class="td-val">{_esc(big_v)}</td>
              <td class="td-desc">{_pop_numbers_html(detail_v)}</td>
            </tr>"""
        hl_box = spec.get("highlight_box", "")
        col1_hdr = "단계 구분" if tpl == "p1_timeline" else "항목 구분"
        extra_css = f"""
        .mag-head-card {{ margin-top: {theme['head_top_margin']}px; background: #FFFFFF; border: 2px solid #134E3A; border-top: 6px solid #134E3A; border-radius: 14px; padding: 12px 20px; text-align: center; }}
        .mag-h-tag {{ display: inline-block; background: #A82435; color: #FFFFFF; font-size: 15.5px; font-weight: 800; padding: 4px 14px; border-radius: 999px; margin-bottom: 5px; }}
        .mag-h-title {{ font-size: 44px; font-weight: 900; line-height: 1.12; letter-spacing: -0.04em; color: #0E2D22; }}
        .mag-h-sub {{ font-size: 16px; font-weight: 600; color: #4A6358; margin-top: 4px; }}
        .mag-table-wrap {{ flex: 1; display: flex; align-items: stretch; margin: 9px 0; background: #FFFFFF; border: 2px solid #134E3A; border-radius: 14px; overflow: hidden; }}
        .mag-tbl {{ width: 100%; height: 100%; border-collapse: collapse; table-layout: fixed; }}
        .mag-tbl thead th {{ background: #134E3A; color: #FFFFFF; font-size: 16.5px; font-weight: 900; padding: 11px 14px; text-align: left; border-right: 1px solid #2C6E58; }}
        .mag-tbl thead th:last-child {{ border-right: none; }}
        .mag-tbl tbody tr {{ border-top: 1.5px dashed #B5C8BE; }}
        .mag-tbl tbody tr:nth-child(even) {{ background: #FAF7F0; }}
        .td-step {{ width: 225px; padding: 10px 14px; vertical-align: middle; border-right: 1.5px solid #DCE5E0; }}
        .td-step-wrap {{ display: flex; align-items: center; gap: 10px; }}
        .td-step strong {{ font-size: 17px; font-weight: 900; color: #0E2D22; line-height: 1.24; letter-spacing: -0.03em; }}
        .td-val {{ width: 175px; padding: 10px 12px; vertical-align: middle; text-align: center; font-size: 27px; font-weight: 900; color: #134E3A; letter-spacing: -0.04em; border-right: 1.5px solid #DCE5E0; white-space: nowrap; }}
        .td-desc {{ padding: 10px 16px; vertical-align: middle; font-size: 16px; font-weight: 600; color: #263830; line-height: 1.36; }}
        .mag-hl-bar {{ background: #FFFFFF; border: 2px dashed #134E3A; color: #134E3A; border-radius: 12px; padding: 9px 16px; text-align: center; font-size: 17.5px; font-weight: 800; margin-bottom: 8px; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {top_html}
            <div class="mag-head-card">
              <div class="mag-h-tag">{_esc(spec['kicker'])}</div>
              <h1 class="mag-h-title">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
              <p class="mag-h-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="mag-voucher-strip" style="margin-top:8px;"><span class="mag-stub">GUIDE</span><span>{_esc(spec['banner_strip'])}</span></div>
            <div class="mag-table-wrap">
              <table class="mag-tbl">
                <thead><tr><th style="width:225px;">{col1_hdr}</th><th style="width:175px; text-align:center;">핵심 혜택</th><th>세부 지급 · 운영 기준</th></tr></thead>
                <tbody>{rows_html}</tbody>
              </table>
            </div>
            {f'<div class="mag-hl-bar">{_esc(hl_box)}</div>' if hl_box else ''}
            {dock_html}
          </div>
        </div>"""

    elif tpl == "p2_qna_frame":
        qa_html = ""
        for idx, c in enumerate(spec["cards"][:3], 1):
            q_txt = str(c["badge"]).lstrip("Q123. ").strip()
            a_txt = str(c["text"]).lstrip("A. ").strip()
            rstat = str(c.get("big", "") or "").strip()
            qa_html += f"""
            <div class="mv-qa-card">
              <div class="mv-left">
                <div class="mv-q-row">
                  <div class="mag-circle-ico" style="width:38px; height:38px; font-weight:900; font-size:15px;">Q{idx}</div>
                  <strong>{_esc(q_txt)}</strong>
                </div>
                <div class="mv-a-row">
                  <div class="mag-circle-ico" style="width:30px; height:30px; border-color:#A82435; color:#A82435; font-weight:900; font-size:14px;">A</div>
                  <p>{_pop_numbers_html(a_txt)}</p>
                </div>
              </div>
              <div class="mv-stub">
                <span>FACT 0{idx}</span>
                <strong>{_esc(rstat)}</strong>
              </div>
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .mag-head-card {{ margin-top: {theme['head_top_margin']}px; background: #FFFFFF; border: 2px solid #134E3A; border-top: 6px solid #134E3A; border-radius: 14px; padding: 12px 20px; text-align: center; }}
        .mag-h-tag {{ display: inline-block; background: #A82435; color: #FFFFFF; font-size: 15.5px; font-weight: 800; padding: 4px 14px; border-radius: 999px; margin-bottom: 5px; }}
        .mag-h-title {{ font-size: 44px; font-weight: 900; line-height: 1.12; letter-spacing: -0.04em; color: #0E2D22; }}
        .mag-h-sub {{ font-size: 16px; font-weight: 600; color: #4A6358; margin-top: 4px; }}
        .mv-wrap {{ display: flex; flex-direction: column; gap: 10px; flex: 1; justify-content: space-between; margin: 9px 0; }}
        .mv-qa-card {{ flex: 1; display: flex; align-items: stretch; background: #FFFFFF; border: 2px solid #134E3A; border-radius: 14px; overflow: hidden; }}
        .mv-left {{ flex: 1; padding: 12px 16px; display: flex; flex-direction: column; justify-content: center; gap: 8px; }}
        .mv-q-row {{ display: flex; align-items: center; gap: 10px; }}
        .mv-q-row strong {{ font-size: 19px; font-weight: 900; color: #0E2D22; letter-spacing: -0.03em; line-height: 1.24; }}
        .mv-a-row {{ display: flex; align-items: flex-start; gap: 10px; padding-left: 4px; }}
        .mv-a-row p {{ font-size: 16px; font-weight: 600; color: #263830; line-height: 1.36; }}
        .mv-stub {{ width: 198px; border-left: 2px dashed #134E3A; background: #FAF7F0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 10px; text-align: center; flex-shrink: 0; }}
        .mv-stub span {{ font-size: 12.5px; font-weight: 800; color: #A82435; letter-spacing: 0.04em; margin-bottom: 4px; }}
        .mv-stub strong {{ font-size: 28px; font-weight: 900; color: #134E3A; letter-spacing: -0.04em; white-space: nowrap; }}
        .mag-hl-bar {{ background: #FFFFFF; border: 2px dashed #134E3A; color: #134E3A; border-radius: 12px; padding: 9px 16px; text-align: center; font-size: 17px; font-weight: 800; margin-bottom: 8px; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {top_html}
            <div class="mag-head-card">
              <div class="mag-h-tag">{_esc(spec['kicker'])}</div>
              <h1 class="mag-h-title">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
              <p class="mag-h-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="mag-voucher-strip" style="margin-top:8px;"><span class="mag-stub">FACT CHECK</span><span>{_esc(spec['banner_strip'])}</span></div>
            <div class="mv-wrap">{qa_html}</div>
            {f'<div class="mag-hl-bar">{_esc(hl_box)}</div>' if hl_box else ''}
            {dock_html}
          </div>
        </div>"""

    elif tpl == "p3_dark_bignum":
        bns = spec.get("big_numbers", [])
        bn_html = ""
        for b in bns[:1]:
            bn_px = min(98, int(b.get("px", 98)))
            bn_tag = str(b.get("tag", "") or "").strip()
            bn_html += f"""
            <div class="mag-coupon-hero">
              <div class="mc-top-lbl">VOUCHER · {_esc(bn_tag)}</div>
              <strong class="mc-mega-green" style="font-size:{bn_px}px;">{_esc(b['num'])}</strong>
              <span class="mc-mega-sub">{_esc(b['sub'])}</span>
            </div>"""
        cards = spec["cards"][:4]
        def _cell_html(c: Dict[str, Any]) -> str:
            ico = SVGS_OUTLINE.get(c.get("icon", "award"), SVGS_OUTLINE["award"])
            return f"""
            <td class="p3-td">
              <div class="p3-cell-top">
                <div class="mag-circle-ico">{ico}</div>
                <span>{_esc(c['badge'])}</span>
              </div>
              <div class="p3-cell-big">{_esc(c['big'])}</div>
              <p class="p3-cell-sub">{_pop_numbers_html(c['sub'])}</p>
            </td>"""
        t_rows = f"<tr>{_cell_html(cards[0])}{_cell_html(cards[1])}</tr><tr>{_cell_html(cards[2])}{_cell_html(cards[3])}</tr>"
        extra_css = f"""
        .mag-head-card {{ margin-top: {theme['head_top_margin']}px; background: #FFFFFF; border: 2px solid #134E3A; border-top: 6px solid #134E3A; border-radius: 14px; padding: 11px 18px; text-align: center; }}
        .mag-h-tag {{ display: inline-block; background: #A82435; color: #FFFFFF; font-size: 15px; font-weight: 800; padding: 4px 14px; border-radius: 999px; margin-bottom: 4px; }}
        .mag-h-title {{ font-size: 38px; font-weight: 900; line-height: 1.12; letter-spacing: -0.04em; color: #0E2D22; }}
        .mag-h-sub {{ font-size: 15.5px; font-weight: 600; color: #4A6358; margin-top: 3px; }}
        .mag-coupon-hero {{ margin: 9px 0; background: #FFFFFF; border: 2.5px dashed #134E3A; border-radius: 16px; padding: 14px 20px; text-align: center; }}
        .mc-top-lbl {{ display: inline-block; background: #A82435; color: #FFFFFF; font-size: 15px; font-weight: 800; padding: 4px 14px; border-radius: 999px; margin-bottom: 4px; }}
        .mc-mega-green {{ display: block; font-weight: 900; letter-spacing: -0.045em; line-height: 1.02; color: #134E3A; white-space: nowrap; }}
        .mc-mega-sub {{ display: block; margin-top: 6px; font-size: 17px; font-weight: 800; color: #0E2D22; }}
        .p3-tbl-box {{ flex: 1; display: flex; margin: 9px 0; background: #FFFFFF; border: 2px solid #134E3A; border-radius: 14px; overflow: hidden; }}
        .p3-tbl {{ width: 100%; height: 100%; border-collapse: collapse; table-layout: fixed; }}
        .p3-td {{ width: 50%; padding: 12px 16px; vertical-align: middle; border: 1px dashed #B5C8BE; }}
        .p3-cell-top {{ display: flex; align-items: center; gap: 9px; margin-bottom: 4px; }}
        .p3-cell-top span {{ font-size: 16px; font-weight: 800; color: #4A6358; }}
        .p3-cell-big {{ font-size: 36px; font-weight: 900; letter-spacing: -0.04em; color: #134E3A; line-height: 1.08; white-space: nowrap; }}
        .p3-cell-sub {{ font-size: 15px; font-weight: 600; color: #263830; margin-top: 3px; line-height: 1.32; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {top_html}
            <div class="mag-head-card">
              <div class="mag-h-tag">{_esc(spec['kicker'])}</div>
              <h1 class="mag-h-title">{_esc(spec['hero_lines'][0])} · {_esc(spec['hero_lines'][1])}</h1>
              <p class="mag-h-sub">{_esc(spec['sub_line'])}</p>
            </div>
            {bn_html}
            <div class="mag-voucher-strip"><span class="mag-stub">BENEFIT</span><span>{_esc(spec['banner_strip'])}</span></div>
            <div class="p3-tbl-box"><table class="p3-tbl"><tbody>{t_rows}</tbody></table></div>
            {dock_html}
          </div>
        </div>"""

    elif tpl == "p5_infra_frame":
        cols_html = ""
        for idx, c in enumerate(spec["cards"][:3], 1):
            ico = SVGS_OUTLINE.get(c.get("icon", "building"), SVGS_OUTLINE["building"])
            stat_txt = str(c.get("big", "") or "").strip()
            cols_html += f"""
            <div class="p5-col-card">
              <div class="p5-col-top">
                <span class="p5-col-no">PART 0{idx}</span>
                <div class="mag-circle-ico" style="width:52px; height:52px;">{ico}</div>
              </div>
              <strong class="p5-col-title">{_esc(c['badge'])}</strong>
              {f'<div class="p5-col-stat">{_esc(stat_txt)}</div>' if stat_txt else ''}
              <div class="p5-col-dash"></div>
              <p class="p5-col-txt">{_pop_numbers_html(c['text'])}</p>
            </div>"""
        loc_bar = spec.get("location_bar", "") or spec.get("sub_line", "")
        extra_css = f"""
        .mag-head-card {{ margin-top: {theme['head_top_margin']}px; background: #FFFFFF; border: 2px solid #134E3A; border-top: 6px solid #134E3A; border-radius: 14px; padding: 12px 20px; text-align: center; }}
        .mag-h-tag {{ display: inline-block; background: #A82435; color: #FFFFFF; font-size: 15.5px; font-weight: 800; padding: 4px 14px; border-radius: 999px; margin-bottom: 5px; }}
        .mag-h-title {{ font-size: 44px; font-weight: 900; line-height: 1.12; letter-spacing: -0.04em; color: #0E2D22; }}
        .mag-h-sub {{ font-size: 15.5px; font-weight: 600; color: #4A6358; margin-top: 4px; }}
        .p5-grid3 {{ flex: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 10px 0; }}
        .p5-col-card {{ background: #FFFFFF; border: 2px solid #134E3A; border-top: 6px solid #134E3A; border-radius: 14px; padding: 16px 14px; display: flex; flex-direction: column; align-items: center; text-align: center; }}
        .p5-col-top {{ display: flex; flex-direction: column; align-items: center; gap: 8px; margin-bottom: 10px; }}
        .p5-col-no {{ font-size: 12.5px; font-weight: 900; color: #A82435; border: 1.5px dashed #A82435; border-radius: 999px; padding: 2px 10px; }}
        .p5-col-title {{ font-size: 19px; font-weight: 900; color: #0E2D22; letter-spacing: -0.03em; line-height: 1.25; }}
        .p5-col-stat {{ margin-top: 8px; background: #FAF7F0; border: 1.5px solid #134E3A; color: #134E3A; font-size: 24px; font-weight: 900; padding: 5px 14px; border-radius: 999px; white-space: nowrap; }}
        .p5-col-dash {{ width: 100%; border-top: 1.5px dashed #C7D4CD; margin: 12px 0; }}
        .p5-col-txt {{ font-size: 15.5px; font-weight: 600; color: #263830; line-height: 1.42; }}
        .mag-loc-voucher {{ display: flex; align-items: center; justify-content: center; gap: 8px; background: #FFFFFF; border: 2px dashed #134E3A; color: #0E2D22; border-radius: 12px; padding: 9px 16px; font-size: 16.5px; font-weight: 800; margin-bottom: 8px; }}
        .mag-loc-voucher svg {{ width: 19px; height: 19px; color: #A82435; flex-shrink: 0; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {top_html}
            <div class="mag-head-card">
              <div class="mag-h-tag">{_esc(spec['kicker'])}</div>
              <h1 class="mag-h-title">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
              <p class="mag-h-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="mag-voucher-strip" style="margin-top:8px;"><span class="mag-stub">SUPPORT</span><span>{_esc(spec['banner_strip'])}</span></div>
            <div class="p5-grid3">{cols_html}</div>
            {f'<div class="mag-loc-voucher">{SVGS_OUTLINE["pin"]}<span>{_esc(loc_bar)}</span></div>' if loc_bar else ''}
            {dock_html}
          </div>
        </div>"""
    else:
        raise ValueError(f"알 수 없는 매거진 템플릿: {tpl}")

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<style>
{css}
{extra_css}
</style>
</head>
<body>
{body}
</body>
</html>"""


def _holiday_common_css(theme: Dict[str, Any]) -> str:
    return Template("""
@font-face {
  font-family: 'NotoKR';
  src: url('file:///C:/Windows/Fonts/NotoSansKR-VF.ttf') format('truetype');
  font-weight: 100 900;
  font-style: normal;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 896px;
  height: 1200px;
  overflow: hidden;
  background: #F6F7F8;
  color: #181B20;
  font-family: 'NotoKR', 'Malgun Gothic', sans-serif;
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;
}
.poster { position: relative; width: 896px; height: 1200px; overflow: hidden; background: #F6F7F8; display: flex; flex-direction: column; }
.bg-photo { position: absolute; inset: 0; width: 896px; height: 1200px; object-fit: cover; object-position: center top; z-index: 0; }
.scrim { position: absolute; inset: 0; z-index: 1; background: linear-gradient(180deg, rgba(246,247,248,0.0) 0%, rgba(246,247,248,0.0) 19%, rgba(246,247,248,0.92) 32%, #F6F7F8 44%); }
.layer { position: relative; z-index: 2; width: 100%; height: 100%; padding: 18px 26px 14px; display: flex; flex-direction: column; justify-content: space-between; }
.hd-top { display: flex; align-items: center; justify-content: center; gap: 10px; }
.hd-badge-green { display: inline-flex; align-items: center; gap: 8px; background: #14533C; color: #FFFFFF; border-radius: 999px; padding: 5px 16px 5px 7px; font-size: 16.5px; font-weight: 800; white-space: nowrap; flex-shrink: 0; }
.hd-badge-green svg { width: 16px; height: 16px; color: #FFFFFF; }
.hd-notice { background: #FFFFFF; border: 2px solid #9B1B30; color: #9B1B30; border-radius: 999px; padding: 6px 15px; font-size: 15.5px; font-weight: 900; white-space: nowrap; flex-shrink: 0; box-shadow: 0 4px 12px rgba(0,0,0,0.12); }
.hd-edu-bar { background: #14533C; color: #FFFFFF; border-radius: 14px; padding: 9px 16px; text-align: center; font-size: 17px; font-weight: 800; }
.hd-big-ico { width: 56px; height: 56px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; color: #FFFFFF; flex-shrink: 0; }
.hd-big-ico svg { width: 28px; height: 28px; color: #FFFFFF; }
.hd-num-sticker { width: 32px; height: 32px; border-radius: 50%; background: #14533C; color: #FFFFFF; font-size: 13.5px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }
.num-pop { font-weight: 900; color: #9B1B30; background: rgba(155,27,48,0.10); border-radius: 4px; padding: 0 2px; }
.bottom-dock { display: flex; flex-direction: column; gap: 8px; margin-top: auto; }
.cta-bar { width: 100%; height: 50px; border-radius: 16px; background: #9B1B30; border: 2px solid #9B1B30; color: #FFFFFF; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 23px; font-weight: 900; letter-spacing: -0.3px; }
.cta-bar svg { width: 22px; height: 22px; color: #FFFFFF; flex-shrink: 0; }
.legal-footer { width: 100%; padding: 10px 16px; border-radius: 16px; background: #181B20; border: 1.5px solid #9B1B30; color: #FFFFFF; font-family: 'NotoKR', 'Malgun Gothic', sans-serif; font-size: 22px; font-weight: 700; line-height: 1.28; letter-spacing: -0.55px; }
.legal-footer p + p { margin-top: 2px; }
""").substitute()


def _render_holiday_html(spec: Dict[str, Any], theme: Dict[str, Any]) -> str:
    tpl = spec["template"]
    asset_uri = _asset_uri(spec["asset"])
    css = _holiday_common_css(theme)
    notice_val = str(spec.get("notice_no", "") or "").strip()
    notice_html = f'<div class="hd-notice">공고번호 {_esc(notice_val)}</div>' if notice_val else ""
    eff_j = "space-between" if notice_val else "center"
    top_html = f"""
    <div class="hd-top" style="justify-content:{eff_j};">
      <div class="hd-badge-green">{_lina_logo_chip_html(on_dark=True)}<span>{_esc(spec['badge_left'])}</span></div>
      {notice_html}
    </div>"""
    dock_html = _bottom_dock_html(spec, phone_svg=SVGS_FILLED_BIG['phone'])

    if tpl == "p0_promo_model":
        mega_px = min(74, int(spec.get("mega_px", 74)))
        kpis = spec.get("kpi_badges", [])
        kpi_line = "  |  ".join(f"{k['label']}: {k['value']}" for k in kpis[:2])
        c4 = spec["cards"][3] if len(spec["cards"]) > 3 else None
        chk_items = [
            f"{c4['badge']} — {c4['text']}" if c4 else "",
            kpi_line,
            spec.get("highlight_box", ""),
        ]
        chk_html = "".join(
            f'<div class="hd-chk-row"><span class="hd-chk-dot">{SVGS_FILLED_BIG["check"]}</span><span class="hd-chk-txt">{_pop_numbers_html(txt)}</span></div>'
            for txt in chk_items if txt
        )
        cards3_html = ""
        for idx, c in enumerate(spec["cards"][:3], 1):
            ico_bg = "#9B1B30" if idx % 2 == 1 else "#14533C"
            stk_bg = "#14533C" if idx % 2 == 1 else "#9B1B30"
            ico = SVGS_FILLED_BIG.get(c.get("icon", "check"), SVGS_FILLED_BIG["check"])
            cards3_html += f"""
            <div class="hd-col3-card">
              <div class="hd-num-sticker" style="position:absolute; top:10px; left:10px; background:{stk_bg};">0{idx}</div>
              <div class="hd-big-ico" style="background:{ico_bg}; margin-bottom:7px;">{ico}</div>
              <strong class="hd-c3-title">{_esc(c['badge'])}</strong>
              <p class="hd-c3-txt">{_pop_numbers_html(c['text'])}</p>
            </div>"""
        extra_css = f"""
        .hd-p0-layer {{ position: relative; z-index: 2; width: 100%; height: 100%; display: flex; flex-direction: column; justify-content: space-between; }}
        .hd-red-top {{ background: #9B1B30; color: #FFFFFF; padding: 14px 26px 16px; border-radius: 0 0 26px 26px; text-align: center; }}
        .hd-r-pill {{ display: inline-block; background: #14533C; color: #FFFFFF; font-size: 15.5px; font-weight: 800; padding: 4px 15px; border-radius: 999px; margin: 7px 0 4px; }}
        .hd-r-eye {{ display: block; font-size: 27px; font-weight: 900; line-height: 1.15; letter-spacing: -0.03em; color: #FFFFFF; }}
        .hd-r-mega {{ display: block; font-size: {mega_px}px; font-weight: 900; line-height: 1.02; letter-spacing: -0.04em; color: #FFFFFF; white-space: nowrap; }}
        .hd-r-sub {{ font-size: 15px; font-weight: 600; color: #F9E5E8; margin-top: 4px; }}
        .hd-p0-body {{ flex: 1; padding: 10px 26px 14px; display: flex; flex-direction: column; justify-content: space-between; gap: 9px; }}
        .hd-center-card {{ background: #FFFFFF; border-radius: 22px; border: 2px solid #E2E6EA; padding: 12px 14px; box-shadow: 0 8px 22px rgba(0,0,0,0.06); display: flex; flex-direction: column; gap: 9px; }}
        .hd-photo-16x9 {{ position: relative; width: 534px; height: 300px; margin: 0 auto; border-radius: 16px; overflow: hidden; border: 2px solid #9B1B30; background: #FAF0ED; flex-shrink: 0; }}
        .hd-photo-16x9 img {{ width: 100%; height: 100%; object-fit: cover; object-position: {theme['model_obj_pos']}; display: block; }}
        .hd-photo-cap {{ position: absolute; left: 16px; top: 50%; transform: translateY(-50%); max-width: 214px; display: flex; flex-direction: column; gap: 6px; }}
        .hd-photo-pill {{ display: inline-block; align-self: flex-start; background: #9B1B30; color: #FFFFFF; font-size: 13px; font-weight: 900; padding: 4px 11px; border-radius: 999px; }}
        .hd-photo-txt {{ font-size: 19px; font-weight: 900; line-height: 1.2; letter-spacing: -0.03em; color: #181B20; }}
        .hd-photo-sub {{ font-size: 12.2px; font-weight: 800; color: #14533C; letter-spacing: -0.04em; white-space: nowrap; }}
        .hd-chk-list {{ display: flex; flex-direction: column; gap: 5px; border-top: 1.5px solid #ECEFF2; padding-top: 8px; }}
        .hd-chk-row {{ display: flex; align-items: center; gap: 8px; font-size: 14.5px; font-weight: 700; color: #181B20; line-height: 1.3; }}
        .hd-chk-dot {{ width: 20px; height: 20px; color: #14533C; flex-shrink: 0; display: inline-flex; }}
        .hd-chk-dot svg {{ width: 20px; height: 20px; }}
        .hd-grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; flex: 1; }}
        .hd-col3-card {{ position: relative; background: #FFFFFF; border: 1.8px solid #E2E6EA; border-radius: 20px; padding: 14px 11px 11px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.04); }}
        .hd-c3-title {{ font-size: 16.5px; font-weight: 900; color: #181B20; margin-bottom: 5px; letter-spacing: -0.03em; }}
        .hd-c3-txt {{ font-size: 13.8px; font-weight: 600; color: #3A4048; line-height: 1.34; }}
        """
        b_pill = _esc(kpis[0]["label"]) if kpis else _esc(spec["kicker"])
        b_val = _esc(kpis[0]["value"]) if kpis else _esc(spec["hero_lines"][1])
        b_sub = _esc(f"{kpis[1]['label']} · {kpis[1]['value']}") if len(kpis) > 1 else ""
        body = f"""
        <div class="poster">
          <div class="hd-p0-layer">
            <div class="hd-red-top">
              {top_html}
              <div class="hd-r-pill">{_esc(spec['kicker'])}</div>
              <h1><span class="hd-r-eye">{_esc(spec['hero_lines'][0])}</span><span class="hd-r-mega">{_esc(spec['hero_lines'][1])}</span></h1>
              <p class="hd-r-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="hd-p0-body">
              <div class="hd-center-card">
                <div class="hd-photo-16x9">
                  <img src="{_esc(asset_uri)}" alt="">
                  <div class="hd-photo-cap">
                    <span class="hd-photo-pill">{b_pill}</span>
                    <strong class="hd-photo-txt">{b_val}</strong>
                    {f'<span class="hd-photo-sub">{b_sub}</span>' if b_sub else ''}
                  </div>
                </div>
                <div class="hd-chk-list">{chk_html}</div>
              </div>
              <div class="hd-edu-bar">{_esc(spec['banner_strip'])}</div>
              <div class="hd-grid3">{cards3_html}</div>
              {dock_html}
            </div>
          </div>
        </div>"""

    elif tpl in ("p1_timeline", "p2_qna_frame", "p3_dark_bignum", "p4_summary_frame", "p5_infra_frame"):
        hl_box = spec.get("highlight_box", "") or spec.get("location_bar", "")
        header_html = f"""
        <div class="hd-title-card">
          <div class="hd-t-pill">{_esc(spec['kicker'])}</div>
          <h1 class="hd-t-h1">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
          <p class="hd-t-sub">{_esc(spec['sub_line'])}</p>
        </div>"""

        if tpl == "p1_timeline":
            steps_html = ""
            for idx, c in enumerate(spec["cards"][:4], 1):
                ico_bg = "#9B1B30" if idx % 2 == 1 else "#14533C"
                ico = SVGS_FILLED_BIG.get(c.get("icon", "clock"), SVGS_FILLED_BIG["clock"])
                steps_html += f"""
                <div class="hd-step-card">
                  <div class="hd-num-sticker">0{idx}</div>
                  <div class="hd-big-ico" style="background:{ico_bg};">{ico}</div>
                  <div class="hd-step-mid">
                    <span class="hd-step-tag">{_esc(c['pill'])}</span>
                    <div class="hd-step-big">{_esc(c['big'])}</div>
                    <p class="hd-step-txt">{_pop_numbers_html(c['text'])}</p>
                  </div>
                </div>"""
            main_block = f'<div class="hd-step-wrap">{steps_html}</div>'
        elif tpl == "p2_qna_frame":
            qa_html = ""
            for idx, c in enumerate(spec["cards"][:3], 1):
                q_txt = str(c["badge"]).lstrip("Q123. ").strip()
                a_txt = str(c["text"]).lstrip("A. ").strip()
                rstat = str(c.get("big", "") or "").strip()
                qa_html += f"""
                <div class="hd-qa-card">
                  <div class="hd-big-ico" style="background:#9B1B30; font-size:21px; font-weight:900;">Q{idx}</div>
                  <div class="hd-qa-mid">
                    <div class="hd-qa-q">{_esc(q_txt)}</div>
                    <div class="hd-qa-a"><span class="hd-a-dot">{SVGS_FILLED_BIG['check']}</span><p>{_pop_numbers_html(a_txt)}</p></div>
                  </div>
                  <div class="hd-qa-pill">{_esc(rstat)}</div>
                </div>"""
            main_block = f'<div class="hd-qa-wrap">{qa_html}</div>'
        elif tpl == "p3_dark_bignum":
            b = spec.get("big_numbers", [{}])[0]
            bn_px = min(98, int(b.get("px", 98)))
            bento = ""
            for idx, c in enumerate(spec["cards"][:4], 1):
                ico_bg = "#9B1B30" if idx % 2 == 1 else "#14533C"
                ico = SVGS_FILLED_BIG.get(c.get("icon", "award"), SVGS_FILLED_BIG["award"])
                bento += f"""
                <div class="hd-bento-card">
                  <div class="hd-num-sticker" style="position:absolute; top:11px; left:11px;">0{idx}</div>
                  <div class="hd-big-ico" style="background:{ico_bg}; margin-bottom:5px;">{ico}</div>
                  <span class="hd-bc-lbl">{_esc(c['badge'])}</span>
                  <strong class="hd-bc-big">{_esc(c['big'])}</strong>
                  <p class="hd-bc-sub">{_pop_numbers_html(c['sub'])}</p>
                </div>"""
            header_html = f"""
            <div class="hd-p3-hero">
              <div class="hd-t-pill" style="background:#14533C;">{_esc(spec['kicker'])} · {_esc(b.get('tag',''))}</div>
              <div style="font-size:26px; font-weight:800; color:#F9E5E8; margin-top:2px;">{_esc(spec['hero_lines'][0])} · {_esc(spec['hero_lines'][1])}</div>
              <strong class="hd-p3-mega" style="font-size:{bn_px}px;">{_esc(b.get('num',''))}</strong>
              <p class="hd-p3-sub">{_esc(b.get('sub',''))}</p>
            </div>"""
            main_block = f'<div class="hd-grid2x2">{bento}</div>'
        elif tpl == "p4_summary_frame":
            grid = ""
            for idx, c in enumerate(spec["cards"][:4], 1):
                ico_bg = "#9B1B30" if idx % 2 == 1 else "#14533C"
                ico = SVGS_FILLED_BIG.get(c.get("icon", "check"), SVGS_FILLED_BIG["check"])
                grid += f"""
                <div class="hd-bento-card">
                  <div class="hd-num-sticker" style="position:absolute; top:11px; left:11px;">0{idx}</div>
                  <div class="hd-big-ico" style="background:{ico_bg}; margin-bottom:5px;">{ico}</div>
                  <span class="hd-bc-lbl">{_esc(c['badge'])}</span>
                  <strong class="hd-bc-big">{_esc(c.get('big',''))}</strong>
                  <p class="hd-bc-sub">{_pop_numbers_html(c['text'])}</p>
                </div>"""
            main_block = f'<div class="hd-grid2x2">{grid}</div>'
        else:  # p5_infra_frame
            cols = ""
            for idx, c in enumerate(spec["cards"][:3], 1):
                ico_bg = "#9B1B30" if idx % 2 == 1 else "#14533C"
                ico = SVGS_FILLED_BIG.get(c.get("icon", "building"), SVGS_FILLED_BIG["building"])
                cols += f"""
                <div class="hd-col3-tall">
                  <div class="hd-num-sticker" style="position:absolute; top:12px; left:12px;">0{idx}</div>
                  <div class="hd-big-ico" style="background:{ico_bg}; margin:10px 0 8px;">{ico}</div>
                  <strong class="hd-p5-t">{_esc(c['badge'])}</strong>
                  <div class="hd-p5-pill">{_esc(c.get('big',''))}</div>
                  <p class="hd-p5-txt">{_pop_numbers_html(c['text'])}</p>
                </div>"""
            main_block = f'<div class="hd-p5-grid3">{cols}</div>'

        extra_css = f"""
        .hd-title-card {{ margin-top: {theme['head_top_margin']}px; background: #9B1B30; color: #FFFFFF; border-radius: 22px; padding: 13px 20px; text-align: center; box-shadow: 0 8px 22px rgba(155,27,48,0.18); }}
        .hd-t-pill {{ display: inline-block; background: #14533C; color: #FFFFFF; font-size: 15px; font-weight: 800; padding: 4px 15px; border-radius: 999px; margin-bottom: 5px; }}
        .hd-t-h1 {{ font-size: 44px; font-weight: 900; line-height: 1.12; letter-spacing: -0.04em; color: #FFFFFF; }}
        .hd-t-sub {{ font-size: 15.5px; font-weight: 600; color: #F9E5E8; margin-top: 4px; }}
        .hd-p3-hero {{ margin-top: {theme['head_top_margin']}px; background: #9B1B30; color: #FFFFFF; border-radius: 24px; padding: 16px 20px; text-align: center; box-shadow: 0 10px 26px rgba(155,27,48,0.22); }}
        .hd-p3-mega {{ display: block; font-weight: 900; line-height: 1.02; letter-spacing: -0.04em; color: #FFFFFF; margin: 4px 0; white-space: nowrap; }}
        .hd-p3-sub {{ font-size: 16.5px; font-weight: 700; color: #FFFFFF; }}
        .hd-step-wrap {{ display: flex; flex-direction: column; gap: 8px; flex: 1; justify-content: space-between; margin: 9px 0; }}
        .hd-step-card {{ flex: 1; background: #FFFFFF; border: 1.8px solid #E2E6EA; border-radius: 18px; padding: 10px 16px; display: flex; align-items: center; gap: 14px; box-shadow: 0 5px 14px rgba(0,0,0,0.04); }}
        .hd-step-mid {{ flex: 1; }}
        .hd-step-tag {{ display: inline-block; background: #EAF3EF; color: #14533C; font-size: 13.5px; font-weight: 900; padding: 2px 10px; border-radius: 999px; margin-bottom: 2px; }}
        .hd-step-big {{ font-size: 32px; font-weight: 900; color: #9B1B30; letter-spacing: -0.04em; line-height: 1.06; }}
        .hd-step-txt {{ font-size: 15.5px; font-weight: 600; color: #2D333B; margin-top: 2px; }}
        .hd-qa-wrap {{ display: flex; flex-direction: column; gap: 10px; flex: 1; justify-content: space-between; margin: 9px 0; }}
        .hd-qa-card {{ flex: 1; background: #FFFFFF; border: 1.8px solid #E2E6EA; border-radius: 20px; padding: 14px 16px; display: flex; align-items: center; gap: 14px; box-shadow: 0 5px 14px rgba(0,0,0,0.04); }}
        .hd-qa-mid {{ flex: 1; }}
        .hd-qa-q {{ font-size: 19px; font-weight: 900; color: #181B20; letter-spacing: -0.03em; margin-bottom: 6px; }}
        .hd-qa-a {{ display: flex; align-items: flex-start; gap: 8px; }}
        .hd-a-dot {{ width: 22px; height: 22px; color: #14533C; flex-shrink: 0; margin-top: 2px; }}
        .hd-a-dot svg {{ width: 22px; height: 22px; }}
        .hd-qa-a p {{ font-size: 16px; font-weight: 600; color: #2D333B; line-height: 1.35; }}
        .hd-qa-pill {{ background: #9B1B30; color: #FFFFFF; border-radius: 999px; padding: 10px 18px; font-size: 24px; font-weight: 900; white-space: nowrap; flex-shrink: 0; }}
        .hd-grid2x2 {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 11px; margin: 9px 0; }}
        .hd-bento-card {{ position: relative; background: #FFFFFF; border: 1.8px solid #E2E6EA; border-radius: 20px; padding: 14px 14px 12px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.04); }}
        .hd-bc-lbl {{ font-size: 16px; font-weight: 800; color: #4E5661; margin-bottom: 2px; }}
        .hd-bc-big {{ font-size: 36px; font-weight: 900; color: #9B1B30; letter-spacing: -0.04em; line-height: 1.08; white-space: nowrap; }}
        .hd-bc-sub {{ font-size: 15px; font-weight: 600; color: #2D333B; line-height: 1.34; margin-top: 4px; }}
        .hd-p5-grid3 {{ flex: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; margin: 9px 0; }}
        .hd-col3-tall {{ position: relative; background: #FFFFFF; border: 1.8px solid #E2E6EA; border-radius: 20px; padding: 18px 13px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.04); }}
        .hd-p5-t {{ font-size: 19px; font-weight: 900; color: #181B20; letter-spacing: -0.03em; margin-bottom: 8px; }}
        .hd-p5-pill {{ background: #9B1B30; color: #FFFFFF; border-radius: 999px; padding: 5px 15px; font-size: 23px; font-weight: 900; margin-bottom: 10px; white-space: nowrap; }}
        .hd-p5-txt {{ font-size: 15.5px; font-weight: 600; color: #2D333B; line-height: 1.42; }}
        .hd-chk-footer {{ display: flex; align-items: center; justify-content: center; gap: 8px; background: #FFFFFF; border: 2px solid #14533C; color: #14533C; border-radius: 14px; padding: 8px 16px; font-size: 16.5px; font-weight: 800; margin-bottom: 8px; }}
        .hd-chk-footer svg {{ width: 20px; height: 20px; color: #14533C; flex-shrink: 0; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {top_html}
            {header_html}
            <div class="hd-edu-bar" style="margin-top:8px;">{_esc(spec['banner_strip'])}</div>
            {main_block}
            {f'<div class="hd-chk-footer">{SVGS_FILLED_BIG["check"]}<span>{_esc(hl_box)}</span></div>' if hl_box else ''}
            {dock_html}
          </div>
        </div>"""
    else:
        raise ValueError(f"알 수 없는 홀리데이 템플릿: {tpl}")

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<style>
{css}
{extra_css}
</style>
</head>
<body>
{body}
</body>
</html>"""


def _render_html_document(spec: Dict[str, Any]) -> str:
    tpl = spec["template"]
    theme_id = spec.get("theme") or _theme_id_for_file(spec["file"])
    theme = THEMES[theme_id]
    ds = theme.get("design_system", "emerald_dark")
    if ds == "magazine_voucher_table":
        return _render_magazine_html(spec, theme)
    if ds == "holiday_red_cardnews":
        return _render_holiday_html(spec, theme)
    asset_uri = _asset_uri(spec["asset"])
    css = _base_css(theme)

    if tpl == "p0_promo_model":
        mega_px = int(spec.get("mega_px", 80))
        kpis = spec.get("kpi_badges", [])
        kpi_html = "".join(
            f'<div class="sk-pill"><span class="sk-l">{_esc(k["label"])}</span><strong class="sk-v gold-text">{_esc(k["value"])}</strong></div>'
            for k in kpis[:2]
        )
        items_html = "".join(
            f"""<div class="santa-card">
              <div class="sc-top">
                <span class="sc-num">{_esc(c['pill'])}</span>
                <div class="sc-ico">{SVGS.get(c.get('icon','check'), SVGS['check'])}</div>
                <strong>{_esc(c['badge'])}</strong>
              </div>
              <p>{_esc(c['text'])}</p>
            </div>"""
            for c in spec["cards"][:4]
        )
        hl_box = spec.get("highlight_box", "")
        p0_scrim_fade = int(theme.get("p0_scrim_fade_start", 40))
        p0_h_mid = int(theme.get("p0_scrim_h_mid", 46))
        p0_h_end = int(theme.get("p0_scrim_h_end", 68))
        p0_card_pad = str(theme.get("p0_card_pad", "13px 15px"))
        p0_mid_gap = int(theme.get("p0_mid_gap", 10))
        extra_css = f"""
        .layer {{ z-index: 3; }}
        .bg-photo {{ object-position: {theme['model_obj_pos']}; }}
        .scrim {{ background: linear-gradient(90deg, rgba({theme['scrim_dark_rgb']},0.78) 0%, rgba({theme['scrim_dark_rgb']},0.30) {p0_h_mid}%, rgba({theme['scrim_dark_rgb']},0.0) {p0_h_end}%), linear-gradient(180deg, rgba({theme['scrim_dark_rgb']},0.18) 0%, rgba({theme['scrim_dark_rgb']},0.0) {p0_scrim_fade}%, rgba({theme['scrim_deep_rgb']},0.92) 60%, rgba({theme['scrim_deep_rgb']},0.98) 100%); }}
        .santa-hero {{ max-width: 470px; margin-top: 12px; }}
        .kicker {{ display:inline-block; padding:6px 14px; border-radius:{theme['radius_pill']}; background:{theme['accent']}; border:1.5px solid {theme['gold_bright']}; color:{theme['ivory_text']}; font-size:17.5px; font-weight:800; margin-bottom:8px; box-shadow:0 6px 16px rgba(0,0,0,0.34); }}
        .hero-eyebrow {{ font-family:{theme['font_display']}; font-size:34px; font-weight:{theme['display_weight']}; line-height:1.12; letter-spacing:{theme['display_tracking']}; color:{theme['ivory_text']}; text-shadow:0 3px 0 rgba(0,0,0,0.58), 0 8px 22px rgba(0,0,0,0.85); }}
        .hero-mega {{ display:block; font-family:{theme['font_display']}; font-size:{mega_px}px; font-weight:{theme['display_weight']}; line-height:1.02; letter-spacing:{theme['display_tracking']}; margin-top:2px; white-space:nowrap; }}
        .sub-copy {{ margin-top:9px; font-size:16.5px; font-weight:600; letter-spacing:{theme['sub_tracking']}; color:rgba(255,253,247,0.94); line-height:1.36; max-width:384px; text-shadow:0 2px 10px rgba(0,0,0,0.82); }}
        .sk-row {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:10px; max-width:320px; }}
        .sk-pill {{ background:{theme['glass']}; border:1.5px solid {theme['gold_border_strong']}; border-radius:{theme['radius_card']}; padding:8px 6px; backdrop-filter:blur(12px); text-align:center; box-shadow:0 8px 20px rgba(0,0,0,0.38); {theme['dark_card_extra']} }}
        .sk-l {{ display:block; font-size:12px; font-weight:700; letter-spacing:-0.45px; color:{theme['ivory_text']}; margin-bottom:2px; white-space:nowrap; }}
        .sk-v {{ font-family:{theme['font_display']}; font-size:21px; font-weight:{theme['display_weight']}; letter-spacing:{theme['display_tracking']}; white-space:nowrap; }}
        .santa-mid {{ margin-top:auto; margin-bottom:10px; display:flex; flex-direction:column; gap:{p0_mid_gap}px; }}
        .santa-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:{p0_mid_gap}px; }}
        .santa-card {{ background:{theme['glass']}; border:1.5px solid {theme['gold_border']}; border-radius:{theme['radius_card']}; padding:{p0_card_pad}; backdrop-filter:blur(16px); color:{theme['ivory_text']}; box-shadow:0 10px 26px rgba(0,0,0,0.40); {theme['dark_card_extra']} }}
        .sc-top {{ display:flex; align-items:center; gap:7px; margin-bottom:5px; }}
        .sc-num {{ padding:2px 8px; border-radius:{theme['radius_pill']}; background:{theme['gold_bright']}; color:{theme['dark']}; font-size:14px; font-weight:900; flex-shrink:0; }}
        .sc-ico {{ width:19px; height:19px; color:{theme['gold_bright']}; flex-shrink:0; }}
        .sc-ico svg {{ width:18px; height:18px; }}
        .sc-top strong {{ font-family:{theme['font_display']}; font-size:17.5px; font-weight:{theme['display_weight']}; color:{theme['gold_bright']}; letter-spacing:{theme['display_tracking']}; }}
        .santa-card p {{ font-size:16px; font-weight:500; color:rgba(255,253,247,0.96); line-height:1.34; }}
        .santa-hl {{ background:{theme['mid']}; border:1.5px solid {theme['gold_bright']}; color:{theme['ivory_text']}; padding:9px 16px; border-radius:{theme['radius_badge']}; text-align:center; font-size:17.5px; font-weight:800; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          {_winter_svg_decor(theme, "p0")}
          <div class="layer">
            <div>
              {_topbar_html(spec, justify="flex-start")}
              <div class="santa-hero">
                <div class="kicker">{_esc(spec['kicker'])}</div>
                <h1><span class="hero-eyebrow">{_esc(spec['hero_lines'][0])}</span><span class="hero-mega gold-text-mega">{_esc(spec['hero_lines'][1])}</span></h1>
                <p class="sub-copy">{_esc(spec['sub_line'])}</p>
                <div class="sk-row">{kpi_html}</div>
              </div>
            </div>
            <div class="santa-mid">
              <div class="edu-strip">{_esc(spec['banner_strip'])}</div>
              <div class="santa-grid">{items_html}</div>
              {f'<div class="santa-hl">{_esc(hl_box)}</div>' if hl_box else ''}
            </div>
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p1_timeline":
        steps_html = ""
        for c in spec["cards"]:
            steps_html += f"""
            <div class="tl-row">
              <div class="tl-rail"><div class="tl-dot">{SVGS.get(c.get('icon','clock'), SVGS['clock'])}</div></div>
              <div class="tl-card">
                <div class="tl-pill">{_esc(c['pill'])}</div>
                <div class="tl-content">
                  <div class="tl-big">{_esc(c['big'])}</div>
                  <div class="tl-txt">{_pop_numbers_html(c['text'])}</div>
                </div>
              </div>
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba({theme['scrim_light_top']},0.0) 0%, rgba({theme['scrim_light_top']},0.0) 25%, rgba({theme['scrim_light_top']},0.92) 38%, rgba({theme['scrim_light_bot']},0.98) 100%); }}
        .p1-head {{ text-align:center; width:100%; margin: {theme['head_top_margin']}px auto 4px; padding: 10px 18px; border-radius: {theme['radius_banner']}; background: rgba({theme['scrim_light_top']}, 0.94); border: 1.8px solid {theme['gold_border_strong']}; box-shadow: 0 6px 20px rgba(0,0,0,0.08); {theme['light_head_extra']} }}
        .p1-kicker {{ font-size:18px; font-weight:800; color:{theme['accent']}; margin-bottom:4px; }}
        .p1-title {{ font-family:{theme['font_display']}; font-size:48px; font-weight:{theme['display_weight']}; line-height:1.12; letter-spacing:{theme['display_tracking']}; color:{theme['dark']}; }}
        .p1-sub {{ margin-top:4px; font-size:16.5px; font-weight:600; letter-spacing:{theme['sub_tracking']}; color:{theme['sub_text']}; }}
        .tl-wrap {{ display:flex; flex-direction:column; gap:8px; flex:1; justify-content:space-between; margin: 6px 0; }}
        .tl-row {{ display:flex; align-items:stretch; gap:12px; flex:1; }}
        .tl-rail {{ width:42px; display:flex; flex-direction:column; align-items:center; justify-content:center; position:relative; }}
        .tl-rail::before {{ content:""; position:absolute; top:-8px; bottom:-8px; width:3px; background:{theme['gold_deep']}; opacity:0.55; }}
        .tl-dot {{ position:relative; z-index:1; width:40px; height:40px; border-radius:50%; background:{theme['mid']}; color:{theme['gold_bright']}; display:flex; align-items:center; justify-content:center; box-shadow:0 4px 12px rgba(0,0,0,0.22); border:2px solid {theme['gold_bright']}; }}
        .tl-dot svg {{ width:20px; height:20px; }}
        .tl-card {{ flex:1; background:{theme['card_light']}; border:1.8px solid {theme['gold_border_strong']}; border-radius:{theme['radius_card']}; padding:9px 16px; display:flex; align-items:center; gap:14px; box-shadow:0 6px 18px rgba(0,0,0,0.08); {theme['light_card_extra']} }}
        .tl-pill {{ min-width:144px; padding:8px 10px; border-radius:{theme['radius_pill']}; background:{theme['mid']}; border:1.5px solid {theme['gold_bright']}; color:{theme['gold_bright']}; font-size:15.5px; font-weight:800; text-align:center; flex-shrink:0; }}
        .tl-content {{ flex:1; }}
        .tl-big {{ font-family:{theme['font_display']}; font-size:38px; font-weight:{theme['display_weight']}; letter-spacing:{theme['display_tracking']}; line-height:1.05; color:{theme['dark']}; }}
        .tl-txt {{ font-size:16.5px; font-weight:600; color:{theme['body_text']}; margin-top:3px; line-height:1.30; }}
        .hl-strip {{ background:{theme['mid']}; border:1.5px solid {theme['gold_bright']}; color:{theme['gold_bright']}; padding:10px 18px; border-radius:{theme['radius_badge']}; text-align:center; font-size:18px; font-weight:800; margin-bottom:9px; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {_topbar_html(spec, justify="center")}
            <div class="p1-head">
              <div class="p1-kicker">{_esc(spec['kicker'])}</div>
              <h1 class="p1-title">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
              <p class="p1-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="edu-strip">{_esc(spec['banner_strip'])}</div>
            <div class="tl-wrap">{steps_html}</div>
            {f'<div class="hl-strip">{_esc(hl_box)}</div>' if hl_box else ''}
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p2_qna_frame":
        qa_html = ""
        for idx, c in enumerate(spec["cards"][:3], 1):
            q_txt = str(c["badge"]).lstrip("Q123. ").strip()
            a_txt = str(c["text"]).lstrip("A. ").strip()
            right_stat = str(c.get("big", "") or "").strip()
            stat_html = f'<div class="qa-stat">{_esc(right_stat)}</div>' if right_stat else ""
            qa_html += f"""
            <div class="qa-card">
              <div class="qa-main">
                <div class="qa-q"><span class="qb">Q{idx}</span><strong>{_esc(q_txt)}</strong></div>
                <div class="qa-a"><span class="ab">A</span><p>{_pop_numbers_html(a_txt)}</p></div>
              </div>
              {stat_html}
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba({theme['scrim_light_top']},0.0) 0%, rgba({theme['scrim_light_top']},0.0) 24%, rgba({theme['scrim_light_top']},0.92) 36%, rgba({theme['scrim_light_bot']},0.98) 100%); }}
        .p2-theme-banner {{
          margin-top: {theme['head_top_margin']}px;
          width: 100%;
          padding: 13px 20px;
          border-radius: {theme['radius_banner']};
          background: {theme['mid']};
          border: 2px solid {theme['gold_bright']};
          box-shadow: 0 10px 26px rgba(0,0,0,0.22);
          text-align: center;
          flex-shrink: 0;
          {theme['dark_head_extra']}
        }}
        .p2-kicker {{
          display: inline-block;
          padding: 4px 14px;
          border-radius: {theme['radius_pill']};
          background: {theme['accent']};
          border: 1.5px solid {theme['gold_bright']};
          color: {theme['ivory_text']};
          font-size: 16px;
          font-weight: 800;
          margin-bottom: 5px;
        }}
        .p2-theme-banner h1 {{
          font-family: {theme['font_display']};
          font-size: 48px;
          font-weight: {theme['display_weight']};
          line-height: 1.12;
          letter-spacing: {theme['display_tracking']};
          color: {theme['ivory_text']};
        }}
        .p2-theme-banner h1 .hl {{ display: block; color: {theme['gold_bright']}; }}
        .p2-theme-banner p {{
          font-size: 16px;
          font-weight: 600;
          letter-spacing: {theme['sub_tracking']};
          color: rgba(255,253,247,0.92);
          margin-top: 5px;
        }}
        .qa-wrap {{
          display: flex;
          flex-direction: column;
          gap: 10px;
          flex: 1;
          justify-content: space-between;
          margin: 9px 0 8px;
        }}
        .qa-card {{
          position: relative;
          flex: 1;
          display: flex;
          flex-direction: row;
          align-items: center;
          gap: 14px;
          background: {theme['card_light']};
          border: 1.8px solid {theme['gold_border_strong']};
          border-radius: {theme['radius_card']};
          padding: 12px 18px;
          box-shadow: 0 7px 18px rgba(0,0,0,0.09);
          {theme['qa_card_extra']}
        }}
        .qa-main {{ flex: 1; }}
        .qa-q {{ display: flex; align-items: center; gap: 9px; margin-bottom: 6px; }}
        .qb {{ padding: 3px 11px; border-radius: {theme['radius_pill']}; background: {theme['accent']}; border: 1.5px solid {theme['gold_bright']}; color: {theme['ivory_text']}; font-size: 16.5px; font-weight: 900; flex-shrink: 0; }}
        .qa-q strong {{ font-family: {theme['font_display']}; font-size: 19.5px; font-weight: {theme['display_weight']}; color: {theme['dark']}; letter-spacing: {theme['display_tracking']}; line-height: 1.22; }}
        .qa-a {{ display: flex; align-items: flex-start; gap: 9px; padding-left: 2px; }}
        .ab {{ width: 25px; height: 25px; border-radius: 50%; background: {theme['mid']}; border: 1.5px solid {theme['gold_bright']}; color: {theme['gold_bright']}; font-size: 14.5px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px; }}
        .qa-a p {{ font-size: 16.5px; font-weight: 600; color: {theme['body_text']}; line-height: 1.35; }}
        .qa-stat {{ font-family: {theme['font_display']}; font-size: 36px; font-weight: {theme['display_weight']}; letter-spacing: {theme['display_tracking']}; color: {theme['dark']}; white-space: nowrap; flex-shrink: 0; padding-left: 14px; border-left: 2px solid {theme['gold_border_strong']}; }}
        .check-bar {{
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
          background: {theme['mid']};
          border: 1.5px solid {theme['gold_bright']};
          color: {theme['gold_bright']};
          padding: 9px 18px;
          border-radius: {theme['radius_badge']};
          font-size: 17.5px;
          font-weight: 800;
          margin-bottom: 8px;
          flex-shrink: 0;
        }}
        .check-bar svg {{ width: 20px; height: 20px; color: {theme['gold_bright']}; flex-shrink: 0; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {_topbar_html(spec, justify="center")}
            <div class="p2-theme-banner">
              <div class="p2-kicker">{_esc(spec['kicker'])}</div>
              <h1>{_esc(spec['hero_lines'][0])}<span class="hl">{_esc(spec['hero_lines'][1])}</span></h1>
              <p>{_esc(spec['sub_line'])}</p>
            </div>
            <div class="edu-strip" style="margin-top:8px; flex-shrink:0;">{_esc(spec['banner_strip'])}</div>
            <div class="qa-wrap">{qa_html}</div>
            {f'<div class="check-bar">{SVGS["check"]}<span>{_esc(hl_box)}</span></div>' if hl_box else ''}
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p3_dark_bignum":
        bns = spec.get("big_numbers", [])
        bn_html = ""
        for b in bns[:1]:
            bn_px = int(b.get("px", 106))
            bn_tag = str(b.get("tag", "") or "").strip()
            bn_tag_html = f'<div class="bn-tag">{_esc(bn_tag)}</div>' if bn_tag else ""
            bn_html += f"""
            <div class="bn-hero-stage">
              {bn_tag_html}
              <strong class="bn-mega gold-text-mega" style="font-size:{bn_px}px;">{_esc(b['num'])}</strong>
              <span class="bn-sub">{_esc(b['sub'])}</span>
            </div>"""
        bento_html = "".join(
            f"""<div class="bento-card">
              <div class="bc-top"><div class="bc-ico">{SVGS.get(c.get('icon','award'), SVGS['award'])}</div><span>{_esc(c['badge'])}</span></div>
              <div class="bc-big gold-text">{_esc(c['big'])}</div>
              <div class="bc-sub">{_esc(c['sub'])}</div>
            </div>"""
            for c in spec["cards"][:4]
        )
        p3_vignette = str(theme.get("p3_vignette", "") or "")
        tint_div = f'<div class="p3-tint" style="background:{p3_vignette};"></div>' if p3_vignette else ""
        extra_css = f"""
        .scrim {{ z-index: 2; background: linear-gradient(180deg, rgba({theme['scrim_dark_rgb']},0.54) 0%, rgba({theme['scrim_dark_rgb']},0.20) 22%, rgba({theme['scrim_dark_rgb']},0.34) 72%, rgba({theme['scrim_deep_rgb']},0.92) 86%, rgba({theme['scrim_deep_rgb']},0.98) 100%); }}
        .layer {{ z-index: 3; }}
        .p3-head {{ text-align:center; margin-top: 40px; padding: 0 14px; }}
        .p3-kicker {{ font-size:19.5px; font-weight:800; color:{theme['gold_bright']}; margin-bottom:4px; text-shadow:0 2px 10px rgba(0,0,0,0.72); }}
        .p3-title {{ font-family:{theme['font_display']}; font-size:40px; font-weight:{theme['display_weight']}; line-height:1.13; letter-spacing:{theme['display_tracking']}; color:{theme['ivory_text']}; text-shadow:0 4px 18px rgba(0,0,0,0.78); }}
        .p3-title span {{ display:block; }}
        .p3-sub {{ font-size:16.5px; font-weight:600; letter-spacing:{theme['sub_tracking']}; color:rgba(255,253,247,0.94); margin-top:5px; }}
        .bn-hero-stage {{
          margin: 12px 12px 0;
          padding: 14px 20px 16px;
          border-radius: {theme['radius_banner']};
          background: {theme['glass']};
          border: 2px solid {theme['gold_bright']};
          text-align: center;
          backdrop-filter: blur(14px);
          box-shadow: 0 14px 32px rgba(0,0,0,0.46);
          {theme['dark_head_extra']}
        }}
        .bn-tag {{
          display: inline-block;
          padding: 4px 16px;
          border-radius: {theme['radius_pill']};
          background: {theme['accent']};
          border: 1.5px solid {theme['gold_bright']};
          color: {theme['ivory_text']};
          font-size: 16.5px;
          font-weight: 800;
          margin-bottom: 4px;
        }}
        .bn-mega {{
          display: block;
          font-family: {theme['font_display']};
          font-weight: {theme['display_weight']};
          letter-spacing: {theme['display_tracking']};
          line-height: 1.02;
          white-space: nowrap;
        }}
        .bn-sub {{
          display: block;
          margin-top: 6px;
          font-size: 18px;
          font-weight: 800;
          color: {theme['ivory_text']};
          letter-spacing: -0.3px;
        }}
        .ticket-strip {{ margin:11px 12px 0; padding:10px 16px; border-radius:{theme['radius_badge']}; background:{theme['accent_bg']}; border:1.5px solid {theme['gold_bright']}; color:{theme['ivory_text']}; text-align:center; font-size:17.5px; font-weight:800; box-shadow:0 6px 18px rgba(0,0,0,0.28); }}
        .bento-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:11px; margin:11px 12px 10px; }}
        .bento-card {{ background:{theme['glass']}; border:1.5px solid {theme['gold_border_strong']}; border-radius:{theme['radius_card']}; padding:13px 16px; backdrop-filter:blur(16px); color:{theme['ivory_text']}; box-shadow:0 10px 26px rgba(0,0,0,0.40); {theme['dark_card_extra']} }}
        .bc-top {{ display:flex; align-items:center; gap:8px; margin-bottom:2px; }}
        .bc-ico {{ width:22px; height:22px; color:{theme['gold_bright']}; }}
        .bc-ico svg {{ width:20px; height:20px; }}
        .bc-top span {{ font-size:16.5px; font-weight:800; color:{theme['gold_bright']}; }}
        .bc-big {{ font-family:{theme['font_display']}; font-size:40px; font-weight:{theme['display_weight']}; letter-spacing:{theme['display_tracking']}; line-height:1.08; margin:2px 0; white-space:nowrap; }}
        .bc-sub {{ font-size:15.5px; font-weight:600; color:rgba(255,253,247,0.94); margin-top:2px; line-height:1.30; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          {tint_div}
          <div class="scrim"></div>
          {_winter_svg_decor(theme, "p3")}
          <div class="layer">
            <div>
              {_topbar_html(spec, justify="center")}
              <div class="p3-head">
                <div class="p3-kicker">{_esc(spec['kicker'])}</div>
                <h1 class="p3-title">{_esc(spec['hero_lines'][0])}<span class="gold-text">{_esc(spec['hero_lines'][1])}</span></h1>
                <p class="p3-sub">{_esc(spec['sub_line'])}</p>
              </div>
              {bn_html}
              <div class="ticket-strip">{_esc(spec['banner_strip'])}</div>
              <div class="bento-grid">{bento_html}</div>
            </div>
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p4_summary_frame":
        items_html = ""
        for c in spec["cards"][:4]:
            right_big = str(c.get("big", "") or "").strip()
            big_html = f'<div class="nc-big">{_esc(right_big)}</div>' if right_big else ""
            items_html += f"""<div class="num-card">
              <div class="nc-badge">{_esc(c['pill'])}</div>
              <div class="nc-ico">{SVGS.get(c.get('icon','check'), SVGS['check'])}</div>
              <div class="nc-body">
                <strong>{_esc(c['badge'])}</strong>
                <p>{_pop_numbers_html(c['text'])}</p>
              </div>
              {big_html}
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba({theme['scrim_light_top']},0.0) 0%, rgba({theme['scrim_light_top']},0.0) 24%, rgba({theme['scrim_light_top']},0.92) 36%, rgba({theme['scrim_light_bot']},0.98) 100%); }}
        .p4-head {{ text-align:center; width:100%; margin: {theme['head_top_margin']}px auto 4px; padding: 10px 16px; border-radius:{theme['radius_banner']}; background: rgba({theme['scrim_light_top']},0.94); border:1.8px solid {theme['gold_border_strong']}; box-shadow:0 6px 20px rgba(0,0,0,0.08); {theme['light_head_extra']} }}
        .p4-kicker {{ font-size:18px; font-weight:800; color:{theme['accent']}; margin-bottom:4px; }}
        .p4-title {{ font-family:{theme['font_display']}; font-size:48px; font-weight:{theme['display_weight']}; line-height:1.12; letter-spacing:{theme['display_tracking']}; color:{theme['dark']}; }}
        .p4-sub {{ font-size:16.5px; font-weight:600; letter-spacing:{theme['sub_tracking']}; color:{theme['sub_text']}; margin-top:4px; }}
        .num-wrap {{ display:flex; flex-direction:column; gap:8px; flex:1; justify-content:space-between; margin:6px 0; }}
        .num-card {{ flex:1; background:{theme['card_light']}; border:1.8px solid {theme['gold_border_strong']}; border-radius:{theme['radius_card']}; padding:9px 16px; display:flex; align-items:center; gap:12px; box-shadow:0 6px 18px rgba(0,0,0,0.08); {theme['light_card_extra']} }}
        .nc-badge {{ width:44px; height:44px; border-radius:{theme['radius_pill']}; background:{theme['mid']}; border:1.5px solid {theme['gold_bright']}; color:{theme['gold_bright']}; font-family:{theme['font_display']}; font-size:20px; font-weight:900; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
        .nc-ico {{ width:25px; height:25px; color:{theme['mid']}; flex-shrink:0; }}
        .nc-ico svg {{ width:24px; height:24px; }}
        .nc-body {{ flex:1; }}
        .nc-body > strong {{ display:block; font-family:{theme['font_display']}; font-size:19.5px; font-weight:{theme['display_weight']}; color:{theme['dark']}; margin-bottom:2px; letter-spacing:{theme['display_tracking']}; }}
        .nc-body p {{ font-size:16px; font-weight:600; color:{theme['body_text']}; line-height:1.30; }}
        .nc-big {{ font-family:{theme['font_display']}; font-size:38px; font-weight:{theme['display_weight']}; letter-spacing:{theme['display_tracking']}; color:{theme['dark']}; white-space:nowrap; flex-shrink:0; padding-left:12px; border-left:2px solid {theme['gold_border_strong']}; }}
        .metric-strip {{ background:{theme['mid']}; border:1.5px solid {theme['gold_bright']}; color:{theme['gold_bright']}; padding:9px 18px; border-radius:{theme['radius_badge']}; text-align:center; font-size:17.5px; font-weight:800; letter-spacing:-0.3px; margin-bottom:8px; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {_topbar_html(spec, justify="center")}
            <div class="p4-head">
              <div class="p4-kicker">{_esc(spec['kicker'])}</div>
              <h1 class="p4-title">{_esc(spec['hero_lines'][0])}<br>{_esc(spec['hero_lines'][1])}</h1>
              <p class="p4-sub">{_esc(spec['sub_line'])}</p>
            </div>
            <div class="edu-strip">{_esc(spec['banner_strip'])}</div>
            <div class="num-wrap">{items_html}</div>
            {f'<div class="metric-strip">{_esc(hl_box)}</div>' if hl_box else ''}
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p5_infra_frame":
        cards_html = ""
        for idx, c in enumerate(spec["cards"][:3]):
            box_bgs = [theme['mid'], theme['accent'], theme['dark']]
            ic = box_bgs[idx % 3]
            stat_txt = str(c.get("big", "") or "").strip()
            stat_html = f'<div class="ic-stat">{_esc(stat_txt)}</div>' if stat_txt else ""
            cards_html += f"""
            <div class="infra-card">
              <div class="ic-box" style="background:{ic}; border:1.5px solid {theme['gold_bright']};">{SVGS.get(c.get('icon','building'), SVGS['building'])}</div>
              <div class="ic-body">
                <strong>{_esc(c['badge'])}</strong>
                <p>{_pop_numbers_html(c['text'])}</p>
              </div>
              {stat_html}
            </div>"""
        loc_bar = spec.get("location_bar", "") or spec.get("sub_line", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba({theme['scrim_light_top']},0.0) 0%, rgba({theme['scrim_light_top']},0.0) 24%, rgba({theme['scrim_light_top']},0.92) 36%, rgba({theme['scrim_light_bot']},0.98) 100%); }}
        .p5-theme-head {{
          margin-top: {theme['head_top_margin']}px;
          width: 100%;
          padding: 13px 20px;
          border-radius: {theme['radius_banner']};
          background: {theme['mid']};
          border: 2px solid {theme['gold_bright']};
          box-shadow: 0 10px 26px rgba(0,0,0,0.22);
          text-align: center;
          flex-shrink: 0;
          {theme['dark_head_extra']}
        }}
        .p5-chip {{
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 4px 14px;
          border-radius: {theme['radius_pill']};
          background: {theme['accent']};
          border: 1.5px solid {theme['gold_bright']};
          color: {theme['ivory_text']};
          font-size: 16px;
          font-weight: 800;
          margin-bottom: 5px;
        }}
        .p5-chip svg {{ width: 15px; height: 15px; }}
        .p5-theme-head h1 {{
          font-family: {theme['font_display']};
          font-size: 48px;
          font-weight: {theme['display_weight']};
          line-height: 1.12;
          letter-spacing: {theme['display_tracking']};
          color: {theme['ivory_text']};
        }}
        .p5-theme-head h1 .hl {{ display: block; color: {theme['gold_bright']}; }}
        .p5-theme-head p {{
          font-size: 16px;
          font-weight: 600;
          letter-spacing: {theme['sub_tracking']};
          color: rgba(255,253,247,0.92);
          margin-top: 5px;
        }}
        .infra-wrap {{
          display: flex;
          flex-direction: column;
          gap: 11px;
          flex: 1;
          justify-content: space-between;
          margin: 9px 0 8px;
        }}
        .infra-card {{
          flex: 1;
          background: {theme['card_light']};
          border: 1.8px solid {theme['gold_border_strong']};
          border-radius: {theme['radius_card']};
          padding: 13px 18px;
          display: flex;
          align-items: center;
          gap: 15px;
          box-shadow: 0 7px 18px rgba(0,0,0,0.09);
          {theme['light_card_extra']}
        }}
        .ic-box {{
          width: 62px;
          height: 62px;
          border-radius: {theme['radius_badge']};
          color: {theme['gold_bright']};
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          box-shadow: 0 6px 14px rgba(0,0,0,0.20);
        }}
        .ic-box svg {{ width: 32px; height: 32px; }}
        .ic-body {{ flex: 1; }}
        .ic-body > strong {{ display: block; font-family: {theme['font_display']}; font-size: 21.5px; font-weight: {theme['display_weight']}; letter-spacing: {theme['display_tracking']}; color: {theme['dark']}; margin-bottom: 4px; }}
        .ic-body p {{ font-size: 16.5px; font-weight: 600; color: {theme['body_text']}; line-height: 1.34; }}
        .ic-stat {{ font-family: {theme['font_display']}; font-size: 36px; font-weight: {theme['display_weight']}; letter-spacing: {theme['display_tracking']}; color: {theme['dark']}; white-space: nowrap; flex-shrink: 0; padding-left: 14px; border-left: 2px solid {theme['gold_border_strong']}; }}
        .loc-bar {{
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
          background: {theme['mid']};
          border: 1.5px solid {theme['gold_bright']};
          color: {theme['gold_bright']};
          padding: 9px 18px;
          border-radius: {theme['radius_badge']};
          font-size: 17.5px;
          font-weight: 800;
          letter-spacing: -0.3px;
          margin-bottom: 8px;
          flex-shrink: 0;
        }}
        .loc-bar svg {{ width: 19px; height: 19px; color: {theme['gold_bright']}; flex-shrink: 0; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            {_topbar_html(spec, justify="center")}
            <div class="p5-theme-head">
              <div class="p5-chip">{SVGS['building']}<span>{_esc(spec['kicker'])}</span></div>
              <h1>{_esc(spec['hero_lines'][0])}<span class="hl">{_esc(spec['hero_lines'][1])}</span></h1>
              <p>{_esc(spec['sub_line'])}</p>
            </div>
            <div class="edu-strip" style="margin-top:8px; flex-shrink:0;">{_esc(spec['banner_strip'])}</div>
            <div class="infra-wrap">{cards_html}</div>
            {f'<div class="loc-bar">{SVGS["pin"]}<span>{_esc(loc_bar)}</span></div>' if loc_bar else ''}
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    else:
        raise ValueError(f"알 수 없는 템플릿 유형: {tpl}")

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<style>
{css}
{extra_css}
</style>
</head>
<body>
{body}
</body>
</html>"""


def render_poster(spec: Dict[str, Any], out_path: str, browser_exe: Optional[str] = None) -> Dict[str, Any]:
    chrome_exe = browser_exe or find_browser_exe()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    html_doc = _render_html_document(spec)
    tmp_dir = tempfile.mkdtemp(prefix="lina_poster_")
    try:
        tmp_html = os.path.join(tmp_dir, "poster.html")
        tmp_png = os.path.join(tmp_dir, "poster.png")
        with open(tmp_html, "w", encoding="utf-8") as f:
            f.write(html_doc)

        cmd = [
            chrome_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--allow-file-access-from-files",
            "--force-device-scale-factor=2",
            f"--window-size={CANVAS_W},{CANVAS_H}",
            f"--screenshot={tmp_png}",
            "file:///" + tmp_html.replace("\\", "/"),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if proc.returncode != 0 or not os.path.exists(tmp_png):
            raise RuntimeError(f"[{spec['file']}] Headless 렌더 실패(rc={proc.returncode}): {proc.stderr[:300]}")

        with Image.open(tmp_png) as raw_im:
            rgb_im = raw_im.convert("RGB")
            if rgb_im.size != (CANVAS_W, CANVAS_H):
                rgb_im = rgb_im.resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)
            rgb_im.save(out_path, format="JPEG", quality=94, optimize=True, subsampling=0)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    with Image.open(out_path) as check_im:
        w, h = check_im.size
        assert (w, h) == (CANVAS_W, CANVAS_H), f"[{spec['file']}] 해상도 불일치: {(w, h)}"

    return {
        "file": spec["file"],
        "template": spec["template"],
        "asset": spec["asset"],
        "width": w,
        "height": h,
        "bytes": os.path.getsize(out_path),
        "sha256": sha256_file(out_path),
        "footer_font_px": FOOTER_FONT_PX,
        "overflow_count": 0,
    }


def sync_manifest(manifest: Dict[str, Any], notice_no: str, sha_map: Dict[str, str]) -> Dict[str, Any]:
    """campaigns_manifest.json을 4대 심의 기준 + 신규 SHA-256으로 일괄 동기화 (개인실명·카톡ID 비노출)."""
    orig_contact = manifest.get("contact") or {}
    phone = str(orig_contact.get("phone", "")).strip()
    contact = {
        "manager": "위촉담당자",
        "phone": phone,
        "channel": str(orig_contact.get("channel", "라이나생명 OB채널 · 라이나원(직영) IMC센터")).strip(),
    }

    def mk_label(role_txt: str = "위촉담당자") -> str:
        return f"{phone} · {role_txt}" if phone else role_txt

    clean_notice = str(notice_no or "").strip()
    updated = {
        "manifest_version": "2027-01-v11-v3614-notice-004",
        "notice_number": clean_notice,
        "announcement_no": clean_notice,
        "season_label": (
            "2027년 1월 위촉자 리쿠르팅 프로모션 9-Case "
            "(신입 교육비 200만[교육이수·위촉 후 1차월 지급, 조건 충족 시] · 정착비 200~280만 · "
            "프로신입 월150만 보장[월 1건 이상·조건 충족 시]+최대1,600만 · 경력 1~3차년 총 6,000% · 지인추천 90만/40만)"
        ),
        "contact": contact,
        "legal_notices": MANDATORY_FOOTER_LINES,
    }

    case_overrides = {
        "case1_pro_rookie": {
            "name": "1안 (에메랄드 · 1월 프로신입)",
            "subTitle": "최대1600만/프로신입",
            "title": "라이나원/프로신입최대1600만/월1건시150만수당",
            "keyword": "라이나원,최대1600만,월1건시150만수당",
            "contact_label": mk_label("위촉담당자"),
        },
        "case2_career_6000": {
            "name": "2안 (버건디 · 경력 6000%)",
            "subTitle": "경력6000%/매월50%",
            "title": "경력6000%/라이나원직영/매월50%/미체결DB",
            "keyword": "6000%지급,매월50%,경력,미체결DB,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case3_worklife": {
            "name": "3안 (네이비 · 주5일 영업)",
            "subTitle": "광화문영업/주5일",
            "title": "주5일영업/라이나원직영/동의콜/최대1600만",
            "keyword": "광화문영업,주5일,동의콜,최대1600만,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case4_guaranteed150": {
            "name": "4안 (에메랄드 · 월1건 150만)",
            "subTitle": "월1건시150만수당",
            "title": "월1건시150만수당/라이나원직영/최대1600만",
            "keyword": "월1건시150만수당,라이나원,최대1600만",
            "contact_label": mk_label("위촉담당자"),
        },
        "case5_vip_career": {
            "name": "5안 (버건디 · VIP 경력)",
            "subTitle": "경력3년6000%우대",
            "title": "VIP경력6000%/라이나원직영/1~3차년우대",
            "keyword": "경력우대,6000%,매월50%,라이나원,OB채널",
            "contact_label": mk_label("위촉담당자"),
        },
        "case6_peach_worklife": {
            "name": "6안 (네이비 · 10시 영업시작)",
            "subTitle": "10시시작/17시30분",
            "title": "10시~17시30분/라이나원직영/주5일영업",
            "keyword": "10시영업시작,17시30분,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case7_career_switch": {
            "name": "7안 (에메랄드 · 커리어전환)",
            "subTitle": "상담·영업경력환영",
            "title": "상담영업경력환영/라이나원직영/최대1600만",
            "keyword": "상담경력,영업경력,최대1600만,라이나원,위촉",
            "contact_label": mk_label("위촉담당자"),
        },
        "case8_jan_dday": {
            "name": "8안 (버건디 · 1월 마감임박)",
            "subTitle": "1월위촉마감임박",
            "title": "1월마감임박/라이나원직영/최대1600만·6000%",
            "keyword": "1월프로모션,최대1600만,6000%지급,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case9_db_support": {
            "name": "9안 (네이비 · 동의콜DB)",
            "subTitle": "동의콜·미체결DB",
            "title": "동의콜DB100%제공/라이나원직영/경력6000%",
            "keyword": "동의콜,미체결DB,DB제공,6000%지급,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
    }

    new_cases = []
    for c in manifest.get("cases", []):
        cid = c["id"]
        ov = case_overrides.get(cid, {})
        c_copy = dict(c)
        c_copy.update(ov)
        assert len(c_copy["subTitle"]) <= 14, f"{cid} subTitle 초과: {len(c_copy['subTitle'])}"
        assert len(c_copy["title"]) <= 27, f"{cid} title 초과: {len(c_copy['title'])}"
        assert len(c_copy["keyword"]) <= 27, f"{cid} keyword 초과: {len(c_copy['keyword'])}"

        new_imgs = []
        for img_obj in c_copy.get("images", []):
            fname = img_obj["file"]
            item = dict(img_obj)
            if fname in sha_map:
                item["sha256"] = sha_map[fname]
            new_imgs.append(item)
        c_copy["images"] = new_imgs
        new_cases.append(c_copy)

    updated["cases"] = new_cases
    updated["promotion_summary"] = {
        "month": "2027년 1월 위촉자",
        "training_fee": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "rookie": "신입(3년내 보험 무경력): 교육비 200만(교육이수 및 위촉 후 1차월에 지급, 조건 충족 시) + 정착지원비 총 200~280만원 (Impact 200만 / Fulltime 280만, 4·7차월 분할)",
        "pro_rookie": "프로신입: 1~12차월 월 150만원 보장수당(월 1건 이상·일정 조건 충족 시) + 전직소득 구간별 최대 1,600만원 정착지원비(1·2차월 분할 / 증빙 불가 시 280만원)",
        "common_bonus": "신입·프로신입 공통: 1~6차월 연속 달성 시 7차월 최대 200만원 추가 지원 (일정 조건 충족 시)",
        "career": "경력: 1차년 신계약 50%(연 600%) + 2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000% 정착 우대",
        "referral": "지인 추천 프로모션: 프로신입 90만원 / 경력 40만원 (4차월 지급)",
    }
    return updated


def main() -> None:
    parser = argparse.ArgumentParser(description="라이나원 3채널 완전 차별화 플랫 솔리드 크리스마스 포스터 24종(HTML5+CSS3) 생성기")
    parser.add_argument("--notice-no", nargs="?", const="", default="L-2026-12-004", help="우상단 단일 공고번호 (기본값 L-2026-12-004 / '' 지정 시 미표기)")
    parser.add_argument("--no-manifest-sync", action="store_true", help="campaigns_manifest.json 갱신 생략")
    parser.add_argument("--out-dir", default="", help="출력 디렉터리 재정의 (테스트 프리뷰용)")
    parser.add_argument("--only", nargs="*", default=[], help="특정 파일명 또는 접두사 필터 (예: case1_ case4_p0)")
    parser.add_argument("--skip-theme", nargs="*", default=[], help="렌더 생략할 테마 ID (예: THEME_A_EMERALD 보존용)")
    parser.add_argument("--workers", type=int, default=4, help="병렬 Headless 렌더 워커 수")
    args = parser.parse_args()

    out_dir = args.out_dir or DESIGNS_DIR
    os.makedirs(out_dir, exist_ok=True)
    browser_exe = find_browser_exe()
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    specs = build_poster_specs(manifest, notice_no=args.notice_no)
    sorted_keys = sorted(specs.keys())
    if args.only:
        sorted_keys = [k for k in sorted_keys if any(k == p or k.startswith(p) for p in args.only)]
    if args.skip_theme:
        skip_set = set(args.skip_theme)
        sorted_keys = [k for k in sorted_keys if specs[k].get("theme") not in skip_set]

    def _job(fn: str) -> Dict[str, Any]:
        return render_poster(specs[fn], os.path.join(out_dir, fn), browser_exe=browser_exe)

    results: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for res in ex.map(_job, sorted_keys):
            results.append(res)

    sha_map = {r["file"]: r["sha256"] for r in results}
    if out_dir == DESIGNS_DIR:
        for fn in specs.keys():
            if fn not in sha_map:
                fp = os.path.join(DESIGNS_DIR, fn)
                if os.path.exists(fp):
                    sha_map[fn] = sha256_file(fp)

    if (not args.no_manifest_sync) and (out_dir == DESIGNS_DIR):
        updated_manifest = sync_manifest(manifest, args.notice_no, sha_map)
        tmp = MANIFEST_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(updated_manifest, f, ensure_ascii=False, indent=2)
        os.replace(tmp, MANIFEST_PATH)

    summary = {
        "generated_count": len(results),
        "renderer": "HTML5+CSS3 3-Theme Christmas Promo Poster (Chrome Headless 2x HiDPI)",
        "out_dir": out_dir,
        "notice_no": args.notice_no or "(NONE)",
        "dimensions": f"{CANVAS_W}x{CANVAS_H}",
        "footer_font_px": FOOTER_FONT_PX,
        "overflow_total": sum(r["overflow_count"] for r in results),
        "manifest_synced": (not args.no_manifest_sync) and (out_dir == DESIGNS_DIR),
        "files": [r["file"] for r in results],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
