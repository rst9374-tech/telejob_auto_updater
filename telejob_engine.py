# -*- coding: utf-8 -*-
"""
Telejob Auto Ad Engine v3.4.0
- 모던 블랙 & 모노톤 미니멀 UI (단색 아이콘, 다크 테이블, 요약형 레이아웃)
- 중복 실행 완벽 차단 (Single-Instance Mutex)
- 윈도우 부팅 시 자동 실행 + A/B/C 3대 케이스 문구·포스터(디자인) 동시 로테이션
- SmartEditor2 (/pages/editor/imageUpload) 자동 업로드 + SHA-256 URL 캐시
- 크롬 미사용 순수 HTTP Direct 엔진 (메모리 누수 0%) + 원격 OTA 핫스왑
"""

import os
import sys
import gc
import re
import json
import time
import uuid
import ctypes
import winreg
import hashlib
import mimetypes
import datetime
import threading
import subprocess
import webbrowser
import urllib.request
import urllib.parse
import http.cookiejar
import tkinter as tk
from tkinter import ttk, messagebox
try:
    from tkinter import filedialog
except Exception:
    filedialog = None

ENGINE_VERSION = "3.6.15"
WINDOW_TITLE = f"TELEJOB AUTO AD  v{ENGINE_VERSION}"
MUTEX_NAME = "Global\\TelejobAutoAd_SingleInstance_Mutex_v3"
OTA_VERSION_URL = "https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/version.json"
OTA_ENGINE_URL = "https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/telejob_engine.py"
OTA_LOGO_URL = "https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/%EB%9D%BC%EC%9D%B4%EB%82%98%EC%9B%90.PNG"
CAMPAIGN_MANIFEST_URL = "https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/campaigns_manifest.json"
TELEJOB_PUBLIC_LIST_URL = "https://www.telejob.co.kr/pages/job/list"
TELEJOB_POST_VIEW_URL = "https://www.telejob.co.kr/pages/wa/view?wiSeq="
BOHUMJOB_BASE_URL = "https://www.xn--2e0ba040jyhkvxcq4z.com"
BOHUMJOB_BOARD_URL = f"{BOHUMJOB_BASE_URL}/bbs/board.php?bo_table=guin"
BOHUMJOB_POST_WR_ID = "2128"
BOHUMJOB_POST_VIEW_URL = f"{BOHUMJOB_BOARD_URL}&wr_id={BOHUMJOB_POST_WR_ID}"
TELEMON_BASE_URL = "https://telemon.co.kr"
TELEMON_EMPLOYMENT_URL = f"{TELEMON_BASE_URL}/mypage_company/employment"
TELEMON_POST_VIEW_URL = f"{TELEMON_BASE_URL}/recruit?seq="
RUN_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_REG_NAME = "TelejobAutoAd"

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
RECRUITING_ACCOUNTS_PATH = os.path.join(BASE_DIR, "recruiting_accounts.local.json")
VERSION_PATH = os.path.join(BASE_DIR, "version.json")
MANIFEST_LOCAL_PATH = os.path.join(BASE_DIR, "campaigns_manifest.json")
ENGINE_PATH = os.path.join(BASE_DIR, "telejob_engine.py")
EXE_PATH = os.path.join(BASE_DIR, "TelejobAutoAd.exe")
LOG_DIR = os.path.join(BASE_DIR, "logs")
DESIGN_DIR = os.path.join(BASE_DIR, "designs")
DESIGN_CACHE_PATH = os.path.join(DESIGN_DIR, "design_url_cache.json")
GROWTH_LEDGER_PATH = os.path.join(BASE_DIR, "telejob_growth_ledger.json")

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(DESIGN_DIR, exist_ok=True)

_mutex_handle = None


def acquire_single_instance_lock():
    global _mutex_handle
    if "--restart" in sys.argv:
        time.sleep(1.2)
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32
    _mutex_handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if kernel32.GetLastError() == 183:
        hwnd = user32.FindWindowW(None, WINDOW_TITLE)
        if hwnd:
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
        os._exit(0)


DEFAULT_CASE1_IMAGES = [
    "case1_p1.jpg",
    "case1_p2.jpg",
    "case1_p3.jpg",
    "case1_p4.jpg",
    "case1_p5.jpg",
]

DEFAULT_PRESETS = [
    {
        "name": "A안 (1월 프로신입·최대1600만·에메랄드)",
        "subTitle": "최대1600만/프로신입",
        "title": "라이나원/프로신입최대1600만/월1건시150만수당",
        "keyword": "라이나원,최대1600만,월1건시150만수당",
        "imageFile": "case1_p0.jpg,case1_p1.jpg,case1_p2.jpg,case1_p3.jpg,case1_p4.jpg,case1_p5.jpg",
        "imageFiles": ["case1_p0.jpg", "case1_p1.jpg", "case1_p2.jpg", "case1_p3.jpg", "case1_p4.jpg", "case1_p5.jpg"],
    },
    {
        "name": "B안 (1월 경력 6000%·버건디)",
        "subTitle": "경력6000%/매월50%",
        "title": "경력6000%/라이나원직영/매월50%/미체결DB",
        "keyword": "6000%지급,매월50%,경력,미체결DB,라이나원",
        "imageFile": "case2_p0.jpg,case2_p1.jpg,case2_p2.jpg,case2_p3.jpg,case2_p4.jpg,case2_p5.jpg",
        "imageFiles": ["case2_p0.jpg", "case2_p1.jpg", "case2_p2.jpg", "case2_p3.jpg", "case2_p4.jpg", "case2_p5.jpg"],
    },
    {
        "name": "C안 (1월 주5일 영업·로열네이비)",
        "subTitle": "광화문영업/주5일",
        "title": "주5일영업/라이나원직영/동의콜/최대1600만",
        "keyword": "광화문영업,주5일,동의콜,최대1600만,라이나원",
        "imageFile": "case3_p0.jpg,case3_p1.jpg,case3_p2.jpg,case3_p3.jpg,case3_p4.jpg,case3_p5.jpg",
        "imageFiles": ["case3_p0.jpg", "case3_p1.jpg", "case3_p2.jpg", "case3_p3.jpg", "case3_p4.jpg", "case3_p5.jpg"],
    },
]

DEFAULT_CONFIG = {
    "user_id": "fkdlsk0301",
    "user_pw": "tjdrb!!1",
    "interval_minutes": 60,
    "start_hour": 4,
    "end_hour": 24,
    "auto_start": False,
    "windows_startup": True,
    "use_abc_rotation": True,
    "use_design_rotation": True,
    "auto_campaign_sync": True,
    "auto_ota_update": True,
    "last_manifest_version": "",
    "last_preset_index": -1,
    "bohumjob_enabled": True,
    "bohumjob_id": "",
    "bohumjob_pw": "",
    "bohumjob_hours": [9, 15],
    "bohumjob_last_slots": [],
    "bohumjob_wr_id": BOHUMJOB_POST_WR_ID,
    "telemon_enabled": True,
    "telemon_id": "",
    "telemon_pw": "",
    "telemon_hours": [9, 15],
    "telemon_last_slots": [],
    "telemon_auto_post_if_empty": True,
    "telemon_auto_refresh_enabled": True,
    "use_self_learning": True,
    "presets": DEFAULT_PRESETS,
}


def is_windows_startup_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, RUN_REG_NAME)
            return bool(val)
    except Exception:
        return False


def set_windows_startup(enable=True):
    try:
        target = f'"{EXE_PATH}"' if os.path.exists(EXE_PATH) else f'"{sys.executable}" "{os.path.join(BASE_DIR, "telejob_auto_ad.py")}"'
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enable:
                winreg.SetValueEx(key, RUN_REG_NAME, 0, winreg.REG_SZ, target)
            else:
                try:
                    winreg.DeleteValue(key, RUN_REG_NAME)
                except FileNotFoundError:
                    pass
        return True
    except Exception:
        return False


def load_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                merged = dict(DEFAULT_CONFIG)
                merged.update(data)
                # 구버전(v3.3.x 이하, last_manifest_version 미존재)에서 OTA 승격 시
                # 포스터 자동교체 및 무패치 원격동기화를 자동 활성화하여 구형 포스터 잔존 차단
                if not data.get("last_manifest_version"):
                    merged["use_design_rotation"] = True
                    merged["auto_campaign_sync"] = True
                if not merged.get("presets") or len(merged["presets"]) < 3:
                    merged["presets"] = DEFAULT_PRESETS
                for i, p in enumerate(merged["presets"]):
                    if "imageFile" not in p:
                        p["imageFile"] = DEFAULT_PRESETS[i]["imageFile"] if i < len(DEFAULT_PRESETS) else ""
                return merged
        except Exception:
            pass
    save_config(DEFAULT_CONFIG)
    return dict(DEFAULT_CONFIG)


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_design_cache():
    if os.path.exists(DESIGN_CACHE_PATH):
        try:
            with open(DESIGN_CACHE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_design_cache(cache_dict):
    try:
        os.makedirs(DESIGN_DIR, exist_ok=True)
        with open(DESIGN_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache_dict, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_design_paths(preset_or_field):
    """
    프리셋 dict(imageFiles 배열 우선 -> imageFile 문자열 하위호환) 또는
    list / 쉼표 구분 문자열을 designs/ 절대경로 리스트로 해석
    """
    if not preset_or_field:
        return []
    raw_items = []
    if isinstance(preset_or_field, dict):
        img_files = preset_or_field.get("imageFiles")
        if isinstance(img_files, list) and img_files:
            raw_items = [str(x).strip() for x in img_files if str(x).strip()]
        else:
            raw_str = str(preset_or_field.get("imageFile", "")).strip()
            raw_items = [x.strip() for x in raw_str.split(",") if x.strip()]
    elif isinstance(preset_or_field, list):
        raw_items = [str(x).strip() for x in preset_or_field if str(x).strip()]
    else:
        raw_items = [x.strip() for x in str(preset_or_field).split(",") if x.strip()]

    resolved = []
    for item in raw_items:
        p = item if os.path.isabs(item) else os.path.join(DESIGN_DIR, item)
        if os.path.isfile(p):
            resolved.append(p)
    return resolved


def _download_design_if_needed(img_name, img_url, expected_sha, ts):
    if not img_name or not img_url:
        return False
    dest_path = os.path.join(DESIGN_DIR, img_name)
    need_dl = not os.path.isfile(dest_path)
    if not need_dl and expected_sha:
        try:
            if sha256_file(dest_path).lower() != expected_sha:
                need_dl = True
        except Exception:
            need_dl = True
    if not need_dl:
        return False
    dl_req = urllib.request.Request(
        f"{img_url}?t={ts}",
        headers={"User-Agent": f"TelejobAutoAd-CampaignSync/{ENGINE_VERSION}"}
    )
    with urllib.request.urlopen(dl_req, timeout=20) as iresp:
        img_bytes = iresp.read()
    if expected_sha:
        actual_sha = hashlib.sha256(img_bytes).hexdigest().lower()
        if actual_sha != expected_sha:
            raise RuntimeError(f"포스터 해시 불일치({img_name})")
    tmp_p = dest_path + ".tmp"
    with open(tmp_p, "wb") as f:
        f.write(img_bytes)
    os.replace(tmp_p, dest_path)
    return True


def sync_remote_campaigns_manifest(cfg):
    """
    무패치(Zero-Patch) 원격 캠페인 자동 동기화 (다중 5장 images 배열 + 단일 imageFile 하위호환):
    campaigns_manifest.json을 1초 체크해 변경 시 프로그램 패치·재시작 없이
    새 포스터들을 designs/에 다운로드하고 config 프리셋을 자동 갱신한다.
    오프라인/404 시 기존 로컬 designs/ 및 config.json을 그대로 유지한다.
    """
    try:
        ts = int(time.time())
        req = urllib.request.Request(
            f"{CAMPAIGN_MANIFEST_URL}?t={ts}",
            headers={"User-Agent": f"TelejobAutoAd-CampaignSync/{ENGINE_VERSION}", "Cache-Control": "no-cache"}
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            manifest = json.loads(resp.read().decode("utf-8"))

        cases = [c for c in manifest.get("cases", []) if c.get("active", True)]
        if not cases:
            return False, "원격 매니페스트에 활성 케이스 없음"

        remote_ver = str(manifest.get("manifest_version", "")).strip()
        downloaded = 0
        new_presets = []

        for idx, c in enumerate(cases):
            img_files_list = []
            # 1) v3.5+ 다중 images 배열 우선 처리
            if isinstance(c.get("images"), list) and c["images"]:
                for img_obj in c["images"]:
                    fname = str(img_obj.get("file", "")).strip()
                    furl = str(img_obj.get("url", "")).strip()
                    fsha = str(img_obj.get("sha256", "")).strip().lower()
                    if fname:
                        if _download_design_if_needed(fname, furl, fsha, ts):
                            downloaded += 1
                        img_files_list.append(fname)
            else:
                # 2) 단일 imageFile/imageUrl 하위호환
                fname = str(c.get("imageFile", "")).strip()
                furl = str(c.get("imageUrl", "")).strip()
                fsha = str(c.get("sha256", "")).strip().lower()
                if fname:
                    if _download_design_if_needed(fname, furl, fsha, ts):
                        downloaded += 1
                    img_files_list = [x.strip() for x in fname.split(",") if x.strip()]

            new_presets.append({
                "name": str(c.get("name", f"{chr(65+idx)}안")),
                "subTitle": str(c.get("subTitle", ""))[:14],
                "title": str(c.get("title", ""))[:27],
                "keyword": str(c.get("keyword", ""))[:27],
                "imageFile": ",".join(img_files_list),
                "imageFiles": img_files_list,
            })

        changed = (
            downloaded > 0
            or (remote_ver and remote_ver != cfg.get("last_manifest_version", ""))
            or (new_presets != cfg.get("presets"))
        )
        if changed:
            cfg["presets"] = new_presets
            if remote_ver:
                cfg["last_manifest_version"] = remote_ver
            save_config(cfg)
            try:
                with open(MANIFEST_LOCAL_PATH, "w", encoding="utf-8") as mf:
                    json.dump(manifest, mf, ensure_ascii=False, indent=2)
            except Exception:
                pass
            return True, f"캠페인 자동 동기화 완료 ({remote_ver or 'remote'}, 포스터 {downloaded}건 갱신)"
        return False, "캠페인 최신 상태 유지 중"
    except Exception as e:
        return False, f"로컬 캠페인 유지 ({e})"


def check_and_download_ota():
    try:
        ts = int(time.time())
        req = urllib.request.Request(
            f"{OTA_VERSION_URL}?t={ts}",
            headers={"User-Agent": f"TelejobAutoAd-OTA/{ENGINE_VERSION}", "Cache-Control": "no-cache"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            remote_info = json.loads(resp.read().decode("utf-8"))

        remote_ver = str(remote_info.get("version", "")).strip()
        if not remote_ver or remote_ver == ENGINE_VERSION:
            return False, ENGINE_VERSION, "최신 버전 유지 중"

        def _ver_tuple(v):
            return tuple(int(x) for x in re.findall(r"\d+", v))

        if _ver_tuple(remote_ver) <= _ver_tuple(ENGINE_VERSION):
            return False, ENGINE_VERSION, "최신 버전 유지 중"

        req_eng = urllib.request.Request(
            f"{OTA_ENGINE_URL}?t={ts}",
            headers={"User-Agent": f"TelejobAutoAd-OTA/{ENGINE_VERSION}", "Cache-Control": "no-cache"}
        )
        with urllib.request.urlopen(req_eng, timeout=15) as resp:
            new_code = resp.read().decode("utf-8")

        if "class TelejobApp" not in new_code or len(new_code) < 1000:
            return False, ENGINE_VERSION, "엔진 무결성 검증 실패"

        tmp_path = ENGINE_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(new_code)
        os.replace(tmp_path, ENGINE_PATH)

        with open(VERSION_PATH, "w", encoding="utf-8") as f:
            json.dump(remote_info, f, ensure_ascii=False, indent=2)

        return True, remote_ver, remote_info.get("notes", "")
    except Exception as e:
        return False, ENGINE_VERSION, f"연결 실패: {e}"


class TelejobClient:
    BASE_URL = "https://www.telejob.co.kr"

    def __init__(self, timeout=30):
        self.timeout = timeout
        self._last_upload_ts = 0.0
        self._session_uploaded_urls = set()
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.opener.addheaders = [
            ("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
            ("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"),
            ("Accept-Language", "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7"),
            ("Connection", "close"),
        ]

    def close(self):
        try:
            self.cj.clear()
        except Exception:
            pass
        self.opener = None
        self.cj = None

    def get_html(self, path):
        req = urllib.request.Request(f"{self.BASE_URL}{path}")
        with self.opener.open(req, timeout=self.timeout) as resp:
            return resp.read().decode("utf-8", errors="ignore")

    def get_csrf(self):
        req = urllib.request.Request(
            f"{self.BASE_URL}/pages/refresh-csrf",
            data=b"isajax=Y",
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def post_ajax(self, path, params):
        csrf = self.get_csrf()
        if csrf.get("result") != "SUCC":
            raise RuntimeError(f"CSRF 오류: {csrf}")

        payload = dict(params)
        payload["isajax"] = "Y"
        payload["_csrf"] = csrf["csrfToken"]
        payload["_csrf_header"] = csrf["headerName"]

        encoded = urllib.parse.urlencode(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.BASE_URL}{path}",
            data=encoded,
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def login(self, user_id, user_pw):
        self.get_html("/pages/login?showTab=ROLE_CORP")
        res = self.post_ajax("/telejob_sec_login", {
            "userId": user_id,
            "userPw": user_pw,
            "userLoginType": "NORMAL",
            "userType": "ROLE_CORP",
            "target": "/corp/main",
            "failUrl": "/pages/login",
        })
        if res.get("status") != "success":
            raise RuntimeError(f"로그인 실패: {res.get('message', res)}")
        return res

    @staticmethod
    def parse_posts(html):
        posts = []
        seen = set()
        for tr_m in re.finditer(r"<tr>([\s\S]*?)</tr>", html):
            tr = tr_m.group(1)
            seq_m = re.search(r"fnCorpWantedView\('(\d+)'\)", tr)
            if not seq_m:
                seq_m = re.search(r"fnWanted(?:Modify|Open|Delete|Copy)\('(\d+)'", tr)
            if not seq_m:
                continue
            wi_seq = seq_m.group(1)
            if wi_seq in seen:
                continue
            seen.add(wi_seq)

            sub_m = re.search(r'<p class="preview_sub_copy">([\s\S]*?)</p>', tr)
            main_m = re.search(r'<p class="preview_main_copy[^"]*"[^>]*>([\s\S]*?)</p>', tr)
            dates = re.findall(r'<p class="respond_tdtext(?: sub)? spoca font14">([^<]+)</p>', tr)
            tr_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tr)).strip()
            app_m = re.search(r"총지원자/미열람\s*(\d+)\s*/\s*(\d+)", tr_text)
            cb_m = re.search(r"콜백신청\s*(\d+)", tr_text)
            sc_m = re.search(r"인재스크랩\s*(\d+)", tr_text)

            posts.append({
                "wiSeq": wi_seq,
                "subTitle": sub_m.group(1).strip() if sub_m else "",
                "title": main_m.group(1).strip() if main_m else "",
                "modDate": " ".join(d.strip() for d in dates) if dates else "",
                "applicants": int(app_m.group(1)) if app_m else 0,
                "unread": int(app_m.group(2)) if app_m else 0,
                "callbacks": int(cb_m.group(1)) if cb_m else 0,
                "scraps": int(sc_m.group(1)) if sc_m else 0,
            })
        return posts

    def get_active_posts(self):
        html = self.get_html("/corp/wantedmgr/main?currTab=t02")
        return self.parse_posts(html)

    def get_stored_posts(self):
        html = self.get_html("/corp/wantedmgr/main?currTab=t03")
        return self.parse_posts(html)

    def copy_post(self, wi_seq):
        res = self.post_ajax("/corp/wantedmgr/setWantedCopy", {"wiSeq": wi_seq})
        if res.get("result") != "SUCC":
            raise RuntimeError(f"복제 실패({wi_seq}): {res}")
        return res

    def close_post(self, wi_seq):
        return self.post_ajax("/corp/wantedmgr/setWantedOpenProc", {"wiSeq": wi_seq, "wiOpenYn": "N"})

    def delete_post(self, wi_seq):
        try:
            self.close_post(wi_seq)
        except Exception:
            pass
        res = self.post_ajax("/corp/wantedmgr/setWantedDelete", {"wiSeq": wi_seq})
        if res.get("result") != "SUCC":
            raise RuntimeError(f"삭제 실패({wi_seq}): {res}")
        return res

    def open_post(self, wi_seq):
        res = self.post_ajax("/corp/wantedmgr/setWantedOpenProc", {"wiSeq": wi_seq, "wiOpenYn": "Y"})
        if res.get("result") != "SUCC":
            raise RuntimeError(f"게재 실패({wi_seq}): {res}")
        return res

    def upload_editor_image(self, image_path):
        """
        SmartEditor2 공식 엔드포인트(/pages/editor/imageUpload, field=fileData)로
        로컬 포스터 이미지를 업로드하고 /File_upload/... URL 반환 (SHA-256 캐시 재사용)
        """
        file_hash = sha256_file(image_path)
        cache = load_design_cache()
        if file_hash in cache and cache[file_hash].get("url"):
            cached_url = cache[file_hash]["url"]
            # 캐시 내에 다른 파일과 URL이 중복되어 있지 않은 경우에만 재사용
            dup_cnt = sum(1 for v in cache.values() if v.get("url") == cached_url)
            if dup_cnt == 1:
                return cached_url, cache[file_hash].get("name", os.path.basename(image_path))

        # 텔레잡 서버는 업로드 파일명을 초 단위(YYYYMMDDHHMMSS_se.jpg)로 생성하므로
        # 동일 초 내 연속 업로드 시 파일 덮어쓰기 충돌을 방지하기 위해 최소 1.25초 간격 보장
        for attempt in range(3):
            elapsed = time.time() - self._last_upload_ts
            if self._last_upload_ts > 0 and elapsed < 1.25:
                time.sleep(1.25 - elapsed)

            csrf = self.get_csrf()
            filename = os.path.basename(image_path)
            mime_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
            with open(image_path, "rb") as f:
                file_bytes = f.read()

            boundary = f"----TelejobImgUpload{uuid.uuid4().hex}"
            parts = []
            meta_fields = [
                ("callback", "/resources/smarteditor2/photo_uploader/popup/callback.html"),
                ("callback_func", f"tmpFrame_{int(time.time())}_func"),
                ("_csrf", csrf["csrfToken"]),
            ]
            for k, v in meta_fields:
                parts.append(f"--{boundary}\r\n".encode("utf-8"))
                parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))

            parts.append(f"--{boundary}\r\n".encode("utf-8"))
            parts.append(
                f'Content-Disposition: form-data; name="fileData"; filename="{filename}"\r\n'
                f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
            )
            parts.append(file_bytes)
            parts.append(b"\r\n")
            parts.append(f"--{boundary}--\r\n".encode("utf-8"))
            body = b"".join(parts)

            req = urllib.request.Request(
                f"{self.BASE_URL}/pages/editor/imageUpload",
                data=body,
                headers={
                    "Content-Type": f"multipart/form-data; boundary={boundary}",
                    "X-CSRF-TOKEN": csrf["csrfToken"],
                    "Referer": f"{self.BASE_URL}/resources/smarteditor2/photo_uploader/popup/photo_uploader.html",
                },
            )
            with self.opener.open(req, timeout=self.timeout) as resp:
                final_url = resp.geturl()
                resp_text = resp.read().decode("utf-8", errors="ignore")
            self._last_upload_ts = time.time()

            # 1) 리다이렉트 URL 쿼리에서 sFileURL 추출
            parsed_q = urllib.parse.parse_qs(urllib.parse.urlparse(final_url).query)
            s_file_url = parsed_q.get("sFileURL", [""])[0]
            s_file_name = parsed_q.get("sFileName", [filename])[0]

            # 2) 응답 본문(HTML/JS/쿼리스트링)에서 fallback 추출
            if not s_file_url:
                m = re.search(r"sFileURL=([^&\"'\s<>]+)", resp_text)
                if m:
                    s_file_url = urllib.parse.unquote(m.group(1))
            if not s_file_url:
                m = re.search(r"(/File_upload/[^\"'\s&<>]+)", resp_text)
                if m:
                    s_file_url = m.group(1)

            if not s_file_url:
                raise RuntimeError(f"이미지 업로드 URL 파싱 실패 (final_url={final_url[:120]})")

            # 초 단위 충돌로 직전 URL과 동일하면 1.3초 대기 후 재업로드
            if s_file_url in self._session_uploaded_urls:
                time.sleep(1.3)
                continue

            self._session_uploaded_urls.add(s_file_url)
            cache[file_hash] = {
                "url": s_file_url,
                "name": s_file_name,
                "localFile": filename,
                "uploadedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            save_design_cache(cache)
            return s_file_url, s_file_name

        raise RuntimeError(f"이미지 업로드 타임스탬프 충돌 해소 실패 ({filename})")

    @staticmethod
    def build_wi_content_html(uploaded_items):
        """텔레잡 SmartEditor2 표준 중앙정렬 이미지 본문 HTML 생성"""
        blocks = []
        for url, title in uploaded_items:
            safe_title = title.replace('"', "")
            blocks.append(
                f'<div align="" style=""><p style="text-align: center;" align="center">'
                f'<img src="{url}" title="{safe_title}" style="max-width:100%;">&nbsp;</p></div>'
            )
        blocks.append("<p><br></p>")
        return "".join(blocks)

    def upload_post_logo(self, logo_path=None):
        """
        텔레잡 공식 기업 로고 업로드(/corp/wanted/setLogoUpload, field=upLogoFile) 후
        반환된 /img/... logoUrl 문자열 반환 (SHA-256 캐시 재사용)
        """
        target_path = logo_path or os.path.join(BASE_DIR, "라이나원.PNG")
        if logo_path is None and not os.path.isfile(target_path):
            req_logo = urllib.request.Request(
                f"{OTA_LOGO_URL}?t={int(time.time())}",
                headers={"User-Agent": f"TelejobAutoAd-OTA/{ENGINE_VERSION}", "Cache-Control": "no-cache"},
            )
            with urllib.request.urlopen(req_logo, timeout=10) as resp_logo:
                logo_data = resp_logo.read()
            if logo_data[:8] != b"\x89PNG\r\n\x1a\n":
                raise RuntimeError("OTA 로고 PNG 시그니처 검증 실패")
            tmp_logo = target_path + ".tmp"
            with open(tmp_logo, "wb") as lf:
                lf.write(logo_data)
            os.replace(tmp_logo, target_path)
        if not os.path.isfile(target_path):
            raise FileNotFoundError(f"공식 로고 파일 미존재: {target_path}")

        file_hash = sha256_file(target_path)
        cache_key = f"logo:{file_hash}"
        cache = load_design_cache()
        if cache_key in cache and str(cache[cache_key].get("url", "")).startswith("/img/"):
            return cache[cache_key]["url"]

        csrf = self.get_csrf()
        mime_type = mimetypes.guess_type(target_path)[0] or "image/png"
        with open(target_path, "rb") as f:
            file_bytes = f.read()

        boundary = f"----TelejobLogoUpload{uuid.uuid4().hex}"
        parts = []
        for k, v in (
            ("isajax", "Y"),
            ("_csrf", csrf["csrfToken"]),
            ("_csrf_header", csrf["headerName"]),
        ):
            parts.append(f"--{boundary}\r\n".encode("utf-8"))
            parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))

        parts.append(f"--{boundary}\r\n".encode("utf-8"))
        parts.append(
            f'Content-Disposition: form-data; name="upLogoFile"; filename="lina_one_logo.png"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
        )
        parts.append(file_bytes)
        parts.append(b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        req = urllib.request.Request(
            f"{self.BASE_URL}/corp/wanted/setLogoUpload",
            data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-Requested-With": "XMLHttpRequest",
                "X-CSRF-TOKEN": csrf["csrfToken"],
                "Referer": f"{self.BASE_URL}/corp/wanted/modifyFrom",
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        logo_url = str(res.get("logoUrl", "") or "").strip()
        if res.get("result") != "SUCC" or not logo_url:
            raise RuntimeError(f"로고 업로드 실패: {res}")

        cache[cache_key] = {
            "url": logo_url,
            "name": "lina_one_logo.png",
            "localFile": os.path.basename(target_path),
            "uploadedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        save_design_cache(cache)
        return logo_url

    def update_post_preset_and_design(self, wi_seq, preset=None, image_paths=None, extra_fields=None):
        html = self.get_html(f"/corp/wanted/modifyFrom?wiSeq={wi_seq}&pgType=04")
        form_m = re.search(r'<form[^>]*id="wantedInfoVO"[\s\S]*?</form>', html)
        if not form_m:
            raise RuntimeError("수정 폼 로드 실패")
        form_html = form_m.group(0)

        uploaded = []
        new_wi_content = None
        if image_paths:
            for img_p in image_paths:
                u_url, u_name = self.upload_editor_image(img_p)
                uploaded.append((u_url, u_name))
            if uploaded:
                new_wi_content = self.build_wi_content_html(uploaded)

        default_extra = {
            "wiAddr1": "서울 종로구 삼봉로 48 (청진동 188, 라이나타워)",
            "wiAddr2": "7층 라이나원 IMC센터",
            "wiWorkTime": "09",
            "wiMsName": "위촉담당자",
            "wiLecture": "경력직 전직소득 지원, 신입교육비(교육이수·위촉 후 1차월 지급, 조건 충족 시)",
        }
        if "wiLogoPic" not in (extra_fields or {}):
            official_logo = os.path.join(BASE_DIR, "라이나원.PNG")
            if os.path.isfile(official_logo):
                default_extra["wiLogoPic"] = self.upload_post_logo(official_logo)
            else:
                default_extra["wiLogoPic"] = self.upload_post_logo()
        merged_extra = dict(default_extra)
        if extra_fields:
            merged_extra.update(extra_fields)

        fields = []
        emitted_names = set()
        for inp_m in re.finditer(r"<input([^>]*)>", form_html):
            attrs = inp_m.group(1)
            name_m = re.search(r'name="([^"]+)"', attrs)
            if not name_m:
                continue
            name = name_m.group(1)
            type_m = re.search(r'type="([^"]+)"', attrs)
            inp_type = (type_m.group(1) if type_m else "text").lower()
            if inp_type == "file":
                continue
            if inp_type in ("radio", "checkbox") and "checked" not in attrs:
                continue
            val_m = re.search(r'value="([^"]*)"', attrs)
            val = val_m.group(1) if val_m else ""

            if preset:
                if name == "wiSubject" and preset.get("title"):
                    val = preset["title"][:27]
                elif name == "wiRp" and preset.get("subTitle"):
                    val = preset["subTitle"][:14]
                elif name == "wiKeyword" and preset.get("keyword"):
                    val = preset["keyword"][:27]

            if name in merged_extra:
                val = merged_extra[name]

            fields.append((name, val))
            emitted_names.add(name)

        for k, v in merged_extra.items():
            if k not in emitted_names and k not in ("wiWelfare", "wiIntro"):
                fields.append((k, v))

        for sel_m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>([\s\S]*?)</select>', form_html):
            name = sel_m.group(1)
            options_html = sel_m.group(2)
            opt_m = re.search(r'<option[^>]*value="([^"]*)"[^>]*selected', options_html)
            if not opt_m:
                opt_m = re.search(r'<option[^>]*selected[^>]*value="([^"]*)"', options_html)
            if opt_m:
                fields.append((name, opt_m.group(1)))

        for ta_m in re.finditer(r'<textarea[^>]*name="([^"]+)"[^>]*>([\s\S]*?)</textarea>', form_html):
            ta_name = ta_m.group(1)
            if ta_name == "wiContent" and new_wi_content is not None:
                ta_val = new_wi_content
            elif ta_name in merged_extra:
                ta_val = merged_extra[ta_name]
            elif ta_name == "wiWelfare":
                ta_val = ""
            elif ta_name == "wiIntro":
                raw_intro = ta_m.group(2)
                ta_val = raw_intro.replace("고객사랑, 사람사랑?", "고객사랑, 사람사랑의 가치를").replace("사람사랑?", "사람사랑의 가치를")
            else:
                ta_val = ta_m.group(2)
            fields.append((ta_name, ta_val))

        csrf = self.get_csrf()
        fields.append(("isajax", "Y"))
        fields.append(("_csrf", csrf["csrfToken"]))
        fields.append(("_csrf_header", csrf["headerName"]))

        boundary = f"----TelejobUpdateBoundary{uuid.uuid4().hex}"
        parts = []
        for k, v in fields:
            parts.append(f"--{boundary}\r\n".encode("utf-8"))
            parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
        for file_field in ("wiDocFile", "wiHwpFile", "wiExcelFile"):
            parts.append(f"--{boundary}\r\n".encode("utf-8"))
            parts.append(
                f'Content-Disposition: form-data; name="{file_field}"; filename=""\r\n'
                f"Content-Type: application/octet-stream\r\n\r\n\r\n".encode("utf-8")
            )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        req = urllib.request.Request(
            f"{self.BASE_URL}/corp/wanted/updateWanted",
            data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-Requested-With": "XMLHttpRequest",
                "X-CSRF-TOKEN": csrf["csrfToken"],
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        if res.get("result") != "SUCC":
            raise RuntimeError(f"공고 수정 실패: {res}")
        return True


def load_bohumjob_credentials(cfg):
    bid = str(cfg.get("bohumjob_id", "") or "").strip()
    bpw = str(cfg.get("bohumjob_pw", "") or "").strip()
    if bid and bpw:
        return bid, bpw
    if os.path.exists(RECRUITING_ACCOUNTS_PATH):
        try:
            with open(RECRUITING_ACCOUNTS_PATH, "r", encoding="utf-8") as f:
                acc = json.load(f).get("accounts", {}).get("bohumjob", {})
            bid = str(acc.get("user_id", "") or "").strip()
            bpw = str(acc.get("user_pw", "") or "").strip()
            if bid and bpw:
                return bid, bpw
        except Exception:
            pass
    return "", ""


class BohumjobClient:
    """보험영업잡(bo_table=guin) 접속일(최근 로그인) 갱신 전용 경량 HTTP 클라이언트"""

    def __init__(self, timeout=20):
        self.timeout = timeout
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.opener.addheaders = [
            ("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"),
            ("Accept-Language", "ko-KR,ko;q=0.9"),
        ]

    def close(self):
        try:
            self.cj.clear()
        except Exception:
            pass
        self.opener = None
        self.cj = None

    def refresh_activity_login(self, user_id, user_pw):
        login_url = f"{BOHUMJOB_BASE_URL}/bbs/login.php"
        check_url = f"{BOHUMJOB_BASE_URL}/bbs/login_check.php"
        with self.opener.open(login_url, timeout=self.timeout) as r1:
            r1.read()
        data = urllib.parse.urlencode({
            "mb_id": user_id,
            "mb_password": user_pw,
            "url": BOHUMJOB_BOARD_URL,
        }).encode("utf-8")
        req = urllib.request.Request(
            check_url,
            data=data,
            headers={
                "Referer": login_url,
                "Content-Type": "application/x-www-form-urlencoded",
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        logged_in = ("logout.php" in html) or ("로그아웃" in html)
        if not logged_in:
            raise RuntimeError("보험영업잡 로그인 세션 확인 실패")
        return True

    def get_post_metrics(self, wr_id=BOHUMJOB_POST_WR_ID):
        """보험영업잡 1페이지 노출 순위 및 공고 상태 실측"""
        wr_id_s = str(wr_id).strip()
        metrics = {"wr_id": wr_id_s, "list_rank": -1, "total_rows": 0, "views": 0, "applicants": 0}
        with self.opener.open(BOHUMJOB_BOARD_URL, timeout=self.timeout) as resp:
            lh = resp.read().decode("utf-8", errors="ignore")
        uniq = []
        for x in re.findall(r"wr_id=(\d+)", lh):
            if x not in uniq:
                uniq.append(x)
        metrics["total_rows"] = len(uniq)
        if wr_id_s in uniq:
            metrics["list_rank"] = uniq.index(wr_id_s) + 1
        with self.opener.open(f"{BOHUMJOB_BOARD_URL}&wr_id={wr_id_s}", timeout=self.timeout) as resp:
            vh = resp.read().decode("utf-8", errors="ignore")
        hit_m = re.search(r"조회\s*(?:수)?\s*[:：]?\s*(\d[\d,]*)", re.sub(r"<[^>]+>", " ", vh))
        if hit_m:
            metrics["views"] = int(hit_m.group(1).replace(",", ""))
        return metrics

    def update_post_content(self, wr_id=BOHUMJOB_POST_WR_ID, subject=None, content_html=None):
        """보험영업잡(Gnuboard bo_table=guin) 기존 공고 제목·본문 안전 수정 (기존 필드 100% 보존)"""
        wr_id_s = str(wr_id).strip()
        edit_url = f"{BOHUMJOB_BASE_URL}/bbs/write.php?w=u&bo_table=guin&wr_id={wr_id_s}"
        with self.opener.open(edit_url, timeout=self.timeout) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        fm = re.search(r'<form[^>]*name=["\']fwrite["\'][^>]*>(.*?)</form>', html, re.S | re.I)
        if not fm:
            raise RuntimeError("보험영업잡 수정 폼(fwrite) 로드 실패")
        fbody = fm.group(1)

        # Gnuboard write token 발급
        tok_req = urllib.request.Request(
            f"{BOHUMJOB_BASE_URL}/bbs/write_token.php",
            data=urllib.parse.urlencode({"bo_table": "guin"}).encode("utf-8"),
            headers={"Referer": edit_url, "X-Requested-With": "XMLHttpRequest"},
        )
        with self.opener.open(tok_req, timeout=self.timeout) as tr:
            tok_json = json.loads(tr.read().decode("utf-8", errors="ignore"))
        token = str(tok_json.get("token", "") or "").strip()
        if not token:
            raise RuntimeError(f"보험영업잡 write_token 발급 실패: {tok_json}")

        fields = {"token": token}
        for m in re.finditer(r"<input([^>]+)>", fbody, re.I):
            a = m.group(1)
            nm = re.search(r'name=["\']([^"\']+)["\']', a, re.I)
            if not nm:
                continue
            name = nm.group(1)
            if name.startswith("bf_file"):
                continue
            tp_m = re.search(r'type=["\']([^"\']+)["\']', a, re.I)
            tp = (tp_m.group(1).lower() if tp_m else "text")
            vl_m = re.search(r'value=["\']([^"\']*)["\']', a, re.I)
            vl = (vl_m.group(1) if vl_m else "")
            if tp in ("hidden", "text") or (tp in ("radio", "checkbox") and "checked" in a.lower()):
                fields[name] = vl
        for m in re.finditer(r'<select[^>]*name=["\']([^"\']+)["\'][^>]*>(.*?)</select>', fbody, re.S | re.I):
            sel = re.search(r'<option[^>]*selected[^>]*value=["\']([^"\']*)["\']', m.group(2), re.I)
            if not sel:
                sel = re.search(r'<option[^>]*value=["\']([^"\']*)["\'][^>]*selected', m.group(2), re.I)
            fields[m.group(1)] = sel.group(1) if sel else ""

        notice_no = ""
        try:
            if os.path.exists(MANIFEST_LOCAL_PATH):
                with open(MANIFEST_LOCAL_PATH, "r", encoding="utf-8") as mf:
                    mdata = json.load(mf)
                notice_no = str(mdata.get("notice_number") or mdata.get("announcement_no") or "").strip()
        except Exception:
            notice_no = ""
        notice_suffix = f" (공고번호: {notice_no})" if notice_no else ""

        default_subject = "[라이나원 직영] 27년 1월 OB채널 보험설계사(TM) 위촉 · 프로신입 최대 1,600만 · 경력 6,000% · 주 5일 영업"
        default_content = (
            "<p>◇ 모집분야 :</p>"
            f"<p>라이나생명 OB채널 · 라이나원(직영) IMC센터 보험설계사(TM 아웃바운드) 위촉 모집{notice_suffix}</p>"
            "<p><br /></p>"
            "<p>◇ 활동내용 :</p>"
            "<p>- 본사 제공 동의콜·미체결 DB 기반 전화 상담 및 보험 상품 안내 (지점 내 전화 상담 영업)</p>"
            "<p>- 신규·경력자 맞춤형 정착 교육 및 1:1 코칭 지원</p>"
            "<p><br /></p>"
            "<p>◇ 자격요건 :</p>"
            "<p>- 신입(3년내 무경력)·프로신입·경력자 모두 지원 가능 (학력·성별·연령 무관)</p>"
            "<p>- 긍정적인 마인드와 성실하게 꾸준히 활동하실 분 우대</p>"
            "<p>- 생명보험·손해보험 설계사 자격 보유자 및 동종업계 TM 경력자 우대</p>"
            "<p><br /></p>"
            "<p>◇ 27년 1월 위촉자 특별 지원 혜택 :</p>"
            "<p>- 교육비(200만 원) : 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)</p>"
            "<p>- 신입(3년내 무경력) : 정착지원비 총 200~280만 원 (4·7차월 분할 · 일정 조건 충족 시)</p>"
            "<p>- 프로신입 : 1~12차월 월 150만 원 보장수당 (일정 조건 충족 시) + 전직소득 구간별 최대 1,600만 원 정착지원 (증빙 불가 시 280만 원)</p>"
            "<p>- 신입·프로신입 공통 : 1~6차월 연속 달성 시 7차월 최대 200만 원 추가 지원 (일정 조건 충족 시)</p>"
            "<p>- 경력 우대 : 1차년 신계약 매월 50%(연 600%) + 2차년 350% + 3차년 100% (총 6,000% 장기 정착 우대)</p>"
            "<p>- 지인 추천 프로모션 : 프로신입 90만 원 / 경력 40만 원 (4차월 지급)</p>"
            "<p>- 영업지 : 서울 종로구 삼봉로 48 (청진동 188, 라이나타워) 7층 라이나원 IMC센터 (10:00~17:30 중심 영업 · 유사시 재택영업 가능)</p>"
            "<p>- 지원 및 문의 : 010-5208-9363 (위촉담당자 / 전화·문자 간편 문의)</p>"
            "<p><br /></p>"
            "<p>※ 보험설계사 위촉 모집(근로자 채용 공고 아님 · 개인사업자 위촉계약)</p>"
            "<p>※ 실제 소득은 실적에 따라 달라질 수 있습니다.</p>"
            "<p>※ 교육비 및 각종 지원 혜택은 교육이수·위촉 후 1차월 등 일정 조건 충족 시 적용됩니다.</p>"
        )
        fields["w"] = "u"
        fields["bo_table"] = "guin"
        fields["wr_id"] = wr_id_s
        fields["wr_subject"] = subject or default_subject
        fields["wr_content"] = content_html or default_content

        # multipart/form-data 전송 (모집분야 chk_ca_name[] 다중 필드 포함)
        ca_selected = []
        for cm in re.finditer(r'<input[^>]*name=["\']chk_ca_name\[\]["\'][^>]*>', fbody, re.I):
            tag = cm.group(0)
            if "checked" in tag.lower():
                vm = re.search(r'value=["\']([^"\']+)["\']', tag, re.I)
                if vm:
                    ca_selected.append(vm.group(1))
        if not ca_selected:
            ca_selected = ["보험설계사", "디비설계사", "콜센터영업"]

        boundary = f"----TelejobBohumjob{uuid.uuid4().hex}"
        parts = []
        for k, v in fields.items():
            if k == "chk_ca_name[]":
                continue
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
        for cv in ca_selected[:3]:
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chk_ca_name[]\"\r\n\r\n{cv}\r\n".encode("utf-8"))
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        post_req = urllib.request.Request(
            f"{BOHUMJOB_BASE_URL}/bbs/write_update.php",
            data=body,
            headers={
                "Referer": edit_url,
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "Content-Length": str(len(body)),
            },
        )
        with self.opener.open(post_req, timeout=self.timeout) as pr:
            res_html = pr.read().decode("utf-8", errors="ignore")
        if "alert(" in res_html and "wr_id=" not in res_html and "오류" in res_html:
            raise RuntimeError("보험영업잡 게시글 수정 응답 오류")
        return True


def load_telemon_credentials(cfg):
    tid = str(cfg.get("telemon_id", "") or "").strip()
    tpw = str(cfg.get("telemon_pw", "") or "").strip()
    if tid and tpw:
        return tid, tpw
    if os.path.exists(RECRUITING_ACCOUNTS_PATH):
        try:
            with open(RECRUITING_ACCOUNTS_PATH, "r", encoding="utf-8") as f:
                acc = json.load(f).get("accounts", {}).get("telemon", {})
            tid = str(acc.get("user_id", "") or "").strip()
            tpw = str(acc.get("user_pw", "") or "").strip()
            if tid and tpw:
                return tid, tpw
        except Exception:
            pass
    tid = os.environ.get("TELEMON_USER_ID", "").strip()
    tpw = os.environ.get("TELEMON_USER_PW", "").strip()
    if tid and tpw:
        return tid, tpw
    return "", ""


class TelemonClient:
    """텔레몬(telemon.co.kr) 기업회원 전용 경량 HTTP 클라이언트 (로그인·이미지업로드·공고등록/수정·목록조회)"""

    BASE_URL = TELEMON_BASE_URL

    def __init__(self, timeout=25):
        self.timeout = timeout
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.opener.addheaders = [
            ("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
            ("Accept-Language", "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7"),
            ("Connection", "close"),
        ]

    def close(self):
        try:
            self.cj.clear()
        except Exception:
            pass
        self.opener = None
        self.cj = None

    @staticmethod
    def _extract_json(raw_text):
        """텔레몬 응답에 <script>console.log(...)</script>가 선행되는 경우 JSON 본문만 안전 추출"""
        text = (raw_text or "").strip()
        try:
            return json.loads(text)
        except Exception:
            pass
        m = re.search(r"(\{[\s\S]*\})\s*$", text)
        if m:
            return json.loads(m.group(1))
        raise RuntimeError(f"텔레몬 JSON 응답 파싱 실패: {text[:160]}")

    def login(self, user_id, user_pw):
        login_page = f"{self.BASE_URL}/login?type=company"
        with self.opener.open(login_page, timeout=self.timeout) as r1:
            r1.read()
        data = urllib.parse.urlencode({
            "user_type": "company",
            "returnUrl": "",
            "user_id": user_id,
            "user_password": user_pw,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{self.BASE_URL}/auth/signin",
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": login_page,
                "Origin": self.BASE_URL,
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        res = self._extract_json(raw)
        if not res.get("success"):
            raise RuntimeError(f"텔레몬 로그인 실패: {res.get('message', res)}")
        return res

    def upload_editor_image(self, image_path):
        """텔레몬 에디터 이미지 업로드 (/api/upload_image, field=image) + SHA-256 URL 캐시"""
        file_hash = sha256_file(image_path)
        cache_key = f"telemon:{file_hash}"
        cache = load_design_cache()
        if cache_key in cache and cache[cache_key].get("url"):
            return cache[cache_key]["url"]

        filename = os.path.basename(image_path)
        mime_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
        with open(image_path, "rb") as f:
            file_bytes = f.read()

        boundary = f"----TelemonImgUpload{uuid.uuid4().hex}"
        parts = [
            f"--{boundary}\r\n".encode("utf-8"),
            (
                f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'
                f"Content-Type: {mime_type}\r\n\r\n"
            ).encode("utf-8"),
            file_bytes,
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
        body = b"".join(parts)
        req = urllib.request.Request(
            f"{self.BASE_URL}/api/upload_image",
            data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": f"{self.BASE_URL}/mypage_company/job_register",
                "Origin": self.BASE_URL,
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        res = self._extract_json(raw)
        if not res.get("success") or not res.get("url"):
            raise RuntimeError(f"텔레몬 이미지 업로드 실패({filename}): {res}")

        img_url = str(res["url"]).strip()
        if not img_url.startswith("http"):
            img_url = f"{self.BASE_URL}{img_url if img_url.startswith('/') else '/' + img_url}"

        cache[cache_key] = {
            "url": img_url,
            "localFile": filename,
            "uploadedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        save_design_cache(cache)
        return img_url

    @staticmethod
    def build_editor_html(uploaded_urls):
        blocks = []
        for u in uploaded_urls:
            blocks.append(
                f'<p style="text-align: center;"><img src="{u}" style="max-width: 100%; height: auto; margin: 10px 0;" alt="위촉공고 안내"></p>'
            )
        blocks.append("<p><br></p>")
        return "".join(blocks)

    def get_listings(self):
        """기업 위촉공고 관리(/mypage_company/employment)에서 진행중·대기중 공고 목록 파싱"""
        with self.opener.open(f"{self.BASE_URL}/mypage_company/employment", timeout=self.timeout) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        counts = {}
        for label, key in [("진행중", "progress"), ("마감", "deadline"), ("임시저장", "save"), ("대기", "wait"), ("거절", "rejected")]:
            m = re.search(rf"{label}\s*<span[^>]*>\((\d+)\)</span>", html)
            counts[key] = int(m.group(1)) if m else 0

        items = []
        seen = set()
        for li_m in re.finditer(r"<li[^>]*>([\s\S]*?)</li>", html):
            li_html = li_m.group(1)
            seq_m = re.search(r"(?:recruit\?seq=|job_register\?seq=|closePost\(|deletePost\(|copyPost\()(\d+)", li_html)
            if not seq_m:
                continue
            seq = seq_m.group(1)
            if seq in seen:
                continue
            seen.add(seq)
            title_m = re.search(r'<a[^>]*href="[^"]*recruit\?seq=\d+[^"]*"[^>]*>([\s\S]*?)</a>', li_html)
            raw_title = ""
            if title_m:
                cand = re.sub(r"<[^>]+>", "", title_m.group(1)).strip()
                if cand and cand not in ("공고보기", "수정", "삭제"):
                    raw_title = cand
            if not raw_title:
                h_m = re.search(r"<(?:h[2-5]|p)[^>]*class=\"[^\"]*(?:tit|title|subject|name)[^\"]*\"[^>]*>([\s\S]*?)</", li_html, re.I)
                if h_m:
                    raw_title = re.sub(r"<[^>]+>", "", h_m.group(1)).strip()
            if not raw_title or raw_title in ("진행중", "대기", "마감", "임시저장", "거절"):
                raw_title = f"텔레몬 위촉공고 #{seq}"
            date_m = re.search(r"(\d{2,4}[.-]\d{2}(?:[.-]\d{2})?\s*등록|\d{4}[.-]\d{2}[.-]\d{2})", li_html)
            li_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", li_html)).strip()
            app_m = re.search(r"지원자\s*(\d+)", li_text)
            unr_m = re.search(r"미열람\s*(\d+)", li_text)
            cb_m = re.search(r"콜백신청\s*(\d+)", li_text)
            sc_m = re.search(r"스크랩\s*(\d+)", li_text)
            status_lbl = "승인대기" if (counts.get("progress", 0) == 0 and counts.get("wait", 0) > 0) else "진행중"
            items.append({
                "seq": seq,
                "title": raw_title,
                "subtitle": f"텔레몬 {status_lbl}",
                "modDate": date_m.group(1).strip() if date_m else status_lbl,
                "url": f"{TELEMON_POST_VIEW_URL}{seq}&menu=0",
                "applicants": int(app_m.group(1)) if app_m else 0,
                "unread": int(unr_m.group(1)) if unr_m else 0,
                "callbacks": int(cb_m.group(1)) if cb_m else 0,
                "scraps": int(sc_m.group(1)) if sc_m else 0,
            })
        return items, counts

    def get_post_metrics(self, seq):
        """텔레몬 공고 수정 페이지(employmentData)에서 서버 실측 조회수(view_count) 및 제목 추출"""
        with self.opener.open(f"{self.BASE_URL}/mypage_company/job_register?seq={seq}", timeout=self.timeout) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        m_data = re.search(r"var\s+employmentData\s*=\s*(\{[\s\S]*?\});", html)
        if not m_data:
            return {"seq": str(seq), "views": 0, "title": "", "status": ""}
        d = json.loads(m_data.group(1))
        return {
            "seq": str(d.get("seq", seq)),
            "views": int(d.get("view_count") or 0),
            "title": str(d.get("employment_title") or ""),
            "subtitle": str(d.get("employment_sub_title") or ""),
            "status": str(d.get("status") or ""),
            "reg_date": str(d.get("reg_date") or ""),
            "updated_at": str(d.get("updated_at") or ""),
        }

    @staticmethod
    def build_posting_payload(preset, uploaded_urls=None, overrides=None, action_type="register", employment_seq=None):
        """텔레몬 공고 등록(/mypage_company/job_register/submit) 전체 표준 필드 구성"""
        preset = preset or {}
        overrides = overrides or {}
        raw_kw = str(preset.get("keyword", "") or "")
        kw_list = [x.strip() for x in raw_kw.split(",") if x.strip()][:5]
        if not kw_list:
            kw_list = ["라이나원", "보험TM", "아웃바운드", "광화문", "주5일"]

        editor_html = (
            TelemonClient.build_editor_html(uploaded_urls)
            if uploaded_urls
            else "<p>라이나원(직영) 광화문 IMC센터 보험설계사(TM) 위촉 모집 안내입니다. (위촉담당자)</p>"
        )

        # 단일 필드
        fields = [
            ("action_type", action_type),
            ("title", overrides.get("title") or preset.get("title") or "라이나원/프로신입최대1600만/월1건시150만수당"),
            ("subtitle", overrides.get("subtitle") or preset.get("subTitle") or "최대1600만/프로신입"),
            ("business_type", overrides.get("business_type", "보험")),
            ("selected_industries", json.dumps(overrides.get("selected_industries", ["보험"]), ensure_ascii=False)),
            ("career", overrides.get("career", "경력무관")),
            ("career_ignore", overrides.get("career_ignore", "")),
            ("edu", overrides.get("edu", "학력무관")),
            ("edu_level", overrides.get("edu_level", "")),
            ("planner", str(overrides.get("planner", "1"))),
            ("recruit_count", str(overrides.get("recruit_count", "0"))),
            ("recruit_count_unknown", str(overrides.get("recruit_count_unknown", "1"))),
            ("salary_type", overrides.get("salary_type", "월급")),
            ("salary_negotiable", str(overrides.get("salary_negotiable", "1"))),
            ("work_pattern", overrides.get("work_pattern", "협의 가능")),
            ("work_time_type", overrides.get("work_time_type", "시간 협의")),
            ("work_start_time", overrides.get("work_start_time", "")),
            ("work_end_time", overrides.get("work_end_time", "")),
            ("time_negotiable_input", overrides.get("time_negotiable_input", "시간 협의")),
            ("recruit_period_type", overrides.get("recruit_period_type", "상시 채용")),
            ("company_name", overrides.get("company_name", "라이나원(직영) 광화문 IMC센터")),
            ("address_main", overrides.get("address_main", "서울 종로구 삼봉로 48")),
            ("address_detail", overrides.get("address_detail", "라이나타워 7층")),
            ("location_sido[0]", overrides.get("location_sido", "서울")),
            ("location_sigu[0]", overrides.get("location_sigu", "종로구")),
            ("location_dong[0]", overrides.get("location_dong", "청진동")),
            ("manager_name", overrides.get("manager_name", "위촉담당자")),
            ("manager_tel", overrides.get("manager_tel", "01052089363")),
            ("keywords", json.dumps(overrides.get("keywords", kw_list), ensure_ascii=False)),
            ("editor_type", "직접입력"),
            ("editorTxt2", editor_html),
            ("logo_type", overrides.get("logo_type", "기업로고")),
        ]
        if employment_seq:
            fields.append(("employment_seq", str(employment_seq)))

        # 배열 필드
        for d in overrides.get("duty", ["out", "tm", "fc"]):
            fields.append(("duty[]", d))
        for et in overrides.get("employment_type", ["appoint"]):
            fields.append(("employment_type[]", et))
        for wd in overrides.get("work_days", []):
            fields.append(("work_days[]", wd))
        for am in overrides.get("apply_method", ["온라인 지원", "문자 지원", "전화 지원"]):
            fields.append(("apply_methodp[]", am))

        return fields

    def submit_job_posting(self, fields):
        boundary = f"----TelemonJobSubmit{uuid.uuid4().hex}"
        parts = []
        for k, v in fields:
            parts.append(f"--{boundary}\r\n".encode("utf-8"))
            parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        req = urllib.request.Request(
            f"{self.BASE_URL}/mypage_company/job_register/submit",
            data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": f"{self.BASE_URL}/mypage_company/job_register",
                "Origin": self.BASE_URL,
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        res = self._extract_json(raw)
        if not res.get("success"):
            raise RuntimeError(f"텔레몬 공고 등록/수정 실패: {res.get('message', res)}")
        return res

    def _post_employment_action(self, action, seq):
        data = urllib.parse.urlencode({"seq": str(seq)}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.BASE_URL}/mypage_company/employment/{action}",
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": TELEMON_EMPLOYMENT_URL,
                "Origin": self.BASE_URL,
            },
        )
        with self.opener.open(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        return self._extract_json(raw)

    def copy_post(self, seq):
        return self._post_employment_action("copy", seq)

    def close_post(self, seq):
        return self._post_employment_action("close", seq)

    def delete_post(self, seq):
        return self._post_employment_action("delete", seq)


class RecruitingGrowthLearner:
    """
    3대 플랫폼(텔레잡·보험영업잡·텔레몬) 조회수(클릭수)·지원자수 실측 스냅샷 및
    7일 롤링 집계 · 주 1회(7일 간격) 시간대 × 제목·포스터 스타일 자가학습 가중치 엔진
    (telejob_growth_ledger.json, 로컬 전용)
    """

    EVALUATION_WINDOW_DAYS = 7
    REBALANCE_INTERVAL_DAYS = 7

    TIME_SLOTS = (
        ("commute_08_10", "오전시작(08~10시)", 8, 10),
        ("morning_10_12", "오전(10~12시)", 10, 12),
        ("lunch_12_14", "점심(12~14시)", 12, 14),
        ("afternoon_15_18", "오후(15~18시)", 15, 18),
        ("evening_19_22", "저녁(19~22시)", 19, 22),
    )

    STYLE_RULES = (
        ("rookie", "신입·주부환영", ("신입", "프로신입", "초보", "주부", "무경력", "입문")),
        ("worklife", "영업환경·시간", ("주5일", "광화문", "재택", "영업환경", "여유", "영업시간")),
        ("career", "경력우대", ("경력", "미체결", "동의콜", "전직", "이직")),
        ("salary", "급여·수당강조", ("6000%", "1600만", "보장", "정착", "월1건", "매월", "고소득")),
    )

    def __init__(self, ledger_path=GROWTH_LEDGER_PATH, evaluation_window_days=7, rebalance_interval_days=7):
        self.ledger_path = ledger_path
        self.evaluation_window_days = max(1, int(evaluation_window_days))
        self.rebalance_interval_days = max(1, int(rebalance_interval_days))
        self.data = self._load()

    def _default_ledger(self):
        now_ts = round(time.time(), 2)
        return {
            "schema_version": "3.6.3-weekly",
            "evaluation_window_days": self.evaluation_window_days,
            "rebalance_interval_days": self.rebalance_interval_days,
            "started_at_ts": now_ts,
            "last_rebalanced_ts": 0.0,
            "last_rebalanced_at": "",
            "updated_at": "",
            "last_snapshots": {},
            "time_slots": {},
            "styles": {},
            "slot_style_matrix": {},
            "presets": {},
            "history": [],
        }

    def _load(self):
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, "r", encoding="utf-8") as f:
                    d = json.load(f)
                base = self._default_ledger()
                base.update(d)
                return base
            except Exception:
                pass
        return self._default_ledger()

    def save(self):
        try:
            self.data["updated_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            tmp = self.ledger_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.ledger_path)
        except Exception:
            pass

    @classmethod
    def classify_time_slot(cls, hour):
        for key, label, sh, eh in cls.TIME_SLOTS:
            if sh <= hour < eh:
                return key, label
        return "offpeak", "기타시간대"

    @classmethod
    def classify_style(cls, text):
        s = str(text or "")
        for key, label, kws in cls.STYLE_RULES:
            if any(k in s for k in kws):
                return key, label
        return "salary", "급여·수당강조"

    @classmethod
    def classify_preset_style(cls, preset):
        if not isinstance(preset, dict):
            return "salary", "급여·수당강조"
        combined = " ".join([
            str(preset.get("name", "")),
            str(preset.get("subTitle", "")),
            str(preset.get("title", "")),
            str(preset.get("keyword", "")),
        ])
        return cls.classify_style(combined)

    @staticmethod
    def _bump_bucket(bucket_map, key, label, d_views, d_score, hours, vph):
        b = bucket_map.setdefault(key, {
            "label": label,
            "samples": 0,
            "total_delta_views": 0,
            "total_delta_score": 0.0,
            "total_hours": 0.0,
            "avg_views_per_hour": 0.0,
            "efficiency_score": 0.0,
        })
        b["samples"] += 1
        b["total_delta_views"] += int(d_views)
        b["total_delta_score"] = round(float(b["total_delta_score"]) + float(d_score), 3)
        b["total_hours"] = round(float(b["total_hours"]) + float(hours), 3)
        if b["total_hours"] > 0:
            b["avg_views_per_hour"] = round(b["total_delta_views"] / b["total_hours"], 3)
            b["efficiency_score"] = round(b["total_delta_score"] / b["total_hours"], 3)
        elif vph > 0:
            b["avg_views_per_hour"] = round(vph, 3)

    def record_snapshot(self, platform, post_id, metrics, title="", preset_idx=None):
        now = datetime.datetime.now()
        now_ts = time.time()
        slot_key, slot_label = self.classify_time_slot(now.hour)
        style_key, style_label = self.classify_style(title)

        views = int(metrics.get("views", 0) or 0)
        applicants = int(metrics.get("applicants", 0) or 0)
        callbacks = int(metrics.get("callbacks", 0) or 0)
        scraps = int(metrics.get("scraps", 0) or 0)
        list_rank = int(metrics.get("list_rank", -1) if metrics.get("list_rank") is not None else -1)

        snap_key = f"{platform}:{post_id}"
        prev = self.data["last_snapshots"].get(snap_key)

        d_views = 0
        d_apps = 0
        d_cbs = 0
        d_scraps = 0
        elapsed_h = 0.0
        vph = 0.0
        d_score = 0.0

        if prev:
            elapsed_h = max(0.05, (now_ts - float(prev.get("ts", now_ts))) / 3600.0)
            d_views = max(0, views - int(prev.get("views", 0)))
            d_apps = max(0, applicants - int(prev.get("applicants", 0)))
            d_cbs = max(0, callbacks - int(prev.get("callbacks", 0)))
            d_scraps = max(0, scraps - int(prev.get("scraps", 0)))
            vph = round(d_views / elapsed_h, 3)
            d_score = round(d_views * 1.0 + d_scraps * 3.0 + d_cbs * 8.0 + d_apps * 15.0, 3)

        snap = {
            "ts": round(now_ts, 2),
            "at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "platform": platform,
            "post_id": str(post_id),
            "title": str(title)[:80],
            "slot": slot_key,
            "slot_label": slot_label,
            "style": style_key,
            "style_label": style_label,
            "preset_idx": preset_idx,
            "views": views,
            "applicants": applicants,
            "callbacks": callbacks,
            "scraps": scraps,
            "list_rank": list_rank,
            "elapsed_hours": round(elapsed_h, 3),
            "delta_views": d_views,
            "delta_score": d_score,
            "views_per_hour": vph,
        }
        self.data["last_snapshots"][snap_key] = snap
        self.data["history"].append(snap)
        # 7일 이상(최대 2,000건) 롤링 스냅샷 보관
        if len(self.data["history"]) > 2000:
            self.data["history"] = self.data["history"][-2000:]
        self.maybe_rebalance_weekly(now_ts=now_ts)
        self.save()
        return snap

    def maybe_rebalance_weekly(self, now_ts=None, force=False):
        """7일 롤링 윈도우 집계 + 주 1회(7일 간격) 가중치 리밸런싱 (하루 노이즈 차단)"""
        now_ts = float(now_ts if now_ts is not None else time.time())
        interval_sec = self.rebalance_interval_days * 86400.0
        window_sec = self.evaluation_window_days * 86400.0

        started_ts = float(self.data.get("started_at_ts") or now_ts)
        last_reb = float(self.data.get("last_rebalanced_ts") or 0.0)
        anchor_ts = last_reb if last_reb > 0 else started_ts

        if not force and (now_ts - anchor_ts) < interval_sec:
            return False

        cutoff_ts = now_ts - window_sec
        new_slots = {}
        new_styles = {}
        new_matrix = {}
        new_presets = {}

        for h in self.data.get("history", []):
            h_ts = float(h.get("ts") or 0.0)
            if h_ts < cutoff_ts:
                continue
            eh = float(h.get("elapsed_hours") or 0.0)
            if eh <= 0:
                continue
            dv = int(h.get("delta_views") or 0)
            ds = float(h.get("delta_score") or 0.0)
            vph = float(h.get("views_per_hour") or 0.0)
            sk = h.get("slot") or "offpeak"
            sl = h.get("slot_label") or sk
            stk = h.get("style") or "salary"
            stl = h.get("style_label") or stk

            self._bump_bucket(new_slots, sk, sl, dv, ds, eh, vph)
            self._bump_bucket(new_styles, stk, stl, dv, ds, eh, vph)
            self._bump_bucket(new_matrix, f"{sk}:{stk}", f"{sl}×{stl}", dv, ds, eh, vph)
            if h.get("preset_idx") is not None:
                pidx = int(h["preset_idx"])
                self._bump_bucket(new_presets, str(pidx), f"Case {pidx+1}", dv, ds, eh, vph)

        self.data["time_slots"] = new_slots
        self.data["styles"] = new_styles
        self.data["slot_style_matrix"] = new_matrix
        self.data["presets"] = new_presets
        self.data["last_rebalanced_ts"] = round(now_ts, 2)
        self.data["last_rebalanced_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return True

    def choose_next_preset_index(self, presets, last_idx, now_hour=None):
        """7일 주간 리밸런싱 완료 후 시간대×스타일 효율 가중치 우선 + 저클릭 자동 순환 교체"""
        n = len(presets)
        if n <= 1:
            return 0
        seq_next = (int(last_idx) + 1) % n
        if now_hour is None:
            now_hour = datetime.datetime.now().hour
        slot_key, _ = self.classify_time_slot(now_hour)

        # 최초 7일 수집 완료(첫 주간 리밸런싱) 전에는 모든 케이스를 균등 로테이션하여 표본 확보
        if float(self.data.get("last_rebalanced_ts") or 0.0) <= 0.0:
            return seq_next

        total_score = sum(float(v.get("total_delta_score", 0.0)) for v in self.data.get("styles", {}).values())
        if total_score <= 0:
            return seq_next

        # 4회 중 1회는 순차 탐색(저클릭/미측정 스타일도 지속 검증)
        total_samples = sum(int(v.get("samples", 0)) for v in self.data.get("styles", {}).values())
        if total_samples % 4 == 0:
            return seq_next

        scored = []
        for idx, p in enumerate(presets):
            if idx == last_idx and n > 1:
                continue
            style_key, _ = self.classify_preset_style(p)
            mat = self.data.get("slot_style_matrix", {}).get(f"{slot_key}:{style_key}", {})
            sty = self.data.get("styles", {}).get(style_key, {})
            pre = self.data.get("presets", {}).get(str(idx), {})
            eff = (
                float(mat.get("efficiency_score", 0.0)) * 0.50
                + float(sty.get("efficiency_score", 0.0)) * 0.30
                + float(pre.get("efficiency_score", 0.0)) * 0.20
            )
            scored.append((eff, idx))
        if not scored:
            return seq_next
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[0][1] if scored[0][0] > 0 else seq_next

    def get_summary_text(self):
        best_slot = max(
            self.data.get("time_slots", {}).values(),
            key=lambda x: x.get("efficiency_score", 0.0),
            default=None,
        )
        best_style = max(
            self.data.get("styles", {}).values(),
            key=lambda x: x.get("efficiency_score", 0.0),
            default=None,
        )
        reb = self.data.get("last_rebalanced_at") or f"{self.evaluation_window_days}일 수집중"
        s_txt = f"{best_slot['label']}({best_slot['avg_views_per_hour']}/h)" if best_slot else "7일수집중"
        st_txt = f"{best_style['label']}({best_style['efficiency_score']})" if best_style else "7일수집중"
        return f"7일학습[{reb}] 최적시간대={s_txt} · 최적스타일={st_txt} · 누적={len(self.data.get('history', []))}건"


class TelejobApp:
    # HASTE Monotone Dark Palette
    BG_MAIN = "#09090B"
    BG_CARD = "#121215"
    BG_INPUT = "#18181B"
    BORDER = "#27272A"
    FG_PRIMARY = "#FAFAFA"
    FG_SECONDARY = "#A1A1AA"
    FG_MUTED = "#71717A"
    ACCENT_WHITE = "#F4F4F5"
    ACCENT_GREEN = "#10B981"

    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry("1040x700")
        self.root.minsize(980, 660)
        self.root.configure(bg=self.BG_MAIN)

        self.cfg = load_config()
        if self.cfg.get("windows_startup", True):
            set_windows_startup(True)

        self.is_running = False
        self.is_working = False
        self.next_run_timestamp = None
        self.success_count = 0
        self.fail_count = 0
        self._row_urls = {}
        self._telemon_listings = []
        self._telemon_counts = {}
        self.growth_learner = RecruitingGrowthLearner()

        self._setup_styles()
        self._build_ui()
        self.log(f"SYSTEM READY  |  v{ENGINE_VERSION}  |  DIRECT ENGINE + ZERO-PATCH CAMPAIGN SYNC")

        threading.Thread(target=self._startup_sync_and_status, daemon=True).start()

        if self.cfg.get("auto_start", False):
            self.start_scheduler()
        else:
            self.status_dot.config(fg="#71717A")
            self.status_text.config(text="대기 중")
            self.toggle_btn.config(text="자동 시작")

        self._tick_timer()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Dark.Treeview",
            background=self.BG_CARD,
            foreground=self.FG_PRIMARY,
            fieldbackground=self.BG_CARD,
            borderwidth=0,
            rowheight=28,
            font=("맑은 고딕", 9)
        )
        style.configure(
            "Dark.Treeview.Heading",
            background="#18181B",
            foreground=self.FG_SECONDARY,
            borderwidth=0,
            relief="flat",
            font=("맑은 고딕", 9, "bold")
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", "#27272A")],
            foreground=[("selected", "#FFFFFF")]
        )
        style.map(
            "Dark.Treeview.Heading",
            background=[("active", "#27272A")]
        )

    def _card(self, parent, pady=(0, 8)):
        outer = tk.Frame(parent, bg=self.BORDER, padx=1, pady=1)
        outer.pack(fill="x", padx=16, pady=pady)
        inner = tk.Frame(outer, bg=self.BG_CARD, padx=14, pady=10)
        inner.pack(fill="both", expand=True)
        return inner

    def _btn(self, parent, text, command, primary=False, width=None, padx=10):
        bg = self.ACCENT_WHITE if primary else "#18181B"
        fg = "#09090B" if primary else self.FG_PRIMARY
        abg = "#D4D4D8" if primary else "#27272A"
        border_wrap = tk.Frame(parent, bg=self.BORDER if not primary else self.ACCENT_WHITE, padx=1, pady=1)
        btn = tk.Button(
            border_wrap, text=text, command=command,
            bg=bg, fg=fg, activebackground=abg, activeforeground=fg,
            font=("맑은 고딕", 9, "bold"), relief="flat", bd=0,
            padx=padx, pady=4, cursor="hand2", width=width
        )
        btn.pack(fill="both")
        return border_wrap, btn

    def _entry(self, parent, var, width=12, show=None):
        wrap = tk.Frame(parent, bg=self.BORDER, padx=1, pady=1)
        ent = tk.Entry(
            wrap, textvariable=var, width=width, show=show,
            bg=self.BG_INPUT, fg=self.FG_PRIMARY, insertbackground=self.FG_PRIMARY,
            relief="flat", bd=3, font=("맑은 고딕", 9)
        )
        ent.pack()
        return wrap

    def _build_ui(self):
        # 1. 상단 미니멀 헤더 + 우측 단색 액션바
        top = tk.Frame(self.root, bg=self.BG_MAIN, padx=16, pady=12)
        top.pack(fill="x")

        tk.Label(
            top, text="TELEJOB AUTO AD", font=("Segoe UI", 13, "bold"),
            fg=self.FG_PRIMARY, bg=self.BG_MAIN
        ).pack(side="left")

        tk.Label(
            top, text=f"v{ENGINE_VERSION}", font=("Segoe UI", 9),
            fg=self.FG_MUTED, bg=self.BG_MAIN
        ).pack(side="left", padx=(6, 18))

        self.status_dot = tk.Label(
            top, text="●", font=("Segoe UI", 10), fg=self.ACCENT_GREEN, bg=self.BG_MAIN
        )
        self.status_dot.pack(side="left")

        self.status_text = tk.Label(
            top, text="가동 중", font=("맑은 고딕", 9, "bold"),
            fg=self.FG_PRIMARY, bg=self.BG_MAIN
        )
        self.status_text.pack(side="left", padx=(4, 14))

        self.countdown_label = tk.Label(
            top, text="다음 실행  --:--", font=("맑은 고딕", 9),
            fg=self.FG_SECONDARY, bg=self.BG_MAIN
        )
        self.countdown_label.pack(side="left")

        self.stats_label = tk.Label(
            top, text="성공 0  ·  실패 0", font=("맑은 고딕", 9),
            fg=self.FG_MUTED, bg=self.BG_MAIN
        )
        self.stats_label.pack(side="left", padx=16)

        w_ota, _ = self._btn(top, "업데이트 확인", self.manual_ota_check)
        w_ota.pack(side="right", padx=(6, 0))

        w_site, _ = self._btn(top, "실제 등록 사이트 열기 ↗", self.open_public_board)
        w_site.pack(side="right")

        # 2. 설정 & 실행 컨트롤 통합 바
        ctrl = self._card(self.root)

        r1 = tk.Frame(ctrl, bg=self.BG_CARD)
        r1.pack(fill="x", pady=(0, 8))

        tk.Label(r1, text="계정", fg=self.FG_SECONDARY, bg=self.BG_CARD, font=("맑은 고딕", 9)).pack(side="left")
        self.id_var = tk.StringVar(value=self.cfg["user_id"])
        self._entry(r1, self.id_var, width=12).pack(side="left", padx=(6, 6))

        self.pw_var = tk.StringVar(value=self.cfg["user_pw"])
        self._entry(r1, self.pw_var, width=11, show="*").pack(side="left", padx=(0, 16))

        tk.Label(r1, text="주기(분)", fg=self.FG_SECONDARY, bg=self.BG_CARD, font=("맑은 고딕", 9)).pack(side="left")
        self.interval_var = tk.StringVar(value=str(self.cfg["interval_minutes"]))
        self._entry(r1, self.interval_var, width=5).pack(side="left", padx=(6, 16))

        tk.Label(r1, text="가동 시간", fg=self.FG_SECONDARY, bg=self.BG_CARD, font=("맑은 고딕", 9)).pack(side="left")
        self.start_h_var = tk.StringVar(value=str(self.cfg["start_hour"]))
        self._entry(r1, self.start_h_var, width=3).pack(side="left", padx=(6, 2))
        tk.Label(r1, text="~", fg=self.FG_MUTED, bg=self.BG_CARD).pack(side="left", padx=2)
        self.end_h_var = tk.StringVar(value=str(self.cfg["end_hour"]))
        self._entry(r1, self.end_h_var, width=3).pack(side="left", padx=2)
        tk.Label(r1, text="시", fg=self.FG_MUTED, bg=self.BG_CARD, font=("맑은 고딕", 9)).pack(side="left", padx=(2, 14))

        w_save, _ = self._btn(r1, "설정 저장", self.on_save_config)
        w_save.pack(side="right")

        tk.Frame(ctrl, bg=self.BORDER, height=1).pack(fill="x", pady=4)

        r2 = tk.Frame(ctrl, bg=self.BG_CARD)
        r2.pack(fill="x", pady=(4, 0))

        self.win_startup_var = tk.BooleanVar(value=is_windows_startup_enabled())
        tk.Checkbutton(
            r2, text="PC 부팅 자동실행",
            variable=self.win_startup_var, command=self.on_save_config,
            fg=self.FG_SECONDARY, bg=self.BG_CARD, selectcolor=self.BG_MAIN,
            activebackground=self.BG_CARD, activeforeground=self.FG_PRIMARY,
            font=("맑은 고딕", 9)
        ).pack(side="left")

        self.abc_rot_var = tk.BooleanVar(value=self.cfg.get("use_abc_rotation", True))
        tk.Checkbutton(
            r2, text="A·B·C 문구 로테이션",
            variable=self.abc_rot_var, command=self.on_save_config,
            fg=self.FG_SECONDARY, bg=self.BG_CARD, selectcolor=self.BG_MAIN,
            activebackground=self.BG_CARD, activeforeground=self.FG_PRIMARY,
            font=("맑은 고딕", 9)
        ).pack(side="left", padx=(10, 0))

        self.design_rot_var = tk.BooleanVar(value=self.cfg.get("use_design_rotation", True))
        tk.Checkbutton(
            r2, text="포스터 자동교체",
            variable=self.design_rot_var, command=self.on_save_config,
            fg=self.ACCENT_GREEN, bg=self.BG_CARD, selectcolor=self.BG_MAIN,
            activebackground=self.BG_CARD, activeforeground=self.FG_PRIMARY,
            font=("맑은 고딕", 9, "bold")
        ).pack(side="left", padx=(10, 0))

        self.campaign_sync_var = tk.BooleanVar(value=self.cfg.get("auto_campaign_sync", True))
        tk.Checkbutton(
            r2, text="무패치 원격동기화",
            variable=self.campaign_sync_var, command=self.on_save_config,
            fg=self.FG_SECONDARY, bg=self.BG_CARD, selectcolor=self.BG_MAIN,
            activebackground=self.BG_CARD, activeforeground=self.FG_PRIMARY,
            font=("맑은 고딕", 9)
        ).pack(side="left", padx=(10, 0))

        w_toggle, self.toggle_btn = self._btn(r2, "일시 정지", self.toggle_scheduler)
        w_toggle.pack(side="right", padx=(6, 0))

        w_run1, _ = self._btn(r2, "즉시 1회 실행", self.run_once_manual, primary=True)
        w_run1.pack(side="right", padx=(6, 0))

        w_run3, _ = self._btn(r2, "3건 일괄 갱신", self.run_all_three_now)
        w_run3.pack(side="right", padx=(6, 0))

        w_ref, _ = self._btn(r2, "새로고침", lambda: threading.Thread(target=self.fetch_current_status_only, daemon=True).start())
        w_ref.pack(side="right")

        # 3. A/B/C 로테이션 프리셋 + 포스터 카드
        preset_card = self._card(self.root)
        hdr_p = tk.Frame(preset_card, bg=self.BG_CARD)
        hdr_p.pack(fill="x", pady=(0, 6))
        tk.Label(
            hdr_p, text="ROTATION PRESETS & POSTER DESIGNS (1·2·3 CASE)", font=("Segoe UI", 8, "bold"),
            fg=self.FG_MUTED, bg=self.BG_CARD
        ).pack(side="left")
        tk.Label(
            hdr_p, text="부제목(14자) · 제목(27자) · 키워드(27자) · designs/ 포스터 파일", font=("맑은 고딕", 8),
            fg=self.FG_MUTED, bg=self.BG_CARD
        ).pack(side="right")

        self.preset_vars = []
        presets = self.cfg.get("presets", DEFAULT_PRESETS)
        for i in range(3):
            p = presets[i] if i < len(presets) else DEFAULT_PRESETS[i]
            prow = tk.Frame(preset_card, bg=self.BG_CARD)
            prow.pack(fill="x", pady=2)

            tk.Label(
                prow, text=f"{chr(65+i)}", fg=self.FG_PRIMARY, bg="#27272A",
                font=("Segoe UI", 9, "bold"), width=3, pady=2
            ).pack(side="left", padx=(0, 6))

            sub_v = tk.StringVar(value=p.get("subTitle", ""))
            self._entry(prow, sub_v, width=15).pack(side="left", padx=(0, 5))

            title_v = tk.StringVar(value=p.get("title", ""))
            self._entry(prow, title_v, width=34).pack(side="left", padx=(0, 5))

            kw_v = tk.StringVar(value=p.get("keyword", ""))
            self._entry(prow, kw_v, width=26).pack(side="left", padx=(0, 5))

            img_v = tk.StringVar(value=p.get("imageFile", ""))
            self._entry(prow, img_v, width=22).pack(side="left", padx=(0, 4))

            w_pick, _ = self._btn(prow, "선택", lambda var=img_v: self._pick_design_file(var), padx=6)
            w_pick.pack(side="left")

            self.preset_vars.append({
                "name": p.get("name", f"{chr(65+i)}안"),
                "subTitle": sub_v,
                "title": title_v,
                "keyword": kw_v,
                "imageFile": img_v,
            })

        # 4. 실시간 게재 공고 목록 카드 (텔레잡 · 보험영업잡 · 텔레몬 통합)
        board_card = self._card(self.root)
        hdr_b = tk.Frame(board_card, bg=self.BG_CARD)
        hdr_b.pack(fill="x", pady=(0, 6))
        tk.Label(
            hdr_b, text="ACTIVE LISTINGS (텔레잡 · 보험영업잡 · 텔레몬)", font=("Segoe UI", 8, "bold"),
            fg=self.FG_MUTED, bg=self.BG_CARD
        ).pack(side="left")

        w_tm, _ = self._btn(hdr_b, "텔레몬 공고등록", self.run_telemon_post_manual, padx=8)
        w_tm.pack(side="right", padx=(8, 0))

        tk.Label(
            hdr_b, text="🔗 열기 클릭 또는 항목 더블클릭 시 공고 바로 열기", font=("맑은 고딕", 8),
            fg=self.FG_MUTED, bg=self.BG_CARD
        ).pack(side="right")

        cols = ("rank", "wiSeq", "subTitle", "title", "link", "modDate")
        self.tree = ttk.Treeview(board_card, columns=cols, show="headings", height=5, style="Dark.Treeview")
        self.tree.heading("rank", text="순위")
        self.tree.heading("wiSeq", text="공고번호")
        self.tree.heading("subTitle", text="부제목")
        self.tree.heading("title", text="위촉공고 제목")
        self.tree.heading("link", text="링크")
        self.tree.heading("modDate", text="최근 등록일시")

        self.tree.column("rank", width=50, anchor="center")
        self.tree.column("wiSeq", width=85, anchor="center")
        self.tree.column("subTitle", width=135, anchor="center")
        self.tree.column("title", width=405, anchor="w")
        self.tree.column("link", width=95, anchor="center")
        self.tree.column("modDate", width=165, anchor="center")
        self.tree.pack(fill="x")
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)
        self.tree.bind("<Motion>", self.on_tree_motion)

        # 5. 하단 미니멀 콘솔 로그
        log_outer = tk.Frame(self.root, bg=self.BORDER, padx=1, pady=1)
        log_outer.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        log_inner = tk.Frame(log_outer, bg=self.BG_CARD, padx=12, pady=8)
        log_inner.pack(fill="both", expand=True)

        hdr_l = tk.Frame(log_inner, bg=self.BG_CARD)
        hdr_l.pack(fill="x", pady=(0, 4))
        tk.Label(
            hdr_l, text="SYSTEM LOG", font=("Segoe UI", 8, "bold"),
            fg=self.FG_MUTED, bg=self.BG_CARD
        ).pack(side="left")

        self.log_box = tk.Text(
            log_inner, bg="#09090B", fg="#A1A1AA", font=("Consolas", 9),
            insertbackground=self.FG_PRIMARY, relief="flat", bd=6, wrap="word"
        )
        self.log_box.pack(fill="both", expand=True)

    def _pick_design_file(self, target_var):
        if filedialog is not None:
            paths = filedialog.askopenfilenames(
                title="포스터 이미지 선택 (복수 선택 가능 · 1~5장)",
                initialdir=DESIGN_DIR,
                filetypes=[("이미지 파일", "*.jpg *.jpeg *.png *.gif *.bmp"), ("모든 파일", "*.*")]
            )
        else:
            # 구버전 EXE(_internal에 tkinter.filedialog 미포함) 호환용 Windows OpenFileDialog 폴백
            try:
                ps_cmd = (
                    "Add-Type -AssemblyName System.Windows.Forms; "
                    "$d = New-Object System.Windows.Forms.OpenFileDialog; "
                    "$d.Multiselect = $true; "
                    f"$d.InitialDirectory = '{DESIGN_DIR.replace(chr(39), chr(39)*2)}'; "
                    "$d.Filter = 'Image Files|*.jpg;*.jpeg;*.png;*.gif;*.bmp|All Files|*.*'; "
                    "if ($d.ShowDialog() -eq 'OK') { $d.FileNames -join \"`n\" }"
                )
                out = subprocess.check_output(
                    ["powershell", "-NoProfile", "-STA", "-Command", ps_cmd],
                    text=True, encoding="utf-8", errors="ignore"
                ).strip()
                paths = [line.strip() for line in out.splitlines() if line.strip()]
            except Exception as e:
                messagebox.showinfo("안내", f"designs 폴더에 이미지를 넣고 파일명을 직접 입력해 주세요.\n({e})")
                return
        if not paths:
            return
        names = []
        for path in paths:
            fname = os.path.basename(path)
            dest = os.path.join(DESIGN_DIR, fname)
            if os.path.abspath(path) != os.path.abspath(dest):
                try:
                    with open(path, "rb") as sf, open(dest, "wb") as df:
                        df.write(sf.read())
                except Exception as e:
                    self.log(f"이미지 복사 실패({fname}): {e}")
                    continue
            names.append(fname)
        if names:
            target_var.set(",".join(names))
            self.on_save_config()

    def open_public_board(self):
        self.log(f"웹 브라우저 열기 -> {TELEJOB_PUBLIC_LIST_URL}")
        webbrowser.open(TELEJOB_PUBLIC_LIST_URL)

    def _open_tree_row_link(self, item_id):
        custom_url = self._row_urls.get(item_id)
        vals = self.tree.item(item_id, "values")
        label = vals[1] if (vals and len(vals) >= 2) else item_id
        if custom_url:
            self.log(f"공고 상세페이지 열기 ({label}) -> {custom_url}")
            webbrowser.open(custom_url)
            return
        if vals and len(vals) >= 2:
            wi_seq = vals[1]
            url = f"{TELEJOB_POST_VIEW_URL}{wi_seq}"
            self.log(f"공고 상세페이지 열기 (#{wi_seq}) -> {url}")
            webbrowser.open(url)

    def on_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        col = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if region == "cell" and col == "#5" and row_id:
            self._open_tree_row_link(row_id)

    def on_tree_motion(self, event):
        region = self.tree.identify("region", event.x, event.y)
        col = self.tree.identify_column(event.x)
        self.tree.configure(cursor="hand2" if (region == "cell" and col == "#5") else "")

    def on_tree_double_click(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        self._open_tree_row_link(selected[0])

    def log(self, msg):
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        full_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ui_line = f"[{now_str}]  {msg}\n"
        file_line = f"[{full_str}] {msg}\n"

        log_file = os.path.join(LOG_DIR, f"telejob_{datetime.datetime.now().strftime('%Y-%m-%d')}.log")
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(file_line)
        except Exception:
            pass

        def _append():
            lines = int(self.log_box.index("end-1c").split(".")[0])
            if lines > 400:
                self.log_box.delete("1.0", "80.0")
            self.log_box.insert("end", ui_line)
            self.log_box.see("end")

        self.root.after(0, _append)

    def manual_ota_check(self):
        def _worker():
            self.log("원격 공고물 및 버전 업데이트 확인 중...")
            c_changed, c_msg = sync_remote_campaigns_manifest(self.cfg)
            if c_changed:
                self._refresh_preset_inputs_from_cfg()
                self.log(c_msg)
            else:
                self.log(f"공고물 상태: {c_msg}")

            updated, ver, notes = check_and_download_ota()
            if updated:
                self.log(f"신규 버전(v{ver}) 적용 완료 ({notes}) -> 재시작합니다.")
                time.sleep(1)
                self._restart_self()
            else:
                self.log(f"현재 최신 버전(v{ENGINE_VERSION})입니다. ({notes})")

        threading.Thread(target=_worker, daemon=True).start()

    def _restart_self(self):
        def _do():
            global _mutex_handle
            if _mutex_handle:
                ctypes.windll.kernel32.CloseHandle(_mutex_handle)
                _mutex_handle = None
            self.root.destroy()
            subprocess.Popen([sys.executable] + sys.argv + ["--restart"], cwd=BASE_DIR)
            os._exit(0)
        self.root.after(0, _do)

    def on_save_config(self):
        try:
            interval = max(1, int(self.interval_var.get().strip()))
            sh = max(0, min(23, int(self.start_h_var.get().strip())))
            eh = max(1, min(24, int(self.end_h_var.get().strip())))
        except ValueError:
            messagebox.showwarning("입력 확인", "주기와 시간은 숫자로 입력해 주세요.")
            return

        self.cfg["user_id"] = self.id_var.get().strip()
        self.cfg["user_pw"] = self.pw_var.get().strip()
        self.cfg["interval_minutes"] = interval
        self.cfg["start_hour"] = sh
        self.cfg["end_hour"] = eh
        self.cfg["use_abc_rotation"] = bool(self.abc_rot_var.get())
        self.cfg["use_design_rotation"] = bool(self.design_rot_var.get())
        self.cfg["auto_campaign_sync"] = bool(self.campaign_sync_var.get())
        self.cfg["windows_startup"] = bool(self.win_startup_var.get())
        set_windows_startup(self.cfg["windows_startup"])

        new_presets = []
        for i, pv in enumerate(self.preset_vars):
            img_raw = pv["imageFile"].get().strip()
            img_list = [x.strip() for x in img_raw.split(",") if x.strip()]
            new_presets.append({
                "name": pv.get("name", f"{chr(65+i)}안"),
                "subTitle": pv["subTitle"].get().strip()[:14],
                "title": pv["title"].get().strip()[:27],
                "keyword": pv["keyword"].get().strip()[:27],
                "imageFile": ",".join(img_list),
                "imageFiles": img_list,
            })
        existing_extra = self.cfg.get("presets", [])[len(new_presets):]
        self.cfg["presets"] = new_presets + existing_extra

        save_config(self.cfg)
        self.log(
            f"설정 저장 완료 (주기 {interval}분 · 문구로테이션 {'ON' if self.cfg['use_abc_rotation'] else 'OFF'} · 포스터교체 {'ON' if self.cfg['use_design_rotation'] else 'OFF'})"
        )

    def update_table(self, posts, telemon_posts=None):
        if telemon_posts is not None:
            self._telemon_listings = list(telemon_posts)

        def _update():
            self._row_urls.clear()
            for item in self.tree.get_children():
                self.tree.delete(item)
            for idx, p in enumerate(posts, 1):
                iid = self.tree.insert("", "end", values=(
                    f"#{idx}", p["wiSeq"], p["subTitle"], p["title"], "🔗 열기 ↗", p["modDate"]
                ))
                self._row_urls[iid] = f"{TELEJOB_POST_VIEW_URL}{p['wiSeq']}"

            if self.cfg.get("bohumjob_enabled", True):
                wr_id = str(self.cfg.get("bohumjob_wr_id") or BOHUMJOB_POST_WR_ID).strip()
                last_slots = self.cfg.get("bohumjob_last_slots", [])
                b_date = last_slots[-1] if last_slots else "09·15시 자동"
                b_iid = self.tree.insert("", "end", values=(
                    "보험", f"#{wr_id}", "보험영업잡", f"보험영업잡 (#{wr_id}) · 무도배 접속일 자동갱신", "🔗 열기 ↗", b_date
                ))
                self._row_urls[b_iid] = f"{BOHUMJOB_BOARD_URL}&wr_id={wr_id}"

            if self.cfg.get("telemon_enabled", True):
                if self._telemon_listings:
                    for tp in self._telemon_listings:
                        t_iid = self.tree.insert("", "end", values=(
                            "텔레몬", f"TM-{tp['seq']}", tp.get("subtitle", "진행중"),
                            tp.get("title", f"텔레몬 공고 #{tp['seq']}"), "🔗 열기 ↗",
                            tp.get("modDate") or "진행중"
                        ))
                        self._row_urls[t_iid] = tp.get("url") or TELEMON_EMPLOYMENT_URL
                else:
                    t_slots = self.cfg.get("telemon_last_slots", [])
                    t_date = t_slots[-1] if t_slots else "승인완료·대기"
                    t_iid = self.tree.insert("", "end", values=(
                        "텔레몬", "기업승인", "헤이스트에이아이",
                        "텔레몬(telemon.co.kr) 기업회원 승인완료 · 공고 등록/관리", "🔗 열기 ↗", t_date
                    ))
                    self._row_urls[t_iid] = TELEMON_EMPLOYMENT_URL
        self.root.after(0, _update)

    def _refresh_preset_inputs_from_cfg(self):
        def _apply():
            presets = self.cfg.get("presets", DEFAULT_PRESETS)
            for i, pv in enumerate(self.preset_vars):
                if i < len(presets):
                    p = presets[i]
                    pv["name"] = p.get("name", f"{chr(65+i)}안")
                    pv["subTitle"].set(p.get("subTitle", ""))
                    pv["title"].set(p.get("title", ""))
                    pv["keyword"].set(p.get("keyword", ""))
                    pv["imageFile"].set(p.get("imageFile", ""))
        self.root.after(0, _apply)

    def _startup_sync_and_status(self):
        if self.cfg.get("auto_campaign_sync", True) or ("--restart" in sys.argv):
            changed, msg = sync_remote_campaigns_manifest(self.cfg)
            if changed:
                self._refresh_preset_inputs_from_cfg()
                self.log(msg)
        self.fetch_current_status_only()

    def fetch_current_status_only(self):
        client = TelejobClient()
        try:
            client.login(self.id_var.get().strip(), self.pw_var.get().strip())
            active = client.get_active_posts()
            for p in active:
                self.growth_learner.record_snapshot("telejob", p["wiSeq"], p, title=p.get("title", ""))

            bj_rank_txt = "#2128"
            if self.cfg.get("bohumjob_enabled", True):
                bid, bpw = load_bohumjob_credentials(self.cfg)
                if bid and bpw:
                    b_client = BohumjobClient()
                    try:
                        b_client.refresh_activity_login(bid, bpw)
                        wr_id = str(self.cfg.get("bohumjob_wr_id") or BOHUMJOB_POST_WR_ID).strip()
                        bm = b_client.get_post_metrics(wr_id)
                        self.growth_learner.record_snapshot("bohumjob", wr_id, bm, title="보험영업잡 라이나원직영")
                        if bm.get("list_rank", -1) > 0:
                            bj_rank_txt = f"#{wr_id}(1p {bm['list_rank']}위)"
                    except Exception:
                        pass
                    finally:
                        b_client.close()

            tm_posts = None
            tm_views_sum = 0
            if self.cfg.get("telemon_enabled", True):
                tid, tpw = load_telemon_credentials(self.cfg)
                if tid and tpw:
                    t_client = TelemonClient()
                    try:
                        t_client.login(tid, tpw)
                        tm_posts, tm_counts = t_client.get_listings()
                        self._telemon_counts = tm_counts
                        for tp in tm_posts:
                            try:
                                pm = t_client.get_post_metrics(tp["seq"])
                                tp["views"] = pm.get("views", 0)
                                if pm.get("title"):
                                    tp["title"] = pm["title"]
                                tm_views_sum += int(tp["views"])
                                self.growth_learner.record_snapshot("telemon", tp["seq"], tp, title=tp["title"])
                            except Exception:
                                pass
                    except Exception as te:
                        self.log(f"[텔레몬] 현황 조회 스킵: {te}")
                    finally:
                        t_client.close()
            self.update_table(active, telemon_posts=tm_posts)
            seqs_str = " / ".join(f"#{p['wiSeq']} ({p['subTitle']})" for p in active) if active else "없음"
            tm_cnt = len(tm_posts) if tm_posts is not None else len(self._telemon_listings)
            self.log(
                f"게재 현황 동기화 완료: 텔레잡 [{seqs_str}] · 보험영업잡 {bj_rank_txt} · "
                f"텔레몬 {tm_cnt}건(조회 {tm_views_sum}) | {self.growth_learner.get_summary_text()}"
            )
        except Exception as e:
            self.log(f"조회 오류: {e}")
        finally:
            client.close()
            gc.collect()

    def start_scheduler(self):
        self.is_running = True
        self.cfg["auto_start"] = True
        save_config(self.cfg)
        self.toggle_btn.config(text="일시 정지")
        self.status_dot.config(fg=self.ACCENT_GREEN)
        self.status_text.config(text="가동 중")
        interval_sec = max(1, int(self.cfg.get("interval_minutes", 60))) * 60
        self.next_run_timestamp = time.time() + interval_sec

    def stop_scheduler(self):
        self.is_running = False
        self.cfg["auto_start"] = False
        save_config(self.cfg)
        self.next_run_timestamp = None
        self.toggle_btn.config(text="자동 시작")
        self.status_dot.config(fg="#71717A")
        self.status_text.config(text="일시 정지")
        self.countdown_label.config(text="다음 실행  정지됨")
        self.log("스케줄러 일시 정지됨")

    def toggle_scheduler(self):
        if self.is_running:
            self.stop_scheduler()
        else:
            self.on_save_config()
            self.start_scheduler()
            self.log(f"스케줄러 재가동 (주기 {self.cfg.get('interval_minutes', 60)}분)")

    def run_once_manual(self):
        if self.is_working:
            self.log("작업이 이미 진행 중입니다.")
            return
        self.on_save_config()
        if self.is_running:
            interval_sec = max(1, int(self.cfg.get("interval_minutes", 60))) * 60
            self.next_run_timestamp = time.time() + interval_sec
        threading.Thread(target=self.execute_cycle, args=(True,), daemon=True).start()

    def run_all_three_now(self):
        if self.is_working:
            self.log("작업이 이미 진행 중입니다.")
            return
        self.on_save_config()
        if self.is_running:
            interval_sec = max(1, int(self.cfg.get("interval_minutes", 60))) * 60
            self.next_run_timestamp = time.time() + interval_sec

        def _batch():
            self.log("3건 일괄 갱신 시작 (A · B · C 문구 + 포스터 연속 적용)")
            for step_i in range(3):
                self.execute_cycle(is_manual=True)
                if step_i < 2:
                    time.sleep(1.2)
            self.log("3건 일괄 갱신 완료")

        threading.Thread(target=_batch, daemon=True).start()

    def execute_cycle(self, is_manual=False):
        if self.is_working:
            return
        self.is_working = True
        self.root.after(0, lambda: self.status_text.config(text="실행 중..."))

        if self.cfg.get("auto_ota_update", True):
            updated, ver, notes = check_and_download_ota()
            if updated:
                self.log(f"원격 업데이트(v{ver}) 적용 -> 재시작")
                time.sleep(1.0)
                self._restart_self()
                return

        if self.cfg.get("auto_campaign_sync", True):
            c_changed, c_msg = sync_remote_campaigns_manifest(self.cfg)
            if c_changed:
                self._refresh_preset_inputs_from_cfg()
                self.log(c_msg)

        client = TelejobClient()
        try:
            now_hour = datetime.datetime.now().hour
            sh = int(self.cfg.get("start_hour", 4))
            eh = int(self.cfg.get("end_hour", 24))

            if not is_manual and not (sh <= now_hour < eh):
                self.log(f"비작업 시간대({now_hour}시) 대기")
                return

            client.login(self.cfg["user_id"], self.cfg["user_pw"])
            active_before = client.get_active_posts()
            stored_before = client.get_stored_posts()

            if not active_before and not stored_before:
                raise RuntimeError("등록된 원본 공고가 없습니다.")

            presets = self.cfg.get("presets", DEFAULT_PRESETS)
            last_idx = int(self.cfg.get("last_preset_index", -1))
            if self.cfg.get("use_self_learning", True):
                next_idx = self.growth_learner.choose_next_preset_index(presets, last_idx, now_hour)
            else:
                next_idx = (last_idx + 1) % len(presets)
            chosen_preset = presets[next_idx] if self.cfg.get("use_abc_rotation", True) else None

            image_paths = []
            if self.cfg.get("use_design_rotation", True):
                image_paths = resolve_design_paths(presets[next_idx])
                if (presets[next_idx].get("imageFiles") or presets[next_idx].get("imageFile")) and not image_paths:
                    self.log(f"[주의] 포스터 파일 미발견({presets[next_idx].get('imageFile', '')}) -> 원본 본문 유지")

            tag_name = "기본"
            if chosen_preset or image_paths:
                img_tag = f" + 포스터({len(image_paths)}장)" if image_paths else ""
                tag_name = f"Case {next_idx+1}({presets[next_idx]['subTitle']}){img_tag}"

            if len(active_before) >= 3:
                # 무삭제 제자리 끌어올리기(WI_MDATE 갱신): 공고번호 유지 · 유령/비활성 공고 0건 원천 차단
                target_seq = active_before[-1]["wiSeq"]
                client.update_post_preset_and_design(target_seq, preset=chosen_preset, image_paths=image_paths or None)
                if chosen_preset or image_paths:
                    self.cfg["last_preset_index"] = next_idx
                    save_config(self.cfg)
                active_after = client.get_active_posts()
                for ap in active_after:
                    self.growth_learner.record_snapshot("telejob", ap["wiSeq"], ap, title=ap.get("title", ""), preset_idx=next_idx if ap["wiSeq"] == target_seq else None)
                self.update_table(active_after)
                self.success_count += 1
                self.log(f"무삭제 1위 끌어올리기 완료  |  #{target_seq} [{tag_name}] (삭제 0건 · 유령공고 0건)")
            else:
                # 활성 공고 3개 미만일 때만 신규 복제 보충
                source_seq = active_before[0]["wiSeq"] if active_before else stored_before[0]["wiSeq"]
                client.copy_post(source_seq)
                stored_after_copy = client.get_stored_posts()
                if not stored_after_copy:
                    raise RuntimeError("복제 공고 조회 실패")
                new_seq = stored_after_copy[0]["wiSeq"]
                if chosen_preset or image_paths:
                    client.update_post_preset_and_design(new_seq, preset=chosen_preset, image_paths=image_paths or None)
                    self.cfg["last_preset_index"] = next_idx
                    save_config(self.cfg)
                client.open_post(new_seq)
                active_after = client.get_active_posts()
                for ap in active_after:
                    self.growth_learner.record_snapshot("telejob", ap["wiSeq"], ap, title=ap.get("title", ""), preset_idx=next_idx if ap["wiSeq"] == new_seq else None)
                self.update_table(active_after)
                self.success_count += 1
                self.log(f"보충 게재 완료  |  복제 #{source_seq} -> 신규 #{new_seq} [{tag_name}] 게재")

            self._maybe_run_bohumjob_refresh(is_manual=is_manual)
            self._maybe_run_telemon_sync(
                is_manual=is_manual,
                preset=chosen_preset or presets[next_idx],
                image_paths=image_paths,
            )

        except Exception as e:
            self.fail_count += 1
            self.log(f"오류 발생: {e}")
        finally:
            client.close()
            del client
            gc.collect()
            self.is_working = False
            self.root.after(0, self._update_header_labels)

    def _maybe_run_bohumjob_refresh(self, is_manual=False):
        if not self.cfg.get("bohumjob_enabled", True):
            return
        bid, bpw = load_bohumjob_credentials(self.cfg)
        if not bid or not bpw:
            return
        now = datetime.datetime.now()
        today = now.strftime("%Y-%m-%d")
        target_hours = self.cfg.get("bohumjob_hours", [9, 15])
        slot_key = None
        for h in target_hours:
            try:
                hi = int(h)
                if hi <= now.hour < hi + 3:
                    slot_key = f"{today}-{hi:02d}"
                    break
            except Exception:
                pass
        done_slots = list(self.cfg.get("bohumjob_last_slots", []))
        if not is_manual:
            if not slot_key or slot_key in done_slots:
                return
        b_client = BohumjobClient()
        try:
            b_client.refresh_activity_login(bid, bpw)
            wr_id = str(self.cfg.get("bohumjob_wr_id") or BOHUMJOB_POST_WR_ID).strip()
            if is_manual:
                try:
                    b_client.update_post_content(wr_id)
                    self.log(f"보험영업잡 #{wr_id} 27년 1월 프로모션 공고 본문·제목 자동 갱신 완료")
                except Exception as ue:
                    self.log(f"[보험영업잡] 본문 자동 수정 스킵: {ue}")
            bm = b_client.get_post_metrics(wr_id)
            self.growth_learner.record_snapshot("bohumjob", wr_id, bm, title="보험영업잡 라이나원직영")
            if slot_key and slot_key not in done_slots:
                done_slots.append(slot_key)
                self.cfg["bohumjob_last_slots"] = done_slots[-14:]
                save_config(self.cfg)
            label = slot_key if slot_key else f"{today}-manual"
            rank_info = f"1p {bm['list_rank']}위/{bm['total_rows']}" if bm.get("list_rank", -1) > 0 else "상단 유지"
            self.log(f"보험영업잡 접속일 갱신 완료 ({label} · {rank_info})")
        except Exception as be:
            self.log(f"[보험영업잡] 접속일 갱신 실패: {be}")
        finally:
            b_client.close()

    def _maybe_run_telemon_sync(self, is_manual=False, preset=None, image_paths=None, force_post=False):
        if not self.cfg.get("telemon_enabled", True) and not force_post:
            return
        tid, tpw = load_telemon_credentials(self.cfg)
        if not tid or not tpw:
            if force_post:
                self.log("[텔레몬] 계정이 설정되지 않았습니다 (recruiting_accounts.local.json 확인).")
            return

        now = datetime.datetime.now()
        today = now.strftime("%Y-%m-%d")
        target_hours = self.cfg.get("telemon_hours", [9, 15])
        slot_key = None
        for h in target_hours:
            try:
                hi = int(h)
                if hi <= now.hour < hi + 3:
                    slot_key = f"{today}-{hi:02d}"
                    break
            except Exception:
                pass
        done_slots = list(self.cfg.get("telemon_last_slots", []))
        if not is_manual and not force_post:
            if not slot_key or slot_key in done_slots:
                return

        t_client = TelemonClient()
        try:
            t_client.login(tid, tpw)
            listings, counts = t_client.get_listings()
            self._telemon_listings = listings
            self._telemon_counts = counts
            tm_views_sum = 0
            for tp in listings:
                try:
                    pm = t_client.get_post_metrics(tp["seq"])
                    tp["views"] = pm.get("views", 0)
                    if pm.get("title"):
                        tp["title"] = pm["title"]
                    tm_views_sum += int(tp["views"])
                    self.growth_learner.record_snapshot("telemon", tp["seq"], tp, title=tp["title"])
                except Exception:
                    pass

            should_post = force_post or (
                self.cfg.get("telemon_auto_post_if_empty", True)
                and counts.get("progress", 0) == 0
                and counts.get("wait", 0) == 0
            )
            should_refresh = (
                not should_post
                and bool(listings)
                and counts.get("progress", 0) > 0
                and self.cfg.get("telemon_auto_refresh_enabled", True)
                and (is_manual or (bool(slot_key) and (slot_key not in done_slots)))
            )
            if should_post or should_refresh:
                presets = self.cfg.get("presets", DEFAULT_PRESETS)
                use_preset = preset or (presets[0] if presets else DEFAULT_PRESETS[0])
                use_imgs = image_paths if image_paths is not None else resolve_design_paths(use_preset)
                uploaded_urls = []
                for img_p in use_imgs:
                    uploaded_urls.append(t_client.upload_editor_image(img_p))
                target_seq = listings[0]["seq"] if should_refresh else None
                payload = t_client.build_posting_payload(
                    use_preset, uploaded_urls=uploaded_urls, action_type="register", employment_seq=target_seq
                )
                res = t_client.submit_job_posting(payload)
                listings, counts = t_client.get_listings()
                self._telemon_listings = listings
                self._telemon_counts = counts
                act_lbl = f"제자리 갱신(#{target_seq})" if should_refresh else "신규 보충 등록"
                self.log(f"텔레몬 공고 {act_lbl} 완료 (진행중 {counts.get('progress', 0)} · 대기 {counts.get('wait', 0)} · 조회 {tm_views_sum} · {res.get('message', 'OK')})")
            else:
                label = slot_key if slot_key else f"{today}-manual"
                self.log(f"텔레몬 세션·지표 동기화 완료 ({label} · 진행중 {counts.get('progress', 0)} · 조회 {tm_views_sum})")

            if slot_key and slot_key not in done_slots:
                done_slots.append(slot_key)
                self.cfg["telemon_last_slots"] = done_slots[-14:]
                save_config(self.cfg)
        except Exception as te:
            self.log(f"[텔레몬] 동기화/등록 실패: {te}")
        finally:
            t_client.close()

    def run_telemon_post_manual(self):
        if self.is_working:
            self.log("작업이 이미 진행 중입니다.")
            return
        self.on_save_config()

        def _worker():
            self.is_working = True
            self.root.after(0, lambda: self.status_text.config(text="텔레몬 등록 중..."))
            try:
                presets = self.cfg.get("presets", DEFAULT_PRESETS)
                idx = max(0, int(self.cfg.get("last_preset_index", 0))) % len(presets)
                chosen = presets[idx]
                imgs = resolve_design_paths(chosen)
                self._maybe_run_telemon_sync(is_manual=True, preset=chosen, image_paths=imgs, force_post=True)
                self.fetch_current_status_only()
            finally:
                self.is_working = False
                self.root.after(0, self._update_header_labels)

        threading.Thread(target=_worker, daemon=True).start()

    def _update_header_labels(self):
        if self.is_running:
            self.status_dot.config(fg=self.ACCENT_GREEN)
            self.status_text.config(text="가동 중")
        else:
            self.status_dot.config(fg="#71717A")
            self.status_text.config(text="일시 정지")
        self.stats_label.config(text=f"성공 {self.success_count}  ·  실패 {self.fail_count}")

    def _tick_timer(self):
        if self.is_running and self.next_run_timestamp is not None:
            rem = int(self.next_run_timestamp - time.time())
            if rem <= 0:
                interval_sec = max(1, int(self.cfg.get("interval_minutes", 60))) * 60
                self.next_run_timestamp = time.time() + interval_sec
                if not self.is_working:
                    threading.Thread(target=self.execute_cycle, args=(False,), daemon=True).start()
            else:
                mins, secs = divmod(rem, 60)
                hrs, mins = divmod(mins, 60)
                if hrs > 0:
                    self.countdown_label.config(text=f"다음 실행  {hrs:02d}:{mins:02d}:{secs:02d}")
                else:
                    self.countdown_label.config(text=f"다음 실행  {mins:02d}분 {secs:02d}초")
        self.root.after(1000, self._tick_timer)


def main():
    acquire_single_instance_lock()
    root = tk.Tk()
    app = TelejobApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
