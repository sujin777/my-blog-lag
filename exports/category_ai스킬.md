# AI 아이디어 연구소 — [AI스킬] 카테고리 번들
- 생성 시각: 2026-12-31 07:13:39
- 기록 수: 2

---

## 흩어진 AI 스킬과 프롬프트를 아이디어 자산으로 바꾸는 3단계 구조
- 날짜: 2026-12-31 | 상태: 검증 중 | 점수: 5/5
- 수익화: 템플릿 판매 / 마이크로 SaaS | 태그: AI스킬, 마크다운, 지식관리, NotebookLM, Claude

## 1. 원본 자료 요약
- AI 스킬·프롬프트·도구 팁은 매일 늘어나지만 폴더와 북마크에 흩어져 실제 결과물로 이어지지 않는다.
- 모든 기록을 **고정된 frontmatter + 아이디어 산출 템플릿**으로 저장하면 사람과 AI가 모두 같은 구조로 분석할 수 있다.
- 핵심 방법론 3가지:
  1. 수집(Raw)과 아이디어화(Synthesized)를 한 문서 안에서 연결한다.
  2. 공개 정적 사이트(GitHub Pages)로 외부 신뢰와 기록 습관을 동시에 만든다.
  3. NotebookLM(질의·연결)과 Google Colab(정량 분석)으로 다음 프로젝트 우선순위를 뽑는다.

## 2. 핵심 인사이트 (내 관점)
- 자료를 더 많이 모으는 것보다 **내가 반복해서 저장하는 주제 패턴**을 보는 게 수익화에 훨씬 유리하다.
- `Claude`와 `Antigravity(Gemini)`가 같은 마크다운 폴더를 읽고 쓰게 만들면, 초안 작성과 구조화 비용이 거의 0에 가까워진다.

## 3. 프로그램 아이디어 산출
- **한 줄 제품 컨셉:** 로컬 마크다운 메모를 자동으로 공개 연구소 블로그 + NotebookLM 번들 + Colab 분석 데이터셋으로 변환하는 개인 IP 빌더
- **해결하는 문제:** 공부·수집한 AI 자료가 실제 제품 기획과 매출로 이어지지 않는 단절 문제
- **대상 사용자:** AI 도구와 학습 자료를 많이 모으는 1인 개발자·크리에이터·강사
- **최소 기능(MVP):**
  - 아이디어 산출 템플릿 기반 `.md` 파서
  - 검색·카테고리·태그 필터가 있는 무료 정적 웹사이트 자동 생성
  - NotebookLM 통합 `.md` + Colab `CSV/JSON` 자동 Export

## 4. 수익화 각도
- **예상 과금 모델:** 블로그 공개 기록(무료) → 스타터 템플릿/자동화 워크플로 패키지(일회성 유료) → 클라우드 동기화/분석 대시보드(월 구독)
- **초기 검증 방법:** 이 블로그 자체가 첫 번째 실전 사례(Build in Public). 30개의 기록을 쌓아 가장 반응이 좋은 카테고리부터 제품화한다.

## 5. 다음 실행 항목 (Next Action)
- [ ] 기존에 모아둔 AI 스킬 노트 5개를 `posts/`에 템플릿 형식으로 옮기기
- [ ] `exports/notebooklm_bundle.md`를 NotebookLM 소스로 업로드해 공통 키워드 뽑기
- [ ] Google Colab `analysis.ipynb`에서 카테고리별 `idea_score` 분포 확인하기

---

## Instagram · YouTube AI 에이전트 스킬 24종 분석 및 동화 쇼츠 자동화 실습
- 날짜: 2026-12-30 | 상태: 구현 중 | 점수: 5/5
- 수익화: 콘텐츠 자동화 SaaS / 교육·템플릿 판매 | 태그: Instagram, YouTube, Shorts, AI스킬, Claude, 자동화, 콘텐츠

## 1. 원본 자료 요약
- 로컬 작업 폴더 `D:\AI\DEV\2612 month\1230-instaram-auto`에 설치·실습한 오픈소스 AI 에이전트 스킬 모음 및 산출물 정리:
  - **`instagram-agent-skill` (13개 스킬, MIT, API 키 불필요):** `/ig-reel`, `/ig-viral`, `/ig-caption`, `/ig-carousel`, `/ig-story`, `/ig-profile`, `/ig-plan`, `/ig-human`, `/ig-comment`, `/ig-reply`, `/ig-dm`, `/ig-repurpose`, `/ig-audit`
  - **`youtube-agent-skill` (11개 스킬, MIT, API 키 불필요):** `/yt-script`, `/yt-package`, `/yt-edit`, `/yt-comment`, `/yt-plan`, `/yt-viral`, `/yt-retention`, `/yt-shorts`, `/yt-seo`, `/yt-chapters`, `/yt-audit`
- **핵심 Python 로컬 도구(무의존성):**
  1. Instagram: `hookscore.py`(26개 훅 공식 채점), `beats.py`(발화 시간/루프 점검), `caption.py`(피드 125자 컷/해시태그 5개 제한 점검), `humanize.py` & `detect.py`(AI 특유 문체·비가시 문자 제거)
  2. YouTube: `hookscore.py`(21개 훅 공식), `title.py`(제목+썸네일 조합 채점), `deadair.py`(편집 컷 리스트), `chapters.py`(챕터 검증), `retention.py`(이탈 구간 분석), `swipe.py`(채널 중앙값 대비 아웃라이어 발굴)
- **직접 생성·검증한 산출물:**
  - `instagram-agent-guide.html` (한국어 가이드)
  - `carousel-rabbit-turtle.html` (토끼와 거북이 인스타 캐러셀, `Run-Carousel.bat`)
  - `youtube-short-rabbit-turtle.md` / `youtube-short-rabbit-turtle.html` (`Run-Short.bat`) — 약 35~40초 분량 YouTube Shorts, **`title.py` 100/100** 확정 패키징("초등학생도 3분 만에 만드는 토끼와 거북이 동화" / 썸네일 문구 "순서만 바꾸면 끝!")

## 2. 핵심 인사이트 (내 관점)
- **단순 프롬프트 vs. 로컬 검증 스크립트 결합:** 이 스킬 팩이 강력한 이유는 LLM에게 "잘 써줘"라고 맡기는 게 아니라, **Python 채점·린터 도구(`hookscore.py`, `caption.py`, `title.py`, `detect.py`)**로 발행 전 객관적 품질을 강제하기 때문이다.
- **사람 최종 승인 구조:** 자동으로 업로드하지 않고 **"AI는 작성·검증, 사람은 승인·게시"** 원칙을 지켜 계정 리스크와 품질 저하를 동시에 막는다.
- **하나의 소재 → 멀티 포맷 확장:** "토끼와 거북이 동화"라는 한 가지 소재를 `캐러셀(Instagram)` → `3분 동화 쇼츠(YouTube)` → `가이드 HTML`까지 한 폴더에서 빠르게 파생시켰다.
- **한국어 특화 튜닝 포인트:** `voice.md`(한국어 390자/분 기준 등)와 한국어 AI 슬롭 표현 사전만 보강하면 국내 크리에이터용 강력한 툴킷이 된다.

## 3. 프로그램 아이디어 산출
- **한 줄 제품 컨셉:** 주제 하나를 넣으면 **인스타 릴스·캐러셀 + 유튜브 쇼츠 대본·제목/썸네일 채점·SEO**까지 원클릭으로 생성·검증해 주는 **한국어 원소스 멀티유즈 콘텐츠 스튜디오**
- **해결하는 문제:** 숏폼/캐러셀 제작 시 매번 훅·자막 길이·캡션 125자 컷·해시태그 제한·AI 냄새나는 문체를 수작업으로 확인해야 하는 비효율
- **대상 사용자:** 1인 크리에이터, AI/교육 콘텐츠 제작자, 소상공인 마케터, 학부모/동화 콘텐츠 채널 운영자
- **최소 기능(MVP):**
  - 기능 1: 주제 입력 → `voice.md` 말투 반영 쇼츠 대본 + 캐러셀 슬라이드 JSON 생성
  - 기능 2: 내장 채점 패널 (`hookscore`, `beats`, `caption 125자`, `title+thumb`, `humanize`) 한국어판 통합
  - 기능 3: 미리보기 HTML(1080×1350 캐러셀 / 쇼츠 타임코드 보드) 및 복사용 설명글·태그 일괄 출력

## 4. 수익화 각도
- **예상 과금 모델:**
  - 무료 공개: 기본 훅 공식 및 블로그 제작 사례(검색 유입 확보)
  - 일회성 판매: 한국어 `voice.md` 템플릿 + 한국어 슬롭 사전 + 원클릭 로컬 실행 패키지
  - 월 구독 SaaS: 웹 기반 멀티채널(인스타/유튜브/스레드) 채점·리퍼포징 스튜디오
- **초기 검증 방법:** 토끼와 거북이 시리즈처럼 동화/교육 주제로 실제 쇼츠·캐러셀 10편을 올려 **조회수·저장수·평균 시청 지속률** 데이터를 이 블로그(`exports/records.csv`)에 함께 누적 검증한다.

## 5. 다음 실행 항목 (Next Action)
- [ ] `instagram-agent-skill`, `youtube-agent-skill`의 한국어 `voice.md` 및 한국어 AI 슬롭 사전 커스터마이징
- [ ] 실제 업로드용 토끼와 거북이 쇼츠·캐러셀 1편 발행 후 성과(조회수/이탈률) 기록하기
- [ ] NotebookLM에 이 기록과 기존 아이디어들을 묶어 "가장 먼저 제품화할 1개 기능" 질문하기
- [ ] [원본 프로젝트 참고] YouTube 에이전트 스킬: https://github.com/Jakeschincariol/youtube-agent-skill

---
