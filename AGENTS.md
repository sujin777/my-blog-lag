# AGENTS.md — AI 아이디어 연구소 블로그 (프로젝트 규칙)

이 프로젝트는 **Antigravity(Gemini)**와 **Claude**가 동일한 폴더에서 협업해 운영하는 공개형 지식 아카이브 블로그입니다.

## 단일 원본 & 빌드 규칙
- 모든 기록 원본: `posts/*.md` (`templates/idea-template.md` 구조 준수)
- 빌드 및 Export 명령: `python build.py`
  - `dist/`: GitHub Pages / Cloudflare Pages 무료 정적 웹사이트
  - `exports/notebooklm_bundle.md`: NotebookLM 업로드용 전체 통합 마크다운
  - `exports/category_*.md`: NotebookLM 카테고리별 마크다운
  - `exports/records.json`, `exports/records.csv`: Google Colab 분석용 데이터셋
- 로컬 실행: `Run.bat` (순수 ASCII + CRLF, `cd /d "%~dp0"`, ELDO 브라우저 실행)

## 범위 준수
- 모든 작업은 `intent.md`의 요구사항과 Non-goals(동적 백엔드 없음, v1 결제/광고 없음, 별도 동기화 서버 없음)를 따른다.
- 수정 후 `python build.py` 실행 결과를 확인해 에러 없이 빌드되는지 검증한다.
