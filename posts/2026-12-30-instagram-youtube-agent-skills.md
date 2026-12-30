---
title: "Instagram · YouTube AI 에이전트 스킬 24종 분석 및 동화 쇼츠 자동화 실습"
date: "2026-12-30"
category: "AI스킬"
status: "building"
monetization: "콘텐츠 자동화 SaaS / 교육·템플릿 판매"
source_type: "스킬"
source_url: "https://github.com/Jakeschincariol/instagram-agent-skill"
tags: ["Instagram", "YouTube", "Shorts", "AI스킬", "Claude", "자동화", "콘텐츠"]
summary: "무료·무의존성 Claude 스킬 24종(Instagram 13개 + YouTube 11개)과 Python 검증 도구 11종을 활용해 토끼와 거북이 캐러셀·3분 동화 쇼츠 대본/패키징/SEO까지 완성한 실습 기록."
idea_score: 5
---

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
