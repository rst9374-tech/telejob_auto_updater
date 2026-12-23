# -*- coding: utf-8 -*-
"""
라이나원 컴플라이언스 포스터 24종(54슬롯) · campaigns_manifest.json · telejob_engine.py 자동 검증기
- [Lock 17] 계정/비밀번호/실명/전화번호/카톡ID 미열람 및 stdout 비출력 엄수
"""

import hashlib
import json
import os
import py_compile
import re
import sys
from typing import Dict, List

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DESIGNS_DIR = os.path.join(BASE_DIR, "designs")
MANIFEST_PATH = os.path.join(BASE_DIR, "campaigns_manifest.json")
ENGINE_PATH = os.path.join(BASE_DIR, "telejob_engine.py")
SPEC_PATH = os.path.join(BASE_DIR, "SPEC_TELEJOB_AUTO_AD.md")
CACHE_PATH = os.path.join(DESIGNS_DIR, "design_url_cache.json")

from generate_compliant_posters import (
    CANVAS_H,
    CANVAS_W,
    FOOTER_FONT_PX,
    FOOTER_MIN_PX,
    MANDATORY_FOOTER_LINES,
    THEMES,
    _render_html_document,
    build_poster_specs,
)

_GUARD_NAME = bytes.fromhex("ec9db4ec8898ec97b0").decode("utf-8")
_GUARD_HANDLE = bytes.fromhex("7373797474").decode("ascii")

PROHIBITED_TERMS = [
    "출근",
    "퇴근",
    "칼퇴근",
    "칼퇴",
    "내근",
    "근무지",
    "근무환경",
    "근무",
    "사내 복지",
    "복지",
    "채용담당자",
    "채용팀",
    "채용공고",
    "인사담당",
    "채용",
    "근태",
    "야근",
    "월급",
    "정규직",
    "비정규",
    "계약직",
    "직원 채용",
    "사원 채용",
    "근로계약",
    "4대보험",
    "고정 기본급",
    "무조건 지급",
    "실적조건 없음",
    "연봉 확정",
    "상시 채용",
    "등원 후",
    "아이 등원",
    "등원",
    "GS홈쇼핑",
    "5시반",
    "환경/혜택",
    _GUARD_NAME,
    _GUARD_HANDLE,
    "월150만보장",
    "8000%",
]

TYPO_TERMS = ["설적", "징규", "청전동", "층족", "위촉직 개인사업지"]
NOTICE_CODE_RE = re.compile(r"L-202\d-\d{2}-\d{3}", re.IGNORECASE)
APPROVED_NOTICE_NO = "L-2026-12-004"


def find_bad_notice_codes(text: str) -> List[str]:
    return [c for c in NOTICE_CODE_RE.findall(str(text or "")) if c.upper() != APPROVED_NOTICE_NO]

LEGAL_EXEMPTIONS = [
    "보험설계사 위촉 모집(근로자 채용 공고 아님 · 개인사업자 위촉계약)",
    "보험설계사 위촉 모집이며, 근로자 채용 공고가 아닙니다.",
    "보험설계사 위촉 모집이며, 근로자 채용 공고가 아닙니다",
    "근로자 채용 공고 아님",
]


def strip_legal_disclaimers(text: str) -> str:
    s = str(text or "")
    for ex in LEGAL_EXEMPTIONS:
        s = s.replace(ex, " ")
    return s


def find_violations(text: str, extra_allow: List[str] = None) -> List[str]:
    cleaned = strip_legal_disclaimers(text)
    for ex in (extra_allow or []):
        cleaned = cleaned.replace(ex, " ")
    hits = [term for term in PROHIBITED_TERMS if term in cleaned]
    return hits


def flatten_spec_text(spec: Dict) -> str:
    parts = [
        spec.get("badge_left", ""),
        spec.get("notice_no", ""),
        spec.get("kicker", ""),
        *spec.get("hero_lines", []),
        spec.get("sub_line", ""),
        spec.get("banner_strip", ""),
        spec.get("highlight_box", ""),
        spec.get("location_bar", ""),
        *MANDATORY_FOOTER_LINES,
    ]
    for kb in spec.get("kpi_badges", []):
        parts.extend([kb.get("label", ""), kb.get("value", "")])
    for bn in spec.get("big_numbers", []):
        parts.extend([bn.get("num", ""), bn.get("sub", "")])
    for c in spec.get("cards", []):
        parts.extend([c.get("badge", ""), c.get("big", ""), c.get("sub", ""), c.get("pill", ""), c.get("text", "")])
        parts.extend(c.get("bullets", []))
    return "\n".join(str(p) for p in parts if p)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    errors: List[str] = []

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    notice_no = str(manifest.get("notice_number", "") or "")
    ann_no = str(manifest.get("announcement_no", "") or "")

    # 1. 포스터 24종(현행 9케이스 전수) 소스 텍스트 & 이미지 실측 검증
    specs = build_poster_specs(manifest, notice_no=notice_no)
    poster_count = len(specs)
    prohibited_poster_hits = 0
    training_missing_count = 0
    uncond_150_count = 0
    cta_mismatch_count = 0
    notice_code_hits = 0
    footer_missing_count = 0
    typo_hits = 0
    dim_fail_count = 0
    removed_asset_hits = 0
    model_scope_violations = 0
    ui_gradient_hits = 0
    theme_diff_violations = 0

    forbidden_fake_assets = ("detail_p5_office.jpg", "detail_p2_consultants.jpg", "main_case3.jpg")
    assets_dir = os.path.join(BASE_DIR, "assets_v5")
    for fa in forbidden_fake_assets:
        if os.path.exists(os.path.join(assets_dir, fa)):
            removed_asset_hits += 1
            errors.append(f"[가짜 오피스/시설 에셋 잔존] assets_v5/{fa}")

    for fname, spec in sorted(specs.items()):
        txt = flatten_spec_text(spec)
        v_hits = find_violations(txt)
        if v_hits:
            prohibited_poster_hits += len(v_hits)
            errors.append(f"[Poster 금지어] {fname}: {v_hits}")

        # 포스터 전체 교육비 기준 + 개별 단위별 미조건 교육비/미조건 150만 0건 검증
        if ("교육이수" not in txt) or ("1차월" not in txt) or ("조건 충족 시" not in txt):
            training_missing_count += 1
            errors.append(f"[Poster 교육비기준 누락] {fname}")

        cta_val = str(spec.get("cta", "") or "")
        if ("위촉담당자" not in cta_val) or ("카톡" in cta_val) or (_GUARD_NAME in cta_val) or (_GUARD_HANDLE in cta_val.lower()):
            cta_mismatch_count += 1
            errors.append(f"[Poster CTA 통일 위반] {fname}")

        units: List[tuple] = []
        if spec.get("sub_line"):
            units.append(("sub_line", str(spec["sub_line"])))
        if spec.get("banner_strip"):
            units.append(("banner_strip", str(spec["banner_strip"])))
        asset_name = str(spec.get("asset", "") or "")
        tpl_name = str(spec.get("template", "") or "")
        if asset_name in forbidden_fake_assets:
            removed_asset_hits += 1
            errors.append(f"[Poster 가짜 오피스 에셋 사용] {fname}: {asset_name}")
        p0_models = ("detail_p4_santa_model.jpg", "case2_bob_light_model.jpg", "case3_holiday_wavy_model.jpg")
        detail_frames = (
            "detail_p1_frame.jpg",
            "detail_p4_wreath.jpg",
            "detail_p3_giftbox.jpg",
            "concept_b_cream_frame.jpg",
            "concept_c_light_frame.jpg",
        )
        if fname.endswith("_p0.jpg"):
            if tpl_name != "p0_promo_model" or asset_name not in p0_models:
                model_scope_violations += 1
                errors.append(f"[Poster p0 전용 모델 규칙 위반] {fname}: tpl={tpl_name}, asset={asset_name}")
        else:
            if tpl_name == "p0_promo_model" or asset_name in p0_models:
                model_scope_violations += 1
                errors.append(f"[Poster 상세페이지(p1~p5) 인물 모델 금지 위반] {fname}: tpl={tpl_name}, asset={asset_name}")
            if asset_name not in detail_frames:
                model_scope_violations += 1
                errors.append(f"[Poster 상세페이지(p1~p5) 비표준 배경 사용] {fname}: {asset_name}")

        if spec.get("highlight_box"):
            units.append(("highlight_box", str(spec["highlight_box"])))
        if spec.get("location_bar"):
            units.append(("location_bar", str(spec["location_bar"])))
        for ci, c in enumerate(spec.get("cards", [])):
            if c.get("bullets"):
                for bi, btxt in enumerate(c["bullets"]):
                    units.append((f"card[{ci}].bullet[{bi}]", str(btxt)))
            else:
                card_txt = " ".join(str(c.get(k, "")) for k in ("badge", "big", "sub", "pill", "text") if c.get(k))
                units.append((f"card[{ci}]", card_txt))

        hero_plus_sub = " ".join([*(spec.get("hero_lines") or []), str(spec.get("sub_line") or "")])
        if ("150만" in hero_plus_sub or "보장수당" in hero_plus_sub) and ("조건 충족 시" not in hero_plus_sub):
            uncond_150_count += 1
            errors.append(f"[Poster 미조건 150만(Hero)] {fname}")

        for ki, kb in enumerate(spec.get("kpi_badges", [])):
            kb_txt = f"{kb.get('label', '')} {kb.get('value', '')}".strip()
            units.append((f"kpi[{ki}]", kb_txt))
        for bi_n, bn in enumerate(spec.get("big_numbers", [])):
            bn_txt = f"{bn.get('num', '')} {bn.get('sub', '')}".strip()
            units.append((f"bignum[{bi_n}]", bn_txt))

        for u_name, u_txt in units:
            if "교육비" in u_txt:
                if u_name.startswith("kpi["):
                    if ("교육이수" not in u_txt) or ("1차월" not in u_txt) or ("조건" not in u_txt):
                        training_missing_count += 1
                        errors.append(f"[Poster 미조건 교육비(KPI)] {fname}:{u_name} -> {u_txt}")
                elif ("교육이수" not in u_txt) or ("1차월" not in u_txt) or ("지급" not in u_txt) or ("조건 충족 시" not in u_txt):
                    training_missing_count += 1
                    errors.append(f"[Poster 미조건 교육비] {fname}:{u_name} -> {u_txt}")
            if ("150만" in u_txt) or ("보장수당" in u_txt):
                if "조건 충족 시" not in u_txt:
                    uncond_150_count += 1
                    errors.append(f"[Poster 미조건 150만] {fname}:{u_name} -> {u_txt}")

        # 대표님 확정 공고번호(L-2026-12-004) 표기 및 오류 관리번호(L-2026-08-004 등) 0건 확인
        bad_txt_codes = find_bad_notice_codes(txt)
        if bad_txt_codes:
            notice_code_hits += len(bad_txt_codes)
            errors.append(f"[Poster 미승인/구 공고번호 잔존] {fname}: {bad_txt_codes}")
        if not notice_no:
            if NOTICE_CODE_RE.search(txt) or ("공고번호" in txt):
                notice_code_hits += 1
                errors.append(f"[Poster 공고번호 잔존] {fname}")

        # 필수문구 3줄 & 오탈자 확인
        for line in MANDATORY_FOOTER_LINES:
            if line not in txt:
                footer_missing_count += 1
                errors.append(f"[Poster 필수문구 누락] {fname}: {line}")

        t_hits = [t for t in TYPO_TERMS if t in txt]
        if t_hits:
            typo_hits += len(t_hits)
            errors.append(f"[Poster 오탈자] {fname}: {t_hits}")

        # JPEG 실파일 및 896×1200 검증
        fpath = os.path.join(DESIGNS_DIR, fname)
        if not os.path.exists(fpath):
            dim_fail_count += 1
            errors.append(f"[Poster 파일 부재] {fname}")
        else:
            with Image.open(fpath) as im:
                if im.size != (CANVAS_W, CANVAS_H) or im.format != "JPEG":
                    dim_fail_count += 1
                    errors.append(f"[Poster 규격 불일치] {fname}: {im.size} {im.format}")

        # HTML/CSS 정적 실측: UI linear-gradient 0건 · -webkit-background-clip: text 0건 (사진 페이드 .scrim / .p3-tint 제외)
        html_doc = _render_html_document(spec)
        if notice_no == APPROVED_NOTICE_NO:
            expected_badge = f"공고번호 {APPROVED_NOTICE_NO}"
            bad_html_codes = find_bad_notice_codes(html_doc)
            if (expected_badge not in html_doc) or bad_html_codes:
                notice_code_hits += 1
                errors.append(f"[Poster HTML 공고번호 누락/오류] {fname}: expected={expected_badge!r}, bad={bad_html_codes}")
        style_m = re.search(r"<style>(.*?)</style>", html_doc, re.S)
        style_txt = style_m.group(1) if style_m else ""
        for raw_line in style_txt.splitlines():
            sline = raw_line.strip()
            if not sline or sline.startswith("/*"):
                continue
            if ("-webkit-background-clip" in sline) or ("-webkit-text-fill-color" in sline):
                ui_gradient_hits += 1
                errors.append(f"[Poster CSS background-clip/text-fill 금지] {fname}: {sline[:80]}")
            if any(bad_f in sline for bad_f in ("HANBatang", "Batang", "HanDotum", "HanSantteutDotum", "Gungseo", "궁서")):
                theme_diff_violations += 1
                errors.append(f"[Poster 금지 서체(궁서/명조/돋움) 사용] {fname}: {sline[:80]}")
            is_photo_fade = sline.startswith(".scrim") or sline.startswith(".p3-tint")
            if ("linear-gradient" in sline) and (not is_photo_fade):
                ui_gradient_hits += 1
                errors.append(f"[Poster UI CSS linear-gradient 금지] {fname}: {sline[:80]}")

    # #103339 합격 기준 NotoSansKR-VF 단일 서체 · 18px 라운드 · 100% 여성 모델 통일 원칙 검증
    sample_html = _render_html_document(specs["case1_p0.jpg"])
    font_fpath = r"C:\Windows\Fonts\NotoSansKR-VF.ttf"
    if not os.path.exists(font_fpath):
        theme_diff_violations += 1
        errors.append(f"[Windows Fonts 폰트 파일 부재] {font_fpath}")
    if "NotoSansKR-VF.ttf" not in sample_html:
        theme_diff_violations += 1
        errors.append("[CSS @font-face 누락] NotoSansKR-VF.ttf")

    # 3채널 완전 차별화 판형(design_system) × NotoSansKR-VF 단일 서체 × 100% 여성 모델 검증
    seen_design_systems = set()
    for tid, exp_ds in (
        ("THEME_A_EMERALD", "emerald_dark"),
        ("THEME_B_MAGAZINE", "magazine_voucher_table"),
        ("THEME_C_HOLIDAY", "holiday_red_cardnews"),
    ):
        th = THEMES.get(tid, {})
        if not th:
            theme_diff_violations += 1
            errors.append(f"[Theme 정의 누락] {tid}")
            continue
        if th.get("model_gender") != "female":
            model_scope_violations += 1
            errors.append(f"[Theme 여성 모델 전용 위반] {tid}: model_gender={th.get('model_gender')!r}")
        if ("NotoKR" not in str(th.get("font_display", ""))) or int(th.get("display_weight", 0)) != 900:
            theme_diff_violations += 1
            errors.append(f"[Theme NotoSansKR 900 통일 위반] {tid}: font={th.get('font_display')!r} w={th.get('display_weight')!r}")
        ds_val = str(th.get("design_system", ""))
        if ds_val != exp_ds or ds_val in seen_design_systems:
            theme_diff_violations += 1
            errors.append(f"[Theme 판형 차별화(design_system) 위반] {tid}: got={ds_val!r} exp={exp_ds!r}")
        seen_design_systems.add(ds_val)

    if FOOTER_FONT_PX < FOOTER_MIN_PX:
        errors.append(f"[Poster 폰트 크기 미달] {FOOTER_FONT_PX}px < {FOOTER_MIN_PX}px")

    # 구 *_dec.jpg 잔존 및 캐시 초기화 확인
    leftover_dec = [fn for fn in os.listdir(DESIGNS_DIR) if fn.endswith("_dec.jpg")]
    if leftover_dec:
        errors.append(f"[Legacy 파일 잔존] {leftover_dec}")

    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as cf:
            cache_data = json.load(cf)
        active_hashes = {sha256_file(os.path.join(DESIGNS_DIR, fn)) for fn in specs.keys()}
        logo_path = os.path.join(BASE_DIR, "라이나원.PNG")
        logo_hash = sha256_file(logo_path) if os.path.isfile(logo_path) else ""
        stale_cache = [
            h for h in cache_data.keys()
            if not (
                (h[5:] == logo_hash and bool(logo_hash)) if h.startswith("logo:")
                else ((h[8:] if h.startswith("telemon:") else h) in active_hashes)
            )
        ]
        if stale_cache:
            errors.append(f"[design_url_cache.json 구 해시 잔존] {len(stale_cache)}건")

    # 2. campaigns_manifest.json 검증 (PII contact 제외)
    manifest_slots = 0
    sha_mismatch = 0
    manifest_violations = 0
    if notice_no != APPROVED_NOTICE_NO or ann_no != APPROVED_NOTICE_NO:
        errors.append(f"[Manifest notice_number 불일치] notice={notice_no!r}, ann={ann_no!r}, expected={APPROVED_NOTICE_NO!r}")

    bad_manifest_codes = find_bad_notice_codes(json.dumps(manifest, ensure_ascii=False))
    if bad_manifest_codes:
        errors.append(f"[Manifest 미승인/구 관리번호 잔존] {bad_manifest_codes}")

    contact_obj = manifest.get("contact") or {}
    if contact_obj.get("manager") != "위촉담당자" or contact_obj.get("kakao"):
        errors.append("[Manifest contact 실명/카톡 잔존 또는 위촉담당자 미통일]")

    manifest_safe_blob = "\n".join([
        str(manifest.get("season_label", "")),
        "\n".join(manifest.get("legal_notices", [])),
        json.dumps(manifest.get("promotion_summary", {}), ensure_ascii=False),
    ])
    mv = find_violations(manifest_safe_blob)
    if mv:
        manifest_violations += len(mv)
        errors.append(f"[Manifest 본문 금지어] {mv}")

    for c in manifest.get("cases", []):
        cid = c.get("id", "?")
        for k, lim in [("subTitle", 14), ("title", 27), ("keyword", 27)]:
            if len(str(c.get(k, ""))) > lim:
                errors.append(f"[Manifest 길이 초과] {cid}.{k}={len(str(c.get(k, '')))}")
        c_blob = "\n".join([
            str(c.get("name", "")),
            str(c.get("subTitle", "")),
            str(c.get("title", "")),
            str(c.get("keyword", "")),
            str(c.get("contact_label", "")),
        ])
        cv = find_violations(c_blob)
        if cv:
            manifest_violations += len(cv)
            errors.append(f"[Manifest 케이스 금지어] {cid}: {cv}")
        for img_obj in c.get("images", []):
            manifest_slots += 1
            fn = img_obj["file"]
            fp = os.path.join(DESIGNS_DIR, fn)
            if not os.path.exists(fp) or sha256_file(fp) != img_obj.get("sha256"):
                sha_mismatch += 1
                errors.append(f"[Manifest SHA-256 불일치] {cid}/{fn}")

    # 3. telejob_engine.py 문법 & 정화 카피 검증 (L126-156 DEFAULT_CONFIG 제외, Telemon 고정 select enum 제외)
    py_compile.compile(ENGINE_PATH, doraise=True)
    with open(ENGINE_PATH, "r", encoding="utf-8") as ef:
        engine_lines = ef.readlines()

    # 검증 대상 범위 동적 탐색 (DEFAULT_CONFIG 및 Telemon 고정 select enum 제외)
    def find_idx(substr: str, start: int = 0) -> int:
        for i in range(start, len(engine_lines)):
            if substr in engine_lines[i]:
                return i
        return -1

    presets_s = find_idx("DEFAULT_PRESETS = [")
    presets_e = find_idx("DEFAULT_CONFIG = {", max(0, presets_s))
    telejob_upd_s = find_idx("def update_post_preset_and_design")
    telejob_upd_e = find_idx("def load_bohumjob_credentials", max(0, telejob_upd_s))
    bohum_s = find_idx("notice_no = \"\"")
    bohum_e = find_idx("fields[\"w\"] = \"u\"", max(0, bohum_s))
    telemon_s = find_idx("def build_editor_html")
    telemon_e = find_idx("def get_post_metrics", max(0, telemon_s))
    telemon_p_s = find_idx("def build_posting_payload")
    telemon_p_e = find_idx("def submit_job_posting", max(0, telemon_p_s))
    learner_s = find_idx("TIME_SLOTS = (")
    learner_e = find_idx("def __init__(self, ledger_path", max(0, learner_s))
    tree_s = find_idx('self.tree.heading("title"')
    tree_e = tree_s + 2 if tree_s >= 0 else 0

    engine_blob_parts = []
    for s, e in [(presets_s, presets_e), (telejob_upd_s, telejob_upd_e), (bohum_s, bohum_e), (telemon_s, telemon_e), (learner_s, learner_e), (tree_s, tree_e)]:
        if s >= 0 and e > s:
            engine_blob_parts.extend(engine_lines[s:e])
    if telemon_p_s >= 0 and telemon_p_e > telemon_p_s:
        for line in engine_lines[telemon_p_s:telemon_p_e]:
            # Telemon 플랫폼 고정 select/radio enum ("월급"/"상시 채용") 2줄만 제외하고 나머지 카피 전수 검사
            if '"salary_type"' in line or '"recruit_period_type"' in line:
                continue
            engine_blob_parts.append(line)
    engine_blob = "".join(engine_blob_parts)

    ev = find_violations(engine_blob)
    engine_violations = len(ev)
    if ev:
        errors.append(f"[Engine 카피 금지어] {ev}")
    bad_engine_codes = find_bad_notice_codes(engine_blob)
    if bad_engine_codes:
        errors.append(f"[Engine 미승인/구 관리번호 잔존] {bad_engine_codes}")
    if ("교육이수" not in engine_blob) or ("1차월" not in engine_blob) or ("조건 충족 시" not in engine_blob) or ("실적조건 없음" in engine_blob):
        errors.append("[Engine 교육비 기준 누락/오류]")
    if "7층 라이나원 IMC센터" not in engine_blob or '"09"' not in engine_blob:
        errors.append("[Engine 텔레잡 주소/시간 강제 시정 로직 누락]")
    telemon_p_chunk = "".join(engine_lines[telemon_p_s:telemon_p_e]) if telemon_p_s >= 0 and telemon_p_e > telemon_p_s else ""
    if ("10:00~17:30" in telemon_p_chunk) or ('"시간 협의"' not in telemon_p_chunk) or ('"협의 가능"' not in telemon_p_chunk):
        errors.append("[Engine 텔레몬 근무일시 시간협의 미적용]")
    bohum_chunk = "".join(engine_lines[bohum_s:bohum_e]) if bohum_s >= 0 and bohum_e > bohum_s else ""
    if "150만 원 보장수당" in bohum_chunk and "일정 조건 충족 시" not in bohum_chunk.split("150만 원 보장수당")[1].split("\n")[0]:
        errors.append("[Engine 보험영업잡 150만원 조건부 고지 누락]")

    # 4. SPEC_TELEJOB_AUTO_AD.md 구 관리번호·구 공고번호·금지어 잔존 검증
    if os.path.exists(SPEC_PATH):
        with open(SPEC_PATH, "r", encoding="utf-8") as sf:
            spec_txt = sf.read()
        bad_spec_codes = find_bad_notice_codes(spec_txt)
        if bad_spec_codes:
            errors.append(f"[SPEC 미승인/구 관리번호 잔존] {bad_spec_codes}")
        for old_seq in ("103289", "103290", "103291"):
            if old_seq in spec_txt:
                errors.append(f"[SPEC 구 공고번호 잔존] {old_seq}")

    report = {
        "status": "PASS" if not errors else "FAIL",
        "poster_unique_files": poster_count,
        "manifest_image_slots": manifest_slots,
        "dimensions": f"{CANVAS_W}x{CANVAS_H}",
        "footer_font_px": FOOTER_FONT_PX,
        "prohibited_poster_hits": prohibited_poster_hits,
        "training_missing_count": training_missing_count,
        "uncond_150_count": uncond_150_count,
        "cta_mismatch_count": cta_mismatch_count,
        "notice_code_hits": notice_code_hits,
        "footer_missing_count": footer_missing_count,
        "typo_hits": typo_hits,
        "dim_fail_count": dim_fail_count,
        "removed_asset_hits": removed_asset_hits,
        "model_scope_violations": model_scope_violations,
        "ui_gradient_hits": ui_gradient_hits,
        "theme_diff_violations": theme_diff_violations,
        "sha_mismatch": sha_mismatch,
        "manifest_violations": manifest_violations,
        "engine_violations": engine_violations,
        "leftover_dec_files": len(leftover_dec),
        "error_count": len(errors),
        "errors": errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
