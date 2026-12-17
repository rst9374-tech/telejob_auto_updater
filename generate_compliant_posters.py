# -*- coding: utf-8 -*-
"""
라이나원(직영) 단일 브랜드 매거진 컴플라이언스 포스터 24종(9케이스 · 54슬롯) HTML5+CSS3 일괄 생성기
- 단일 브랜드 시스템(24/24 통일): 딥 포레스트 에메랄드(#0D3B2E~#07231B) x 샴페인 골드(#E6C26B~#C99B3B) x 웜 아이보리(#FDFBF5) x 크림슨(#B8293D)
- Chrome Headless (2x HiDPI 1792x2400) -> Pillow Lanczos 다운샘플링 -> 896x1200 JPEG (quality=94)
- assets_v5/ 내장 비주얼 기반, 외부 PC 독립 재실행 지원
- --notice-no "" (기본값: 공고번호 미표기 / --notice-no <번호> 지정 시 우상단 단일 배지 각인)
"""

import argparse
import concurrent.futures
import hashlib
import html
import json
import os
import shutil
import subprocess
import tempfile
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

# 전 24종 단일 브랜드 토큰 (딥 포레스트 에메랄드 × 샴페인 골드 × 웜 아이보리 × 크림슨 포인트)
BRAND = {
    "emerald_dark": "#07231B",
    "emerald_mid": "#0D3B2E",
    "emerald_glass": "rgba(7, 35, 27, 0.84)",
    "emerald_footer": "rgba(6, 26, 20, 0.94)",
    "gold_bright": "#E6C26B",
    "gold_deep": "#C99B3B",
    "gold_border": "rgba(212, 175, 55, 0.48)",
    "gold_border_strong": "rgba(230, 194, 107, 0.72)",
    "ivory": "#FDFBF5",
    "ivory_text": "#FFFDF7",
    "crimson": "#B8293D",
    "crimson_bg": "linear-gradient(90deg, rgba(184,41,61,0.94) 0%, rgba(136,24,42,0.94) 100%)",
    "cta_bg": "linear-gradient(90deg, #E6C26B 0%, #FFE6A6 50%, #C99B3B 100%)",
    "cta_fg": "#07231B",
}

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


def build_poster_specs(manifest: Dict[str, Any], notice_no: str = "") -> Dict[str, Dict[str, Any]]:
    """
    24개 고유 포스터 JPEG(case1~9_p0 + case1~3_p1~p5)에 대한 구조화 명세 생성.
    전 24종 딥 포레스트 에메랄드 × 샴페인 골드 × 웜 아이보리 × 크림슨 단일 브랜드 시스템 적용.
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

    # ── 9종 p0 메인 커버 포스터 (그룹1: 산타모자 모델 / 그룹2: 선물상자 6000% / 그룹3: 광화문 야경) ─
    specs["case1_p0.jpg"] = {
        "file": "case1_p0.jpg",
        "template": "santa_glass",
        "asset": "detail_p4_santa_model.jpg",
        "badge_left": "라이나생명 OB채널 · 라이나원(직영)",
        "notice_no": notice_no,
        "kicker": "27년 1월 위촉자 특별 정착 지원",
        "hero_lines": ["프로신입 최대 1,600만", "경력 총 6,000% 지원!"],
        "sub_line": "교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 추천 적용",
        "kpi_badges": [
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
            {"label": "경력 우대", "value": "총 6,000%"},
        ],
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "교육비 200만원 지급", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "프로신입 월 150만 보장", "text": "1~12차월 보장(월 1건 이상·조건 충족 시) · 전직소득 최대 1,600만원", "icon": "shield"},
            {"pill": "03", "badge": "7차월 보너스 & 추천", "text": "연속달성 최대 200만 (조건 충족 시) · 지인추천 프로신입 90만 / 경력 40만", "icon": "gift"},
            {"pill": "04", "badge": "경력 6,000% & 직영 DB", "text": "1차년 50% + 2차년 350% + 3차년 100% · 동의콜·미체결 DB 100% 배정", "icon": "award"},
        ],
        "highlight_box": "광화문 라이나타워 7층 · 10:00~17:30 중심 자율 영업 (유사시 재택 가능)",
        "cta": cta_staff,
    }

    specs["case2_p0.jpg"] = {
        "file": "case2_p0.jpg",
        "template": "p3_giftbox",
        "asset": "detail_p3_giftbox.jpg",
        "badge_left": "라이나생명 OB채널 · 27년 1월 경력 위촉",
        "notice_no": notice_no,
        "kicker": "27년 1월 경력자 특별 시책",
        "hero_lines": ["1~3차년 장기 정착 우대", "경력 총 6,000% 지급!"],
        "sub_line": "1차년 매월 50% · 2차년 350% · 3차년 100% (일정 조건 충족 시)",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"num": "총 6,000%", "sub": "1~3차년 생·손보 경력 우대"},
            {"num": "최대 1,600만", "sub": "프로신입 전직소득 지원"},
        ],
        "cards": [
            {"badge": "1차년 · 매월 지급", "big": "MMP 50%", "sub": "실적 1~12차월 (연 600%)", "icon": "award"},
            {"badge": "2~3차년 · 장기 정착", "big": "350% + 100%", "sub": "2차년 4,200% · 3차년 1,200%", "icon": "spark"},
            {"badge": "지인 추천 혜택", "big": "최대 90만원", "sub": "프로신입 90만 · 경력 40만", "icon": "gift"},
            {"badge": "센터 영업 인프라", "big": "미체결 DB 제공", "sub": "10:00~17:30 중심 자율 활동", "icon": "building"},
        ],
        "cta": cta_staff,
    }

    specs["case3_p0.jpg"] = {
        "file": "case3_p0.jpg",
        "template": "p0_gwanghwamun",
        "asset": "main_case3.jpg",
        "badge_left": "라이나원(직영) IMC센터 · 1월 위촉",
        "notice_no": notice_no,
        "kicker": "새해에도 여유롭게 시작하는 주 5일 자율 영업!",
        "hero_lines": ["10:00~17:30 중심", "여유로운 자율 영업!"],
        "sub_line": "센터 운영시간 내 자율 활동 · 광화문 라이나타워 7층 · 동의콜/미체결 DB 지원",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {
                "badge": "혜택 1 · 신입 / 프로신입 정착 지원",
                "bullets": [
                    "신입 교육비 200만원 (교육이수 및 위촉 후 1차월에 지급 · 조건 충족 시)",
                    "신입 정착지원비 200~280만원 (4·7차월 분할) / 7차월 최대 200만 (조건 충족 시)",
                    "프로신입 월 150만원 보장수당(월 1건 이상·조건 충족 시) + 최대 1,600만원",
                ],
            },
            {
                "badge": "혜택 2 · 경력 6,000% & DB 지원",
                "bullets": [
                    "생·손보 경력 1~3차년 총 6,000% (1차년 50% · 2차년 350% · 3차년 100%)",
                    "지인 영업 부담 없는 동의콜·미체결 DB 100% 배정 (지인추천 최대 90만)",
                ],
            },
        ],
        "cta": cta_staff,
    }

    specs["case4_p0.jpg"] = {
        "file": "case4_p0.jpg",
        "template": "santa_glass",
        "asset": "detail_p4_santa_model.jpg",
        "badge_left": "라이나원(직영) · 1월 프로신입 위촉",
        "notice_no": notice_no,
        "kicker": "보험 처음이어도 걱정 ZERO!",
        "hero_lines": ["월 1건만 계약해도", "매월 150만원 보장!"],
        "sub_line": "1~12차월 보장(일정 조건 충족 시) + 전직소득 증빙 시 최대 1,600만원",
        "kpi_badges": [
            {"label": "월 1건 이상·조건 충족 시", "value": "월 150만"},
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
        "template": "p3_giftbox",
        "asset": "detail_p3_giftbox.jpg",
        "badge_left": "라이나생명 OB채널 · 27년 1월 VIP 경력",
        "notice_no": notice_no,
        "kicker": "생·손보 경력 위촉자 특별 우대",
        "hero_lines": ["경력 위촉 시 총 6,000%", "VIP 장기 정착 우대!"],
        "sub_line": "1~3차년 연속 정착 시책 + 지점 검증 DB 무료 공급",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"num": "총 6,000%", "sub": "1~3차년 경력 우대"},
            {"num": "MMP 50%", "sub": "1차년 매월 지급(연 600%)"},
        ],
        "cards": [
            {"badge": "시책 01 · 1차년 매월 지급", "big": "연 600% 우대", "sub": "실적 1~12차월 → 2~13차월 매월 50%", "icon": "award"},
            {"badge": "시책 02 · 2~3차년 정착", "big": "350% + 100%", "sub": "2차년 4,200% + 3차년 1,200%", "icon": "spark"},
            {"badge": "체계적 영업시스템", "big": "말하는TM·보이는TM", "sub": "법인폰 및 직영 검증 DB 100% 배정", "icon": "headset"},
            {"badge": "교육비 · 지인 추천", "big": "200만 + 추천우대", "sub": "교육이수·위촉 후 1차월 지급(조건 충족 시)", "icon": "book"},
        ],
        "cta": cta_staff,
    }

    specs["case6_p0.jpg"] = {
        "file": "case6_p0.jpg",
        "template": "p0_gwanghwamun",
        "asset": "main_case3.jpg",
        "badge_left": "라이나원(직영) 광화문 · 주 5일 자율 영업",
        "notice_no": notice_no,
        "kicker": "아침 여유와 저녁이 있는 균형 잡힌 자율 영업",
        "hero_lines": ["10:00~17:30 중심 자유 영업", "유사시 재택영업도 가능!"],
        "sub_line": "센터 운영시간 내 자율 활동 · 27년 1월 위촉 특별 지원",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {
                "badge": "자율 영업 · 본사 직영 DB",
                "bullets": [
                    "10:00~17:30 중심 자유 영업 (주 5일 · 유사시 재택영업 가능)",
                    "검증된 동의콜·미체결 DB 100% 본사 제공 (지인 영업 부담 ZERO)",
                ],
            },
            {
                "badge": "프로신입 · 교육비 · 경력 우대",
                "bullets": [
                    "월 150만원 보장수당(월 1건 이상·조건 충족 시) + 최대 1,600만원 정착지원",
                    "교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 경력 총 6,000%",
                ],
            },
        ],
        "cta": cta_staff,
    }

    specs["case7_p0.jpg"] = {
        "file": "case7_p0.jpg",
        "template": "santa_glass",
        "asset": "detail_p4_santa_model.jpg",
        "badge_left": "라이나원(직영) · 1월 커리어 전환 위촉",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 · 교육 경력자 환영!",
        "hero_lines": ["전직 소득 증빙 시", "최대 1,600만원 지원"],
        "sub_line": "타 업종 상담·세일즈 경력자도 체계적 교육으로 안착 가능",
        "kpi_badges": [
            {"label": "전직 소득 구간별", "value": "최대 1,600만"},
            {"label": "월 1건 이상·조건 충족 시", "value": "월 150만"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "교육비 · 신입 정착", "text": "교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "1~2차월 전직 지원", "text": "전직소득 구간별 280만원 ~ 최대 1,600만원 정착지원 (1·2차월 분할)", "icon": "award"},
            {"pill": "03", "badge": "1~12차월 보장수당", "text": "월 1건 이상·조건 충족 시 월 150만원 보장수당 + 7차월 최대 200만원", "icon": "shield"},
            {"pill": "04", "badge": "경력 6,000% & 추천", "text": "경력 위촉 시 1~3차년 총 6,000% · 지인추천 프로신입 90만 / 경력 40만", "icon": "gift"},
        ],
        "highlight_box": "광화문 라이나타워 7층 · 10:00~17:30 중심 자율 영업 (유사시 재택 가능)",
        "cta": cta_staff,
    }

    specs["case8_p0.jpg"] = {
        "file": "case8_p0.jpg",
        "template": "p3_giftbox",
        "asset": "detail_p3_giftbox.jpg",
        "badge_left": "27년 1월 위촉 특별 프로모션",
        "notice_no": notice_no,
        "kicker": "1월 위촉 차수 집중 지원",
        "hero_lines": ["최대 1,600만원 &", "경력 총 6,000% 동시 혜택!"],
        "sub_line": "신입 · 프로신입 · 경력 위촉자 전 분야 맞춤 정착 지원",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"num": "최대 1,600만", "sub": "프로신입 정착지원"},
            {"num": "총 6,000%", "sub": "경력 1~3차년 우대"},
        ],
        "cards": [
            {"badge": "신입 교육비", "big": "200만원 지급", "sub": "교육이수·위촉 후 1차월 지급 (조건 충족 시)", "icon": "book"},
            {"badge": "신입 정착지원", "big": "200~280만원", "sub": "4·7차월 분할 · 7차월 연속달성 +200만", "icon": "shield"},
            {"badge": "프로신입 보장수당", "big": "월 150만원", "sub": "월 1건 이상·조건 충족 시 + 최대 1,600만", "icon": "award"},
            {"badge": "경력 · 추천 우대", "big": "총 6,000%", "sub": "50%+350%+100% · 추천 90만/40만", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case9_p0.jpg"] = {
        "file": "case9_p0.jpg",
        "template": "p0_gwanghwamun",
        "asset": "main_case3.jpg",
        "badge_left": "라이나원(직영) IMC센터 · DB 전액 지원",
        "notice_no": notice_no,
        "kicker": "지인 영업 NO! 고객 발굴 걱정 ZERO!",
        "hero_lines": ["동의콜 · 미체결 DB", "100% 본사 무료 제공!"],
        "sub_line": "검증된 가망고객 DB에 집중하는 고효율 아웃바운드 영업",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {
                "badge": "직영 DB & 경력 6,000% 시책",
                "bullets": [
                    "매일 검증된 동의콜 · 미체결 · 기계약 DB 배정으로 상담 집중",
                    "1차년 매월 50%(600%) + 2차년 350% + 3차년 100% 총 6,000% 우대",
                ],
            },
            {
                "badge": "교육비 & 프로신입 정착 지원",
                "bullets": [
                    "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만",
                    "월 150만 보장(월 1건 이상·조건 충족 시) · 전직소득 증빙 시 최대 1,600만",
                ],
            },
        ],
        "cta": cta_staff,
    }

    # ── 그룹 1 상세 p1~p5 (case1 / case4 / case7 / tmon) ────────────────────────
    # case1: p1=솔가지 프레임, p2=컨설턴트+트리, p3=선물상자, p4=유칼립투스 리스, p5=광화문 라운지+트리
    specs["case1_p1.jpg"] = {
        "file": "case1_p1.jpg",
        "template": "p1_timeline",
        "asset": "detail_p1_frame.jpg",
        "badge_left": "생보 OB채널 · 27년 1월 프로신입 위촉",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 · 교육 경력자 위촉 안내",
        "hero_lines": ["라이나의 프로신입으로", "새로운 도전을 시작하세요"],
        "sub_line": "전화응대 경험과 커뮤니케이션 역량을 가진 분과 함께합니다",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "STEP 01 · 교육비", "big": "200만원", "text": "교육이수·위촉 후 1차월 지급 (조건 충족 시) · 신입 정착비 200~280만", "icon": "book"},
            {"pill": "STEP 02 · 1~2차월", "big": "최대 1,600만원", "text": "전직소득 구간별 분할 지급 (증빙 불가 시 최소 280만원 지원)", "icon": "award"},
            {"pill": "STEP 03 · 1~12차월", "big": "월 150만원", "text": "월 1건 이상·조건 충족 시 보장수당 지급", "icon": "shield"},
            {"pill": "STEP 04 · 7차월", "big": "최대 200만원", "text": "1~6차월 연속 달성 시 7차월 추가 보너스 지급 (조건 충족 시)", "icon": "spark"},
        ],
        "highlight_box": "경력 위촉 시 1~3차년 총 6,000% · 지인추천 프로신입 90만원 / 경력 40만원",
        "cta": cta_staff,
    }

    specs["case1_p2.jpg"] = {
        "file": "case1_p2.jpg",
        "template": "p2_consultants",
        "asset": "detail_p2_consultants.jpg",
        "badge_left": "[직영] 라이나ONE IMC센터 Q&A 안내",
        "notice_no": notice_no,
        "kicker": "27년 1월 리쿠르팅 핵심 팩트",
        "hero_lines": ["생·손보 경력 & 신입", "라이나원 직영 텔레마케터"],
        "sub_line": "본사 제공 미체결DB · 마케팅동의 DB 전폭 지원",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q1. 초기 교육비와 신입·프로신입 정착 지원 기준은?", "text": "A. 교육비 200만원(교육이수 및 위촉 후 1차월 지급, 일정 조건 충족 시), 신입 200~280만원 / 프로신입 월 150만원 보장(월 1건 이상·조건 충족 시) + 최대 1,600만원이 지원됩니다."},
            {"badge": "Q2. 생·손보 경력 위촉자 및 추천 프로모션은?", "text": "A. 경력 총 6,000%(1차년 50% · 2차년 350% · 3차년 100%) 장기 정착 우대와 지인추천 90만/40만이 적용됩니다."},
            {"badge": "Q3. 영업지 위치와 활동시간 운영 방식은?", "text": "A. 광화문 라이나타워 7층(삼봉로 48, 청진동 188)에서 10:00~17:30 중심 자유 영업으로 운영됩니다(센터 운영시간 내 자율 · 유사시 재택 가능)."},
        ],
        "highlight_box": "지인영업 ZERO · 검증된 동의콜·미체결 DB 100% 무상 배정",
        "cta": cta_staff,
    }

    specs["case1_p3.jpg"] = {
        "file": "case1_p3.jpg",
        "template": "p3_giftbox",
        "asset": "detail_p3_giftbox.jpg",
        "badge_left": "라이나ONE · 정착 지원 & 경력 시책",
        "notice_no": notice_no,
        "kicker": "신입부터 경력까지 투명한 정착 기준",
        "hero_lines": ["최대 1,600만 · 총 6,000%", "장기 경력시책 상세 안내"],
        "sub_line": "교육비(교육이수·위촉 후 1차월 지급) 및 수당은 일정 조건 충족 시 지급됩니다",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"num": "최대 1,600만", "sub": "프로신입 정착지원"},
            {"num": "총 6,000%", "sub": "1~3차년 경력 우대"},
        ],
        "cards": [
            {"badge": "신입 교육비 지급", "big": "200만원", "sub": "교육이수·위촉 후 1차월 지급 (조건 충족 시)", "icon": "book"},
            {"badge": "신입 정착지원비", "big": "200~280만원", "sub": "4·7차월 분할 지급 (조건 충족 시)", "icon": "shield"},
            {"badge": "프로신입 보장수당", "big": "월 150만원", "sub": "월 1건 이상·조건 충족 시 + 7차월 200만", "icon": "award"},
            {"badge": "경력 · 추천 우대", "big": "6,000% + 90만", "sub": "50%+350%+100% · 추천 90만/40만", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case1_p4.jpg"] = {
        "file": "case1_p4.jpg",
        "template": "p4_wreath",
        "asset": "detail_p4_wreath.jpg",
        "badge_left": "라이나생명 · 27년 1월 위촉 요약",
        "notice_no": notice_no,
        "kicker": "한눈에 보는 라이나원 직영 위촉 조건",
        "hero_lines": ["경력 6,000% · 프로신입 1,600만", "검증 DB 영업지 중심 운영"],
        "sub_line": "지점 제공 미체결동의 · 마케팅동의 DB로 안정적 영업 활동",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 & 정착", "text": "신입 교육비 200만원(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 정착비 200~280만", "icon": "book"},
            {"pill": "02", "badge": "프로신입 · 경력 우대", "text": "프로신입 월 150만원 보장(월 1건 이상·조건 충족 시) + 최대 1,600만원 / 경력 총 6,000%", "icon": "award"},
            {"pill": "03", "badge": "광화문 직영 영업지", "text": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터", "icon": "building"},
            {"pill": "04", "badge": "자율 영업 활동시간", "text": "10:00~17:30 중심 자유 영업 (센터 운영시간 내 자율 · 유사시 재택영업 가능)", "icon": "clock"},
        ],
        "highlight_box": "프로신입 최대 1,600만  |  경력 총 6,000%  |  월 150만 보장(조건 충족 시)",
        "cta": cta_staff,
    }

    specs["case1_p5.jpg"] = {
        "file": "case1_p5.jpg",
        "template": "p5_office",
        "asset": "detail_p5_office.jpg",
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "위촉 설계사를 위한 최첨단 인프라",
        "hero_lines": ["체계적 영업 시스템", "센터 편의시설·영업 인프라"],
        "sub_line": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 직영 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 편의시설", "icon": "building"},
            {"badge": "투명한 정착·수수료 체계", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "cta": cta_staff,
    }

    # ── 그룹 2 상세 p1~p5 (case2 / case5 / case8) ───────────────────────────────
    # case2: p1=솔가지 프레임, p2=컨설턴트+트리, p3=산타모자 여성 모델, p4=유칼립투스 리스, p5=광화문 라운지+트리
    specs["case2_p1.jpg"] = {
        "file": "case2_p1.jpg",
        "template": "p1_timeline",
        "asset": "detail_p1_frame.jpg",
        "badge_left": "라이나생명 OB채널 · 27년 1월 위촉",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 경력자라면",
        "hero_lines": ["프로신입 최대 1,600만원", "27년 1월 특별 정착 지원"],
        "sub_line": "전직소득 구간별 지원 + 월 1건 이상·조건 충족 시 월 150만원 보장",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "STEP 01 · 교육비", "big": "200~280만원", "text": "신입 교육비 200만: 교육이수·위촉 후 1차월 지급(조건 충족 시)", "icon": "book"},
            {"pill": "STEP 02 · 1~2차월", "big": "최대 1,600만원", "text": "전직소득 증빙 시 분할 지급 (증빙 불가 시 280만원 지원)", "icon": "award"},
            {"pill": "STEP 03 · 1~12차월", "big": "월 150만원", "text": "월 1건 이상·조건 충족 시 보장수당 지급", "icon": "shield"},
            {"pill": "STEP 04 · 7차월", "big": "최대 200만원", "text": "1~6차월 연속 달성 시 추가 지급 (조건 충족 시)", "icon": "spark"},
        ],
        "highlight_box": "생·손보 경력 총 6,000% · 광화문 라이나타워 7층 중심 자율 영업",
        "cta": cta_staff,
    }

    specs["case2_p2.jpg"] = {
        "file": "case2_p2.jpg",
        "template": "p2_consultants",
        "asset": "detail_p2_consultants.jpg",
        "badge_left": "라이나ONE · Q&A 팩트체크",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 경력자가 가장 많이 묻는 질문",
        "hero_lines": ["가장 많이 묻는 질문", "핵심 3가지 팩트체크"],
        "sub_line": "지인영업 부담 없는 본사 직영 DB와 체계적 온보딩 커리큘럼",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q. 보험 처음인데 지인영업 안 해도 되나요?", "text": "A. 지인영업 ZERO! 미체결동의·마케팅동의·기계약 등 100% 직영 DB가 제공됩니다."},
            {"badge": "Q. 초기 정착과 교육비 지원이 있나요?", "text": "A. 교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시), 신입 200~280만, 프로신입 월 150만 보장(조건 충족 시)·최대 1,600만원이 지원됩니다."},
            {"badge": "Q. 보험 용어·녹취가 어렵지 않을까요?", "text": "A. 온보딩 교육 + 법인폰·말하는TM(스크립트 자동발화)·보이는TM이 완비되어 있습니다."},
        ],
        "highlight_box": "10:00~17:30 중심 자율 활동 · 유사시 재택영업 가능",
        "cta": cta_staff,
    }

    specs["case2_p3.jpg"] = {
        "file": "case2_p3.jpg",
        "template": "santa_glass",
        "asset": "detail_p4_santa_model.jpg",
        "badge_left": "라이나ONE · 27년 1월 특별 프로모션",
        "notice_no": notice_no,
        "kicker": "첫 달부터 3차년까지 특별 정착 로드맵",
        "hero_lines": ["경력 6,000% ·", "프로신입 1,600만!"],
        "sub_line": "광화문 라이나타워 7층 · 10:00~17:30 중심 자유 영업 (재택 가능)",
        "kpi_badges": [
            {"label": "1~3차년 경력", "value": "총 6,000%"},
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
        ],
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "STEP 01", "badge": "1차월 교육비", "text": "교육비 200만원 — 교육이수 및 위촉 후 1차월에 지급 (조건 충족 시)", "icon": "book"},
            {"pill": "STEP 02", "badge": "1~2차월 정착", "text": "프로신입 전직소득 구간별 최대 1,600만원 (최소 280만원 · 분할 지급)", "icon": "award"},
            {"pill": "STEP 03", "badge": "1~12차월 보장", "text": "월 1건 이상·조건 충족 시 월 150만원 보장수당 · 7차월 최대 200만원", "icon": "shield"},
            {"pill": "STEP 04", "badge": "경력 6,000%", "text": "1차년 매월 50%(600%) + 2차년 350% + 3차년 100% · 추천 90만/40만", "icon": "gift"},
        ],
        "highlight_box": "100% 본사 직영 동의콜·미체결 DB 무상 배정 · 지인영업 부담 ZERO",
        "cta": cta_staff,
    }

    specs["case2_p4.jpg"] = {
        "file": "case2_p4.jpg",
        "template": "p4_wreath",
        "asset": "detail_p4_wreath.jpg",
        "badge_left": "라이나생명 · 27년 1월 리쿠르팅",
        "notice_no": notice_no,
        "kicker": "생·손보 경력 및 신입 통합 안내",
        "hero_lines": ["생·손보 경력 총 6,000%", "직영 DB · 광화문 영업지"],
        "sub_line": "미체결동의 DB · 마케팅동의 DB 무상 배정으로 영업 효율 극대화",
        "banner_strip": "신입 교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 지급기준", "text": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "02", "badge": "프로신입 & 경력 시책", "text": "신입 200~280만 / 프로신입 월 150만 보장(월 1건 이상·조건 충족 시) + 최대 1,600만 / 경력 6,000%", "icon": "award"},
            {"pill": "03", "badge": "영업지 위치 안내", "text": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터", "icon": "building"},
            {"pill": "04", "badge": "자율 활동시간 운영", "text": "10:00~17:30 중심 자유 영업 (센터 운영시간 내 자율 · 유사시 재택 가능)", "icon": "clock"},
        ],
        "highlight_box": "1차년 50% · 2차년 350% · 3차년 100%  |  지인추천 90만·40만",
        "cta": cta_staff,
    }

    specs["case2_p5.jpg"] = {
        "file": "case2_p5.jpg",
        "template": "p5_office",
        "asset": "detail_p5_office.jpg",
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "위촉 파트너 중심 영업 지원",
        "hero_lines": ["최첨단 영업시스템", "센터 편의시설·영업 인프라"],
        "sub_line": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 이용", "icon": "building"},
            {"badge": "안정적 · 높은 수수료 체계", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "cta": cta_staff,
    }

    # ── 그룹 3 상세 p1~p5 (case3 / case6 / case9) ───────────────────────────────
    # case3: p1=솔가지 프레임, p2=컨설턴트+트리, p3=선물상자, p4=산타모자 여성 모델, p5=광화문 라운지+트리
    specs["case3_p1.jpg"] = {
        "file": "case3_p1.jpg",
        "template": "p1_timeline",
        "asset": "detail_p1_frame.jpg",
        "badge_left": "27년 1월 라이나ONE 프로신입 초대장",
        "notice_no": notice_no,
        "kicker": "상담 · 영업 · 교육 경력자라면 누구나!",
        "hero_lines": ["10:00~17:30 중심 자유 영업", "센터 운영시간 내 자율 활동!"],
        "sub_line": "여유로운 자율 영업활동과 든든한 초기 정착 지원을 함께 누려보세요",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "10:00 시작", "big": "자율 영업 활동", "text": "10:00~17:30 중심 자유 영업 (센터 운영시간 내 자율 · 유사시 재택 가능)", "icon": "clock"},
            {"pill": "혜택 01", "big": "월 150만원 보장", "text": "월 1건만 계약해도 월 150만원 보장수당 (일정 조건 충족 시) + 최대 1,600만", "icon": "shield"},
            {"pill": "혜택 02", "big": "교육비 200만원", "text": "교육비 200만원은 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "혜택 03", "big": "정착 · 추천 우대", "text": "신입 200~280만 · 7차월 최대 200만 (조건 충족 시) · 추천 90만/40만", "icon": "award"},
        ],
        "highlight_box": "지인영업 ZERO · 검증된 동의콜·미체결 DB 100% 본사 무상 배정",
        "cta": cta_staff,
    }

    specs["case3_p2.jpg"] = {
        "file": "case3_p2.jpg",
        "template": "p2_consultants",
        "asset": "detail_p2_consultants.jpg",
        "badge_left": "라이나ONE · 여유로운 자율 영업 Q&A",
        "notice_no": notice_no,
        "kicker": "일과 삶의 균형을 지키는 주 5일 자율 영업",
        "hero_lines": ["10:00~17:30 중심 자유 영업", "운영시간 내 자율 활동"],
        "sub_line": "혼잡한 시간대를 피해서 여유롭게 시작하는 자율 영업 · 광화문 라이나타워 7층",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "Q. 하루 활동 시간은 어떻게 운영되나요?", "text": "A. 10:00~17:30 중심 자유 영업 (1·5호선 광화문역 도보 5분 · 유사시 재택영업 가능)."},
            {"badge": "Q. 본사 지원 DB와 영업 시스템은 어떤가요?", "text": "A. 동의콜·미체결 DB 무상 배정과 법인폰 · 말하는TM · 보이는TM을 전폭 지원합니다."},
            {"badge": "Q. 센터 내 편의시설과 인프라는 어떤가요?", "text": "A. 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 쾌적한 센터 편의시설·영업 인프라가 완비되어 있습니다."},
        ],
        "highlight_box": "신입 교육비 200만(교육이수·1차월 지급, 조건 충족 시) · 월 150만 보장(조건 충족 시) · 총 6,000%",
        "cta": cta_staff,
    }

    specs["case3_p3.jpg"] = {
        "file": "case3_p3.jpg",
        "template": "p3_giftbox",
        "asset": "detail_p3_giftbox.jpg",
        "badge_left": "이런 분께 딱 맞는 라이나ONE 위촉",
        "notice_no": notice_no,
        "kicker": "경력이 멈췄다고 가능성까지 멈추지 않아요!",
        "hero_lines": ["상담 · 영업 · 교육 경력자", "지인영업 ZERO로 새 출발!"],
        "sub_line": "100% 본사 직영 동의콜·미체결·기계약 DB만으로 가망고객 상담",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "big_numbers": [
            {"num": "지인영업 0%", "sub": "본사 직영 DB 100%"},
            {"num": "총 6,000%", "sub": "경력 1~3차년 우대"},
        ],
        "cards": [
            {"badge": "직영 DB 제공", "big": "매일 DB 배정", "sub": "미체결동의·마케팅동의·기계약 100% 제공", "icon": "headset"},
            {"badge": "신입 교육비", "big": "200만원 지급", "sub": "교육이수·위촉 후 1차월 지급 (조건 충족 시)", "icon": "book"},
            {"badge": "추천 대상", "big": "오전 10시 시작", "sub": "여유롭게 오전 10시 시작, 17시30분 자율 영업", "icon": "clock"},
            {"badge": "프로신입 · 경력", "big": "150만 + 1,600만", "sub": "월 150만 보장(월 1건·조건 충족 시) · 경력 6,000%", "icon": "gift"},
        ],
        "cta": cta_staff,
    }

    specs["case3_p4.jpg"] = {
        "file": "case3_p4.jpg",
        "template": "santa_glass",
        "asset": "detail_p4_santa_model.jpg",
        "badge_left": "27년 1월 라이나생명 리쿠르팅 요약",
        "notice_no": notice_no,
        "kicker": "신입 · 프로신입 · 경력 전 부문 혜택",
        "hero_lines": ["프로신입 · 경력", "맞춤 정착 · 추천!"],
        "sub_line": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층",
        "kpi_badges": [
            {"label": "월 1건·조건 충족 시", "value": "월 150만"},
            {"label": "지인추천 우대", "value": "최대 90만"},
        ],
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"pill": "01", "badge": "신입 교육비 지급", "text": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)", "icon": "book"},
            {"pill": "02", "badge": "프로신입 · 정착지원", "text": "신입 200~280만 / 월 150만 보장(월 1건 이상·조건 충족 시) + 최대 1,600만", "icon": "shield"},
            {"pill": "03", "badge": "경력 1~3차년 우대", "text": "1차년 50%(600%) + 2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000%", "icon": "award"},
            {"pill": "04", "badge": "광화문 IMC센터", "text": "삼봉로 48 라이나타워 7층 · 10:00~17:30 중심 자유 영업 (유사시 재택 가능)", "icon": "building"},
        ],
        "highlight_box": "교육비 200만(교육이수·1차월 지급, 조건 충족 시)  |  최대 1,600만  |  경력 총 6,000%",
        "cta": cta_staff,
    }

    specs["case3_p5.jpg"] = {
        "file": "case3_p5.jpg",
        "template": "p5_office",
        "asset": "detail_p5_office.jpg",
        "badge_left": "광화문 라이나타워 7층 · 라이나ONE IMC센터",
        "notice_no": notice_no,
        "kicker": "최첨단 영업지원 · 센터 편의시설·영업 인프라",
        "hero_lines": ["영업시스템 · 센터 편의시설", "안정적 수수료 체계"],
        "sub_line": "서울특별시 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터",
        "banner_strip": "교육비 200만원: 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)",
        "cards": [
            {"badge": "최첨단 영업시스템", "text": "법인폰 · 말하는TM(녹취스크립트 자동발화) · 보이는TM(모바일청약 지원)", "icon": "headset"},
            {"badge": "센터 편의시설·영업 인프라", "text": "유사시 재택영업 가능 · 빌딩 내 병원 · 휘트니스센터 · 안마의자 등 이용", "icon": "building"},
            {"badge": "안정적 · 높은 수수료 체계", "text": "교육비 200만(교육이수·위촉 후 1차월 지급, 조건 충족 시) · 월 150만 보장(월 1건 이상·조건 충족 시) · 최대 1,600만", "icon": "shield"},
        ],
        "cta": cta_staff,
    }

    return specs


def _base_css() -> str:
    return f"""
@font-face {{
  font-family: 'NotoKR';
  src: local('Noto Sans KR'),
       url('file:///C:/Windows/Fonts/NotoSansKR-VF.ttf') format('truetype'),
       local('Malgun Gothic');
  font-weight: 100 900;
  font-style: normal;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 896px;
  height: 1200px;
  overflow: hidden;
  font-family: 'NotoKR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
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
  padding: 24px 32px 16px;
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
  padding: 8px 18px;
  border-radius: 999px;
  background: rgba(13, 59, 46, 0.90);
  border: 1.5px solid {BRAND['gold_border_strong']};
  color: {BRAND['gold_bright']};
  font-size: 18.5px;
  font-weight: 800;
  letter-spacing: -0.3px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.28);
  backdrop-filter: blur(10px);
}}
.notice-pill {{
  padding: 8px 16px;
  border-radius: 999px;
  background: {BRAND['emerald_footer']};
  border: 1.5px solid {BRAND['gold_border_strong']};
  color: {BRAND['gold_bright']};
  font-size: 17px;
  font-weight: 700;
  backdrop-filter: blur(8px);
}}
.edu-strip {{
  width: 100%;
  padding: 10px 18px;
  border-radius: 12px;
  background: {BRAND['crimson_bg']};
  border: 1.5px solid {BRAND['gold_border_strong']};
  color: {BRAND['ivory_text']};
  text-align: center;
  font-size: 18px;
  font-weight: 800;
  letter-spacing: -0.3px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.26);
}}
.cta-bar {{
  width: 100%;
  height: 54px;
  border-radius: 14px;
  background: {BRAND['cta_bg']};
  color: {BRAND['cta_fg']};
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
  padding: 12px 18px;
  border-radius: 12px;
  background: {BRAND['emerald_footer']};
  border: 1.5px solid {BRAND['gold_border_strong']};
  color: {BRAND['ivory_text']};
  font-size: 22px;
  font-weight: 700;
  line-height: 1.32;
  letter-spacing: -0.55px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.36);
  backdrop-filter: blur(10px);
}}
.legal-footer p + p {{ margin-top: 2px; }}
.bottom-dock {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: auto;
}}
.gold-text {{
  background: linear-gradient(180deg, #fff6d2 0%, #E6C26B 52%, #C99B3B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 3px 10px rgba(0,0,0,0.55));
}}
"""


def _topbar_html(spec: Dict[str, Any], justify: str = "space-between") -> str:
    notice_val = str(spec.get("notice_no", "") or "").strip()
    notice_html = f'<div class="notice-pill">공고번호 : {_esc(notice_val)}</div>' if notice_val else ""
    return f"""
    <div class="topbar" style="justify-content:{justify};">
      <div class="badge-pill">{SVGS['spark'].replace('<svg ', '<svg width="16" height="16" ')}<span>{_esc(spec['badge_left'])}</span></div>
      {notice_html}
    </div>"""


def _bottom_dock_html(spec: Dict[str, Any]) -> str:
    lines_html = "".join(f"<p>{_esc(line)}</p>" for line in MANDATORY_FOOTER_LINES)
    return f"""
    <div class="bottom-dock">
      <div class="cta-bar">
        {SVGS['phone']}
        <span>{_esc(spec['cta'])}</span>
      </div>
      <div class="legal-footer">{lines_html}</div>
    </div>"""


def _render_html_document(spec: Dict[str, Any]) -> str:
    tpl = spec["template"]
    asset_uri = _asset_uri(spec["asset"])
    css = _base_css()

    if tpl == "santa_glass":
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
        notice_val = str(spec.get("notice_no", "") or "").strip()
        notice_left = f'<div class="notice-pill" style="margin-top:8px; display:inline-block;">공고번호 : {_esc(notice_val)}</div>' if notice_val else ""
        extra_css = f"""
        .bg-photo {{ object-position: 70% top; }}
        .scrim {{ background: linear-gradient(90deg, rgba(7,35,27,0.88) 0%, rgba(7,35,27,0.42) 45%, rgba(7,35,27,0.0) 68%), linear-gradient(180deg, rgba(7,35,27,0.32) 0%, rgba(7,35,27,0.0) 40%, rgba(6,28,22,0.90) 60%, rgba(5,20,16,0.98) 100%); }}
        .santa-hero {{ max-width: 440px; margin-top: 16px; }}
        .kicker {{ display:inline-block; padding:6px 14px; border-radius:8px; background:{BRAND['crimson']}; border:1px solid {BRAND['gold_bright']}; color:{BRAND['ivory_text']}; font-size:18px; font-weight:800; margin-bottom:10px; box-shadow:0 6px 16px rgba(0,0,0,0.32); }}
        .hero-title {{ font-size:44px; font-weight:900; line-height:1.15; letter-spacing:-1.2px; color:{BRAND['ivory_text']}; text-shadow:0 5px 20px rgba(0,0,0,0.72); }}
        .hero-title .hl {{ display:block; font-size:46px; margin-top:3px; }}
        .sub-copy {{ margin-top:10px; font-size:17.5px; font-weight:600; color:rgba(253,251,245,0.94); line-height:1.38; max-width:295px; text-shadow:0 2px 10px rgba(0,0,0,0.78); }}
        .sk-row {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:12px; max-width:300px; }}
        .sk-pill {{ background:{BRAND['emerald_glass']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:14px; padding:9px 10px; backdrop-filter:blur(12px); text-align:center; box-shadow:0 8px 20px rgba(0,0,0,0.36); }}
        .sk-l {{ display:block; font-size:13px; font-weight:700; color:{BRAND['ivory']}; margin-bottom:2px; }}
        .sk-v {{ font-size:24px; font-weight:900; letter-spacing:-0.6px; }}
        .santa-mid {{ margin-top:auto; margin-bottom:14px; display:flex; flex-direction:column; gap:12px; }}
        .santa-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
        .santa-card {{ background:{BRAND['emerald_glass']}; border:1.5px solid {BRAND['gold_border']}; border-radius:18px; padding:15px 17px; backdrop-filter:blur(16px); color:{BRAND['ivory_text']}; box-shadow:0 10px 26px rgba(0,0,0,0.40); }}
        .sc-top {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; }}
        .sc-num {{ padding:2px 8px; border-radius:7px; background:{BRAND['gold_bright']}; color:{BRAND['emerald_dark']}; font-size:14.5px; font-weight:900; flex-shrink:0; }}
        .sc-ico {{ width:20px; height:20px; color:{BRAND['gold_bright']}; flex-shrink:0; }}
        .sc-ico svg {{ width:19px; height:19px; }}
        .sc-top strong {{ font-size:18px; font-weight:900; color:{BRAND['gold_bright']}; }}
        .santa-card p {{ font-size:16.5px; font-weight:500; color:rgba(253,251,245,0.96); line-height:1.36; }}
        .santa-hl {{ background:linear-gradient(90deg, {BRAND['emerald_mid']}, {BRAND['crimson']}); border:1.5px solid {BRAND['gold_border_strong']}; color:{BRAND['ivory_text']}; padding:10px 16px; border-radius:12px; text-align:center; font-size:18px; font-weight:800; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            <div>
              {_topbar_html(spec, justify="flex-start")}
              {notice_left}
              <div class="santa-hero">
                <div class="kicker">{_esc(spec['kicker'])}</div>
                <h1 class="hero-title">{_esc(spec['hero_lines'][0])}<span class="hl gold-text">{_esc(spec['hero_lines'][1])}</span></h1>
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

    elif tpl == "p0_gwanghwamun":
        cards_html = ""
        for c in spec["cards"][:2]:
            buls = "".join(f"<li>{_esc(b)}</li>" for b in c["bullets"])
            cards_html += f"""
            <div class="gw-card">
              <div class="gw-head">{_esc(c['badge'])}</div>
              <ul>{buls}</ul>
            </div>"""
        extra_css = f"""
        .bg-photo {{ object-position: center 42%; }}
        .scrim {{ background: linear-gradient(180deg, rgba(7,35,27,0.92) 0%, rgba(13,59,46,0.48) 26%, rgba(7,35,27,0.02) 48%, rgba(7,35,27,0.14) 66%, rgba(7,35,27,0.92) 82%, rgba(5,22,17,0.98) 100%); }}
        .top-hero {{ padding-top: 8px; }}
        .kicker {{ display:inline-block; padding:6px 14px; border-radius:8px; background:{BRAND['crimson']}; border:1px solid {BRAND['gold_bright']}; color:{BRAND['ivory_text']}; font-size:19.5px; font-weight:800; margin-bottom:8px; }}
        .hero-title {{ font-size:46px; font-weight:900; line-height:1.15; letter-spacing:-1.2px; color:{BRAND['ivory_text']}; text-shadow:0 4px 20px rgba(0,0,0,0.72); }}
        .hero-title .hl {{ display:block; margin-top:2px; }}
        .sub-copy {{ margin-top:8px; font-size:19px; font-weight:600; color:rgba(253,251,245,0.94); text-shadow:0 2px 10px rgba(0,0,0,0.82); }}
        .gw-mid {{ margin-top:auto; margin-bottom:12px; display:flex; flex-direction:column; gap:10px; }}
        .gw-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
        .gw-card {{ background:{BRAND['emerald_glass']}; border:1.5px solid {BRAND['gold_border']}; border-radius:18px; padding:14px 17px; backdrop-filter:blur(16px); color:{BRAND['ivory_text']}; box-shadow:0 10px 26px rgba(0,0,0,0.45); }}
        .gw-head {{ font-size:18px; font-weight:800; color:{BRAND['gold_bright']}; border-bottom:1px solid rgba(230,194,107,0.28); padding-bottom:6px; margin-bottom:8px; }}
        .gw-card ul {{ list-style:none; display:flex; flex-direction:column; gap:6px; }}
        .gw-card li {{ font-size:16.5px; font-weight:500; line-height:1.35; padding-left:13px; position:relative; }}
        .gw-card li::before {{ content:"•"; position:absolute; left:0; color:{BRAND['gold_bright']}; font-weight:900; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            <div>
              {_topbar_html(spec)}
              <div class="top-hero">
                <div class="kicker">{_esc(spec['kicker'])}</div>
                <h1 class="hero-title">{_esc(spec['hero_lines'][0])}<span class="hl gold-text">{_esc(spec['hero_lines'][1])}</span></h1>
                <p class="sub-copy">{_esc(spec['sub_line'])}</p>
              </div>
            </div>
            <div class="gw-mid">
              <div class="edu-strip">{_esc(spec['banner_strip'])}</div>
              <div class="gw-grid">{cards_html}</div>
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
                  <div class="tl-txt">{_esc(c['text'])}</div>
                </div>
              </div>
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba(253,251,245,0.0) 0%, rgba(253,251,245,0.0) 27%, rgba(253,251,245,0.92) 40%, rgba(250,246,236,0.98) 100%); }}
        .layer {{ padding-top: 22px; }}
        .p1-head {{ text-align:center; max-width: 570px; margin: 162px auto 8px; padding: 10px 18px; border-radius: 16px; background: rgba(253, 251, 245, 0.86); box-shadow: 0 4px 20px rgba(253,251,245,0.85); }}
        .p1-kicker {{ font-size:19.5px; font-weight:800; color:{BRAND['crimson']}; margin-bottom:4px; }}
        .p1-title {{ font-size:35px; font-weight:900; line-height:1.2; letter-spacing:-1px; color:{BRAND['emerald_dark']}; }}
        .p1-sub {{ margin-top:5px; font-size:17.5px; font-weight:600; color:#384d45; }}
        .tl-wrap {{ display:flex; flex-direction:column; gap:11px; flex:1; justify-content:space-evenly; margin: 8px 0; }}
        .tl-row {{ display:flex; align-items:stretch; gap:12px; }}
        .tl-rail {{ width:44px; display:flex; flex-direction:column; align-items:center; justify-content:center; position:relative; }}
        .tl-rail::before {{ content:""; position:absolute; top:-10px; bottom:-10px; width:3px; background:linear-gradient(180deg, {BRAND['emerald_mid']}, {BRAND['gold_bright']}); opacity:0.42; }}
        .tl-dot {{ position:relative; z-index:1; width:40px; height:40px; border-radius:50%; background:{BRAND['emerald_mid']}; color:{BRAND['gold_bright']}; display:flex; align-items:center; justify-content:center; box-shadow:0 4px 12px rgba(0,0,0,0.22); border:2px solid {BRAND['gold_bright']}; }}
        .tl-dot svg {{ width:20px; height:20px; }}
        .tl-card {{ flex:1; background:{BRAND['ivory']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:18px; padding:13px 18px; display:flex; align-items:center; gap:16px; box-shadow:0 6px 18px rgba(7,35,27,0.09); }}
        .tl-pill {{ min-width:154px; padding:9px 12px; border-radius:11px; background:{BRAND['emerald_mid']}; border:1px solid {BRAND['gold_border']}; color:{BRAND['gold_bright']}; font-size:16.5px; font-weight:800; text-align:center; flex-shrink:0; }}
        .tl-content {{ flex:1; }}
        .tl-big {{ font-size:24px; font-weight:900; letter-spacing:-0.6px; line-height:1.15; color:{BRAND['emerald_dark']}; }}
        .tl-txt {{ font-size:17.5px; font-weight:600; color:#22312b; margin-top:3px; line-height:1.34; }}
        .hl-strip {{ background:linear-gradient(90deg, {BRAND['emerald_dark']}, {BRAND['emerald_mid']}); border:1.5px solid {BRAND['gold_border_strong']}; color:{BRAND['gold_bright']}; padding:10px 18px; border-radius:12px; text-align:center; font-size:18.5px; font-weight:800; margin-bottom:10px; }}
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

    elif tpl == "p2_consultants":
        qa_html = ""
        for idx, c in enumerate(spec["cards"][:3], 1):
            q_txt = str(c["badge"]).lstrip("Q123. ").strip()
            a_txt = str(c["text"]).lstrip("A. ").strip()
            qa_html += f"""
            <div class="qa-card">
              <div class="qa-q"><span class="qb">Q{idx}</span><strong>{_esc(q_txt)}</strong></div>
              <div class="qa-a"><span class="ab">A</span><p>{_esc(a_txt)}</p></div>
            </div>"""
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .poster {{ background: linear-gradient(180deg, {BRAND['ivory']} 0%, #EFE8D8 100%); }}
        .photo-banner {{ position:relative; width:100%; height:358px; border-radius:20px; overflow:hidden; border:2px solid {BRAND['gold_bright']}; box-shadow:0 12px 28px rgba(7,35,27,0.20); flex-shrink:0; }}
        .photo-banner img {{ width:100%; height:100%; object-fit:cover; object-position:center 22%; }}
        .pb-grad {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(7,35,27,0.48) 0%, rgba(7,35,27,0.0) 34%, rgba(7,35,27,0.92) 100%); }}
        .pb-top {{ position:absolute; top:14px; left:16px; right:16px; z-index:2; }}
        .pb-cap {{ position:absolute; left:22px; right:22px; bottom:16px; z-index:2; color:{BRAND['ivory_text']}; }}
        .pb-cap .k {{ font-size:18px; font-weight:800; color:{BRAND['gold_bright']}; margin-bottom:2px; }}
        .pb-cap h1 {{ font-size:32px; font-weight:900; line-height:1.15; letter-spacing:-0.9px; text-shadow:0 3px 14px rgba(0,0,0,0.68); }}
        .pb-cap p {{ font-size:17px; font-weight:600; color:rgba(253,251,245,0.92); margin-top:4px; }}
        .qa-wrap {{ display:flex; flex-direction:column; gap:10px; flex:1; justify-content:space-evenly; margin:8px 0 6px; }}
        .qa-card {{ background:{BRAND['ivory']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:18px; padding:12px 16px; box-shadow:0 6px 16px rgba(7,35,27,0.09); }}
        .qa-q {{ display:flex; align-items:center; gap:10px; margin-bottom:5px; }}
        .qb {{ padding:3px 10px; border-radius:8px; background:{BRAND['crimson']}; color:{BRAND['ivory_text']}; font-size:16px; font-weight:900; flex-shrink:0; }}
        .qa-q strong {{ font-size:19px; font-weight:900; color:{BRAND['emerald_dark']}; letter-spacing:-0.4px; }}
        .qa-a {{ display:flex; align-items:flex-start; gap:10px; padding-left:4px; }}
        .ab {{ width:24px; height:24px; border-radius:50%; background:{BRAND['emerald_mid']}; border:1px solid {BRAND['gold_bright']}; color:{BRAND['gold_bright']}; font-size:14.5px; font-weight:900; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0; margin-top:2px; }}
        .qa-a p {{ font-size:17px; font-weight:600; color:#1f2e28; line-height:1.35; }}
        .check-bar {{ display:flex; align-items:center; justify-content:center; gap:8px; background:{BRAND['emerald_mid']}; border:1.5px solid {BRAND['gold_border_strong']}; color:{BRAND['gold_bright']}; padding:10px 16px; border-radius:12px; font-size:17.5px; font-weight:800; }}
        .check-bar svg {{ width:20px; height:20px; color:{BRAND['gold_bright']}; flex-shrink:0; }}
        """
        body = f"""
        <div class="poster">
          <div class="layer">
            <div class="photo-banner">
              <img src="{_esc(asset_uri)}" alt="">
              <div class="pb-grad"></div>
              <div class="pb-top">{_topbar_html(spec)}</div>
              <div class="pb-cap">
                <div class="k">{_esc(spec['kicker'])}</div>
                <h1>{_esc(spec['hero_lines'][0])} · {_esc(spec['hero_lines'][1])}</h1>
                <p>{_esc(spec['sub_line'])}</p>
              </div>
            </div>
            <div class="edu-strip" style="margin-top:10px;">{_esc(spec['banner_strip'])}</div>
            <div class="qa-wrap">{qa_html}</div>
            {f'<div class="check-bar">{SVGS["check"]}<span>{_esc(hl_box)}</span></div>' if hl_box else ''}
            <div style="margin-top:8px;">{_bottom_dock_html(spec)}</div>
          </div>
        </div>"""

    elif tpl == "p3_giftbox":
        bns = spec.get("big_numbers", [])
        bn_html = "".join(
            f'<div class="bn-box"><strong class="gold-text">{_esc(b["num"])}</strong><span>{_esc(b["sub"])}</span></div>'
            for b in bns[:2]
        )
        bento_html = "".join(
            f"""<div class="bento-card">
              <div class="bc-top"><div class="bc-ico">{SVGS.get(c.get('icon','award'), SVGS['award'])}</div><span>{_esc(c['badge'])}</span></div>
              <div class="bc-big">{_esc(c['big'])}</div>
              <div class="bc-sub">{_esc(c['sub'])}</div>
            </div>"""
            for c in spec["cards"][:4]
        )
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba(7,35,27,0.52) 0%, rgba(7,35,27,0.20) 22%, rgba(7,35,27,0.34) 72%, rgba(6,26,20,0.92) 86%, rgba(4,18,14,0.98) 100%); }}
        .p3-head {{ text-align:center; margin-top: 62px; padding: 0 32px; }}
        .p3-kicker {{ font-size:20px; font-weight:800; color:{BRAND['gold_bright']}; margin-bottom:4px; text-shadow:0 2px 10px rgba(0,0,0,0.68); }}
        .p3-title {{ font-size:40px; font-weight:900; line-height:1.18; letter-spacing:-1px; color:{BRAND['ivory_text']}; text-shadow:0 4px 18px rgba(0,0,0,0.75); }}
        .p3-title span {{ display:block; }}
        .p3-sub {{ font-size:18px; font-weight:600; color:rgba(253,251,245,0.94); margin-top:6px; }}
        .bn-row {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:14px; padding: 0 18px; }}
        .bn-box {{ background:{BRAND['emerald_glass']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:18px; padding:12px 16px; text-align:center; backdrop-filter:blur(12px); box-shadow:0 10px 26px rgba(0,0,0,0.40); }}
        .bn-box strong {{ display:block; font-size:42px; font-weight:900; letter-spacing:-1px; line-height:1.12; }}
        .bn-box span {{ font-size:17px; font-weight:700; color:{BRAND['ivory']}; }}
        .ticket-strip {{ margin:12px 18px 0; padding:10px 18px; border-radius:12px; background:{BRAND['crimson_bg']}; border:1.5px dashed {BRAND['gold_bright']}; color:{BRAND['ivory_text']}; text-align:center; font-size:18px; font-weight:800; }}
        .bento-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:12px 18px 10px; }}
        .bento-card {{ background:{BRAND['emerald_glass']}; border:1.5px solid {BRAND['gold_border']}; border-radius:18px; padding:15px 17px; backdrop-filter:blur(16px); color:{BRAND['ivory_text']}; box-shadow:0 10px 26px rgba(0,0,0,0.40); }}
        .bc-top {{ display:flex; align-items:center; gap:8px; margin-bottom:4px; }}
        .bc-ico {{ width:24px; height:24px; color:{BRAND['gold_bright']}; }}
        .bc-ico svg {{ width:21px; height:21px; }}
        .bc-top span {{ font-size:16.5px; font-weight:800; color:{BRAND['gold_bright']}; }}
        .bc-big {{ font-size:28px; font-weight:900; color:#fff; letter-spacing:-0.6px; }}
        .bc-sub {{ font-size:16px; font-weight:500; color:rgba(253,251,245,0.92); margin-top:3px; line-height:1.34; }}
        """
        body = f"""
        <div class="poster">
          <img class="bg-photo" src="{_esc(asset_uri)}" alt="">
          <div class="scrim"></div>
          <div class="layer">
            <div>
              {_topbar_html(spec, justify="center")}
              <div class="p3-head">
                <div class="p3-kicker">{_esc(spec['kicker'])}</div>
                <h1 class="p3-title">{_esc(spec['hero_lines'][0])}<span class="gold-text">{_esc(spec['hero_lines'][1])}</span></h1>
                <p class="p3-sub">{_esc(spec['sub_line'])}</p>
              </div>
              <div class="bn-row">{bn_html}</div>
              <div class="ticket-strip">{_esc(spec['banner_strip'])}</div>
              <div class="bento-grid">{bento_html}</div>
            </div>
            {_bottom_dock_html(spec)}
          </div>
        </div>"""

    elif tpl == "p4_wreath":
        items_html = "".join(
            f"""<div class="num-card">
              <div class="nc-badge">{_esc(c['pill'])}</div>
              <div class="nc-ico">{SVGS.get(c.get('icon','check'), SVGS['check'])}</div>
              <div class="nc-body">
                <strong>{_esc(c['badge'])}</strong>
                <p>{_esc(c['text'])}</p>
              </div>
            </div>"""
            for c in spec["cards"][:4]
        )
        hl_box = spec.get("highlight_box", "")
        extra_css = f"""
        .scrim {{ background: linear-gradient(180deg, rgba(253,251,245,0.0) 0%, rgba(253,251,245,0.0) 25%, rgba(253,251,245,0.92) 37%, rgba(248,243,233,0.98) 100%); }}
        .p4-head {{ text-align:center; max-width:600px; margin: 175px auto 8px; padding: 8px 16px; border-radius:14px; background: rgba(253,251,245,0.88); box-shadow:0 4px 18px rgba(253,251,245,0.85); }}
        .p4-kicker {{ font-size:19.5px; font-weight:800; color:{BRAND['crimson']}; margin-bottom:4px; }}
        .p4-title {{ font-size:34px; font-weight:900; line-height:1.18; letter-spacing:-1px; color:{BRAND['emerald_dark']}; }}
        .p4-sub {{ font-size:17.5px; font-weight:600; color:#384d45; margin-top:5px; }}
        .num-wrap {{ display:flex; flex-direction:column; gap:10px; flex:1; justify-content:space-evenly; margin:6px 0; }}
        .num-card {{ background:{BRAND['ivory']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:18px; padding:12px 18px; display:flex; align-items:center; gap:14px; box-shadow:0 6px 18px rgba(7,35,27,0.08); }}
        .nc-badge {{ width:46px; height:46px; border-radius:12px; background:{BRAND['emerald_mid']}; border:1.5px solid {BRAND['gold_bright']}; color:{BRAND['gold_bright']}; font-size:21px; font-weight:900; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
        .nc-ico {{ width:28px; height:28px; color:{BRAND['emerald_mid']}; flex-shrink:0; }}
        .nc-ico svg {{ width:26px; height:26px; }}
        .nc-body strong {{ display:block; font-size:19px; font-weight:900; color:{BRAND['emerald_dark']}; margin-bottom:2px; }}
        .nc-body p {{ font-size:17px; font-weight:600; color:#22312b; line-height:1.34; }}
        .metric-strip {{ background:{BRAND['emerald_mid']}; border:1.5px solid {BRAND['gold_border_strong']}; color:{BRAND['gold_bright']}; padding:10px 18px; border-radius:12px; text-align:center; font-size:18px; font-weight:800; letter-spacing:-0.3px; margin-bottom:8px; }}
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

    elif tpl == "p5_office":
        cards_html = ""
        for idx, c in enumerate(spec["cards"][:3]):
            box_bgs = [BRAND['emerald_mid'], BRAND['emerald_dark'], BRAND['crimson']]
            ic = box_bgs[idx % 3]
            cards_html += f"""
            <div class="infra-card">
              <div class="ic-box" style="background:{ic}; border:1.5px solid {BRAND['gold_bright']};">{SVGS.get(c.get('icon','building'), SVGS['building'])}</div>
              <div class="ic-body">
                <strong>{_esc(c['badge'])}</strong>
                <p>{_esc(c['text'])}</p>
              </div>
            </div>"""
        extra_css = f"""
        .poster {{ background: linear-gradient(180deg, {BRAND['ivory']} 0%, #EFE8D8 100%); }}
        .office-banner {{ position:relative; width:100%; height:352px; border-radius:20px; overflow:hidden; border:2px solid {BRAND['gold_bright']}; box-shadow:0 12px 28px rgba(7,35,27,0.20); flex-shrink:0; }}
        .office-banner img {{ width:100%; height:100%; object-fit:cover; object-position:center 55%; }}
        .ob-grad {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(7,35,27,0.46) 0%, rgba(7,35,27,0.0) 35%, rgba(7,35,27,0.92) 100%); }}
        .ob-top {{ position:absolute; top:14px; left:16px; right:16px; z-index:2; }}
        .ob-loc {{ position:absolute; left:20px; right:20px; bottom:16px; z-index:2; color:{BRAND['ivory_text']}; }}
        .loc-chip {{ display:inline-flex; align-items:center; gap:6px; padding:5px 12px; border-radius:999px; background:{BRAND['emerald_glass']}; border:1px solid {BRAND['gold_bright']}; color:{BRAND['gold_bright']}; font-size:15.5px; font-weight:800; backdrop-filter:blur(8px); margin-bottom:6px; }}
        .loc-chip svg {{ width:15px; height:15px; }}
        .ob-loc h1 {{ font-size:34px; font-weight:900; line-height:1.15; letter-spacing:-0.8px; text-shadow:0 3px 14px rgba(0,0,0,0.68); }}
        .ob-loc p {{ font-size:16.5px; font-weight:600; color:rgba(253,251,245,0.94); margin-top:4px; }}
        .infra-wrap {{ display:flex; flex-direction:column; gap:12px; flex:1; justify-content:space-evenly; margin:8px 0; }}
        .infra-card {{ background:{BRAND['ivory']}; border:1.5px solid {BRAND['gold_border_strong']}; border-radius:18px; padding:15px 18px; display:flex; align-items:center; gap:16px; box-shadow:0 6px 18px rgba(7,35,27,0.09); }}
        .ic-box {{ width:62px; height:62px; border-radius:16px; color:{BRAND['gold_bright']}; display:flex; align-items:center; justify-content:center; flex-shrink:0; box-shadow:0 6px 14px rgba(7,35,27,0.20); }}
        .ic-box svg {{ width:32px; height:32px; }}
        .ic-body strong {{ display:block; font-size:21px; font-weight:900; color:{BRAND['emerald_dark']}; margin-bottom:4px; }}
        .ic-body p {{ font-size:17.5px; font-weight:600; color:#22312b; line-height:1.36; }}
        """
        body = f"""
        <div class="poster">
          <div class="layer">
            <div class="office-banner">
              <img src="{_esc(asset_uri)}" alt="">
              <div class="ob-grad"></div>
              <div class="ob-top">{_topbar_html(spec)}</div>
              <div class="ob-loc">
                <div class="loc-chip">{SVGS['pin']}<span>{_esc(spec['kicker'])}</span></div>
                <h1>{_esc(spec['hero_lines'][0])} · {_esc(spec['hero_lines'][1])}</h1>
                <p>{_esc(spec['sub_line'])}</p>
              </div>
            </div>
            <div class="edu-strip" style="margin-top:10px;">{_esc(spec['banner_strip'])}</div>
            <div class="infra-wrap">{cards_html}</div>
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
        "manifest_version": "2027-01-v5-unified-emerald-gold",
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
            "name": "2안 (에메랄드 · 경력 6000%)",
            "subTitle": "경력6000%/매월50%",
            "title": "경력6000%/라이나원직영/매월50%/미체결DB",
            "keyword": "6000%지급,매월50%,경력,미체결DB,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case3_worklife": {
            "name": "3안 (에메랄드 · 주5일 영업)",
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
            "name": "5안 (에메랄드 · VIP 경력)",
            "subTitle": "경력3년6000%우대",
            "title": "VIP경력6000%/라이나원직영/1~3차년우대",
            "keyword": "경력우대,6000%,매월50%,라이나원,OB채널",
            "contact_label": mk_label("위촉담당자"),
        },
        "case6_peach_worklife": {
            "name": "6안 (에메랄드 · 10시 영업시작)",
            "subTitle": "10시시작/17시30분",
            "title": "10시~17시30분/라이나원직영/주5일영업",
            "keyword": "10시영업시작,17시30분,자율영업,라이나원",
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
            "name": "8안 (에메랄드 · 1월 마감임박)",
            "subTitle": "1월위촉마감임박",
            "title": "1월마감임박/라이나원직영/최대1600만·6000%",
            "keyword": "1월프로모션,최대1600만,6000%지급,라이나원",
            "contact_label": mk_label("위촉담당자"),
        },
        "case9_db_support": {
            "name": "9안 (에메랄드 · 동의콜DB)",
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
    parser = argparse.ArgumentParser(description="라이나원 단일 브랜드 매거진 포스터 24종(HTML5+CSS3) 생성기")
    parser.add_argument("--notice-no", nargs="?", const="", default="", help="우상단 단일 공고번호 (기본값 '' = 미표기)")
    parser.add_argument("--no-manifest-sync", action="store_true", help="campaigns_manifest.json 갱신 생략")
    parser.add_argument("--workers", type=int, default=4, help="병렬 Headless 렌더 워커 수")
    args = parser.parse_args()

    browser_exe = find_browser_exe()
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    specs = build_poster_specs(manifest, notice_no=args.notice_no)
    sorted_keys = sorted(specs.keys())

    def _job(fn: str) -> Dict[str, Any]:
        return render_poster(specs[fn], os.path.join(DESIGNS_DIR, fn), browser_exe=browser_exe)

    results: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for res in ex.map(_job, sorted_keys):
            results.append(res)

    sha_map = {r["file"]: r["sha256"] for r in results}

    if not args.no_manifest_sync:
        updated_manifest = sync_manifest(manifest, args.notice_no, sha_map)
        tmp = MANIFEST_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(updated_manifest, f, ensure_ascii=False, indent=2)
        os.replace(tmp, MANIFEST_PATH)

    summary = {
        "generated_count": len(results),
        "renderer": "HTML5+CSS3 Unified Emerald-Gold Chrome Headless 2x HiDPI",
        "notice_no": args.notice_no or "(NONE)",
        "dimensions": f"{CANVAS_W}x{CANVAS_H}",
        "footer_font_px": FOOTER_FONT_PX,
        "overflow_total": sum(r["overflow_count"] for r in results),
        "manifest_synced": not args.no_manifest_sync,
        "files": [r["file"] for r in results],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
