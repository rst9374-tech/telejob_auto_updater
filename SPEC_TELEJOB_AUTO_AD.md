# SPEC_TELEJOB_AUTO_AD — 텔레잡 자동 공고 · 프로모션 운영 표준 스펙

> **관리 부서**: 텔레잡 공고 전담팀장 (HASTE 본사 업무와 물리 격리)  
> **로컬 경로**: `C:\Users\김성규\Desktop\HASTE-DATA\05_텔레잡\`  
> **원격 OTA 저장소**: `https://github.com/rst9374-tech/telejob_auto_updater` (`main`)  
> **최종 갱신**: 2026-12-17 (`v3.6.11` · `2027-01-v8-3emerald-unified-v3611` · `#103339` 합격 기준 에메랄드 3톤·`NotoSansKR-VF 900`·`18px` 라운드 통일 · 여성 모델 `p0` 무잘림)

---

## 1. 시스템 아키텍처 & 원격 OTA 연동 구조

1. **다른 PC 설치 앱 (`TelejobAutoAd.exe` / `telejob_engine.py`)**:
   - `[업데이트 확인]` 클릭 시 GitHub Raw(`https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/`)에서 아래 4종을 자동 동기화한다:
     - `version.json` (엔진 버전 비교)
     - `telejob_engine.py` (신규 버전 감지 시 자동 교체 후 `--restart` 재시작)
     - `campaigns_manifest.json` (9-Case 문구·이미지 목록·SHA-256)
     - `designs/case*.jpg` (SHA-256 불일치 파일만 자동 다운로드)
   - `v3.6.4`부터 `[업데이트 확인]` 클릭 시 `auto_campaign_sync` 체크 여부와 무관하게 **공고물(`campaigns_manifest.json` + 포스터)과 엔진 버전을 항상 동시 동기화**하며, OTA 재시작(`--restart`) 직후에도 공고물 동기화를 1회 강제 실행해 로컬 `config.json`의 구 프리셋(제목·부제목·키워드·이미지)을 자동 덮어쓴다.
2. **플랫폼별 자동/수동 반영 범위**:
   - **텔레잡 (`telejob.co.kr`)**: `TelejobClient`가 SmartEditor2 이미지 업로드 + 제목·부제목·키워드·포스터 6장 자동 교체 (`#103339`, `#103340`, `#103341`) · 주소/근무시간(`협의가능`)/담당자(`위촉담당자`) 심의 규격 강제 유지
   - **텔레몬 (`telemon.co.kr`)**: `TelemonClient`가 이미지 업로드 및 공고 갱신 (`#20003`)
   - **보험영업잡 (`xn--2e0ba040jyhkvxcq4z.com`, `#2128`)**: `BohumjobClient`가 활동 로그인 갱신·순위 계측 및 `update_post_content`를 통한 본문·제목 자동 갱신 수행 (`월 150만 원 보장수당 (일정 조건 충족 시)` 포함)

---

## 2. ⛔ [필수 최종 확인 게이트 — 4단계 영구 의무화 (Mandatory Final Verification Gate)]

> **대표님 영구 엄명 (2026-12-10)**: *"텔레잡은 링크 다 들어가서 잘 수정됐나 확인하고 시안도 잘 맞게 수정되어 있나 확인해. 텔레잡 스펙에도 최종 확인하라고 박아라."*
>
> 모든 월간 프로모션·공고물·엔진 업데이트 작업 시, 아래 **4단계 최종 확인 게이트**를 100% 실측 통과하지 않고 완료 보고하는 행위를 **영구 금지**한다.

### Gate 1. 포스터 시안 전량 육안 검수 (`read_file`)
- 수정된 모든 포스터(`designs/case*.jpg`, 896×1200 JPEG)를 `read_file`로 직접 육안 확인한다.
- **차단 기준**:
  - 한글 오탈자·글자 깨짐 **0건** (하단 법적 고지 소형 폰트 포함)
  - 내부 대외비 워터마크(`ONE-IMC 센터 ... 대외비`), 수기 메모, 과도한 세부 산식·환수 세칙 노출 **0건**
  - 구버전 월/수치(예: 지난 달 프로모션 수치·공고번호) 잔존 **0건**
  - 법적 필수 고지(`실제 소득은 실적에 따라 달라질 수 있습니다` / `보험설계사 위촉 모집이며, 근로자 채용 공고가 아닙니다`) 누락 **0건**

### Gate 2. A/B/C 및 9-Case 텍스트 글자수·수치 전수 검수
- `campaigns_manifest.json`, `config.json`, `telejob_engine.py`(`DEFAULT_PRESETS`)의 모든 케이스(1~9안)에 대해:
  - **부제목(`subTitle`)**: **14자 이내**
  - **채용공고 제목(`title`)**: **27자 이내**
  - **키워드(`keyword`)**: **27자 이내**
  - 구버전 수치/월 잔존 **0건** 및 3개 파일 1:1 정합 일치 확인

### Gate 3. 원격 GitHub Raw CDN 5분 캐시 해제 실측 확인
- `git push` 후 반드시 `https://raw.githubusercontent.com/rst9374-tech/telejob_auto_updater/main/version.json?t=...` 및 `campaigns_manifest.json?t=...`를 실제 HTTP 요청으로 조회한다.
- GitHub Fastly CDN의 `Cache-Control: max-age=300` (5분 캐시)이 해제되어 **`LIVE_RAW_VERSION`과 `LIVE_RAW_MANIFEST`가 신규 버전으로 응답**하는 것을 실측 확인한 뒤에만 다른 PC `[업데이트 확인]` 안내를 진행한다.

### Gate 4. 실제 라이브 공고 URL 직접 접속 최종 확인 (제목·부제목·포스터 6장 전량)
- 업데이트 반영 후 반드시 아래 **실제 라이브 공고 URL**에 직접 HTTP/브라우저 조회로 접속해 확인한다:
  1. 텔레잡 `#1` (`https://www.telejob.co.kr/pages/wa/view?wiSeq=103339`)
  2. 텔레잡 `#2` (`https://www.telejob.co.kr/pages/wa/view?wiSeq=103340`)
  3. 텔레잡 `#3` (`https://www.telejob.co.kr/pages/wa/view?wiSeq=103341`)
  4. 보험영업잡 `#2128` (`https://www.xn--2e0ba040jyhkvxcq4z.com/bbs/board.php?bo_table=guin&wr_id=2128`)
- **각 링크별 필수 확인 항목**:
  - ① 실제 노출 중인 제목·부제목·키워드가 신규 프로모션 기준인지 확인
  - ② 본문 내 포스터 이미지 **6장 전량**이 HTTP 200으로 깨짐 없이 로드되며, 실제 파일 SHA-256(또는 육안 확인)이 신규 프로모션 시안과 100% 일치하는지 확인
  - ③ 미반영(구버전 잔존) 플랫폼이 있을 경우 숨기지 않고 **구버전 잔존 사실과 원인, 조치 방안을 그대로 솔직하게 보고**한다.

---

## 3. 현행 프로모션 기준 (2027년 1월 · `2027-01-v8-3emerald-unified-v3611`)
- **교육비**: 200만원 — 교육이수 및 위촉 후 1차월에 지급 (일정 조건 충족 시)
- **신입 (3년내 보험 무경력)**: 정착지원비 총 200~280만원 (Impact 200만 / Fulltime 280만, 4·7차월 분할 · 일정 조건 충족 시)
- **프로신입**: 1~12차월 월 150만원 보장수당 (월 1건 이상·일정 조건 충족 시) + 전직소득 구간별 최대 1,600만원 정착지원비 (1·2차월 분할 / 증빙 불가 시 최소 280만원)
- **신입·프로신입 공통**: 1~6차월 연속 달성 시 7차월 최대 200만원 추가 지원 (일정 조건 충족 시)
- **경력 우대**: 1차년 신계약 매월 50%(연 600%) + 2차년 350%(4,200%) + 3차년 100%(1,200%) = 총 6,000%
- **지인 추천 프로모션**: 프로신입 90만원 / 경력 40만원 (4차월 지급)

---

## 4. 📈 리쿠르팅 반응·조회수(클릭수) 추적 기반 자가진화 루프 (Mandatory CRO Loop)

> **대표님 장기 성과 미션 (2026-12-10)**: *"리쿠르팅(리쿨)이 잘되게 이것도 반응을 보면서 클릭수를 높여라."*

1. **정기 스냅샷 기록 (`metrics_history.json`)**:
   - 대상: 텔레잡 3건(`#103339`, `#103340`, `#103341`) · 텔레몬(`#20003`) · 보험영업잡(`#2128`)
   - 기록 필드: `timestamp`, `platform`, `post_id`, `case_id`, `title`, `subTitle`, `views`(조회수), `applicants`(지원자수), `list_rank`(노출 순위)
2. **시안별·제목별 시간당 조회수 증가량(반응률) 비교 분석**:
   - 동일 시간대 대비 **시간당 조회수 증가량(`Δviews / Δhours`)** 상위 Case(제목 훅·첫 장 모델 컨셉)는 노출 비중을 확대하고 성공 패턴을 타 시안에 이식한다.
   - 반응이 저조한 하위 Case는 제목(27자)·부제목(14자)·첫 장 훅·겨울/시즌 모델 컨셉을 교체해 A/B 테스트를 반복 진화한다.
3. **자가학습 엔진 연동**:
   - `telejob_engine.py` 내 `telejob_growth_ledger.json` 7일 롤링 가중치 엔진 + 전담팀장 주간/일간 `metrics_history.json` 실측 비교를 병행 운영한다.
