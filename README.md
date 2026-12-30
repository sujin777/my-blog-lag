# AI 아이디어 연구소 블로그 (My Idea Lab)

방대한 AI 스킬·교육·영상 자료를 **아이디어 산출 형식의 마크다운(`.md`)**으로 정리하고, 이를 분석해 **프로그램 제작과 수익화 방향성**을 도출하는 **무료 공개형 지식 아카이브**입니다.

## 폴더 구조
```text
1231-마이블로그/
├── posts/                       # 단일 원본 기록 (여기에 .md 파일 추가)
├── templates/idea-template.md   # 아이디어 산출 작성 템플릿
├── colab/analysis.ipynb         # Google Colab 분석용 노트북
├── exports/                     # build.py가 자동 생성하는 AI 연동 파일
│   ├── notebooklm_bundle.md     # NotebookLM 전체 소스용 통합 마크다운
│   ├── category_*.md            # NotebookLM 카테고리별 마크다운
│   ├── records.json             # Colab/프로그램용 구조화 JSON
│   └── records.csv              # Colab/엑셀 분석용 CSV
├── dist/                        # 무료 공개 웹사이트 정적 결과물
├── .github/workflows/deploy.yml # GitHub Pages 자동 배포 워크플로
├── build.py                     # 무의존성 Python 빌드 + Export 스크립트
├── Run.bat                      # 로컬 미리보기 실행 (ELDO 브라우저)
├── CLAUDE.md                    # Claude 협업 규칙
├── AGENTS.md                    # Antigravity(Gemini) 협업 규칙
└── intent.md                    # 확정된 목표 및 범위
```

## 1. 로컬에서 글 작성 & 미리보기
1. `templates/idea-template.md`를 복사해 `posts/YYYY-MM-DD-제목.md`로 저장하고 내용을 작성합니다.
2. **`Run.bat`**을 실행하면 자동으로 `python build.py`를 돌린 뒤, 로컬 서버(`http://127.0.0.1:8000`)를 띄우고 **ELDO 브라우저**로 사이트를 엽니다.

> **참고:** Google Drive(데스크톱용) 동기화 폴더 안에 이 프로젝트를 두거나 `exports/` 폴더를 Google Drive에 복사하면 PC ↔ Colab ↔ NotebookLM 연동이 훨씬 편해집니다.

## 2. 무료 공개 웹사이트 배포 (GitHub Pages)
1. GitHub에 새 저장소를 만들고 이 폴더를 push합니다.
2. 저장소 **Settings → Pages → Build and deployment → Source**를 **GitHub Actions**로 선택합니다.
3. `.github/workflows/deploy.yml`이 자동으로 `python build.py`를 실행하고 `dist/`를 무료 공개 URL로 배포합니다.
   *(Cloudflare Pages를 쓸 경우에도 Build command: `python build.py`, Output directory: `dist`로 동일하게 설정하면 됩니다.)*

## 3. NotebookLM 연동
1. [NotebookLM](https://notebooklm.google.com/)에서 새 노트북을 만듭니다.
2. 소스로 **`exports/notebooklm_bundle.md`**(또는 `exports/category_*.md`, 또는 배포된 **공개 웹사이트 URL**)를 추가합니다.
3. 추천 질문 예시:
   - `"내 기록 전체에서 가장 자주 언급되는 문제와 가장 실현 가능한 프로그램 아이디어 3개를 우선순위대로 정리해줘."`
   - `"idea_score가 4점 이상인 아이디어들의 공통 수익화 모델을 비교해줘."`

## 4. Google Colab 연동 & 데이터 분석
1. `exports/records.csv`(또는 `records.json`)를 Google Drive의 원하는 폴더에 업로드합니다.
2. `colab/analysis.ipynb`를 Google Colab에서 엽니다.
3. 셀을 실행하면 카테고리별 분포, 태그 빈도, `status` 파이프라인(`idea → validating → building → shipped`), 평균 `idea_score` 차트를 바로 확인할 수 있습니다.

## 5. Claude · Antigravity(Gemini) 협업
- **Claude:** 이 폴더에서 열고 `"CLAUDE.md 규칙을 따르고, 방금 본 영상 내용을 posts/에 아이디어 산출 형식으로 정리한 뒤 build.py를 실행해줘"`라고 요청합니다.
- **Antigravity(Gemini):** 동일한 `posts/`와 `AGENTS.md` 규칙을 공유하므로, 두 AI가 같은 기록을 이어서 확장·리뷰할 수 있습니다.
