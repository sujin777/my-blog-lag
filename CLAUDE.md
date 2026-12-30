# CLAUDE.md — Claude 협업 규칙 (AI 아이디어 연구소 블로그)

이 저장소는 로컬 마크다운(`.md`) 단일 원본으로 **무료 공개 웹사이트(`dist/`)**, **NotebookLM 통합 번들(`exports/notebooklm_bundle.md`)**, **Google Colab 분석 데이터셋(`exports/records.json`, `exports/records.csv`)**을 함께 생성하는 개인 연구소 블로그입니다.

## 협업 원칙
1. 새 글이나 자료 정리를 요청받으면 반드시 `templates/idea-template.md`의 frontmatter 및 5단계 섹션 구조를 따른다.
2. 파일 위치는 `posts/YYYY-MM-DD-slug.md` 형식으로 저장한다.
3. `status` 값은 아래 4가지 중 하나를 사용한다:
   - `idea` (초기 아이디어)
   - `validating` (검증/비교 중)
   - `building` (프로그램 구현 중)
   - `shipped` (출시/수익화 단계)
4. `idea_score`는 `1`~`5` 정수로 기록한다.
5. `posts/`를 추가·수정한 뒤에는 반드시 `python build.py`를 실행해 `dist/`와 `exports/`가 최신 상태인지 확인한다.

## 범위 제한 (`intent.md` 준수)
- 로그인·회원가입·댓글 DB 등 동적 백엔드를 추가하지 않는다.
- 1차 버전(v1)에 결제(PG)·광고 스크립트를 임의로 붙이지 않는다.
- 불필요한 npm 패키지나 복잡한 프레임워크를 도입하지 않는다.

## 자주 요청할 작업
- **영상/교육/스킬 자료 정리:** 원문을 받아 `posts/`에 아이디어 산출 형식으로 작성 → `python build.py` 실행
- **교차 아이디어 도출:** `exports/notebooklm_bundle.md` 또는 `posts/` 전체를 읽고 공통 패턴·상위 프로그램 아이디어 3개 제안
- **글 다듬기:** 공개 방문자가 이해하기 쉽게 핵심 인사이트와 MVP 섹션을 명확하게 편집
