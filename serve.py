"""Local preview server with explicit UTF-8 headers and local post-writing API."""

from __future__ import annotations

import json
import mimetypes
import re
import subprocess
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import build

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
POSTS_DIR = ROOT / "posts"
HOST = "127.0.0.1"
PORT = 8000

UTF8_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".csv": "text/csv; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
}


def make_unique_slug(date_str: str, title: str) -> str:
    clean_date = (
        date_str if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str) else datetime.now().strftime("%Y-%m-%d")
    )
    ascii_part = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-")[:45]
    if not ascii_part:
        ascii_part = f"note-{datetime.now().strftime('%H%M%S')}"
    slug = f"{clean_date}-{ascii_part}"
    candidate = slug
    counter = 2
    while (POSTS_DIR / f"{candidate}.md").exists():
        candidate = f"{slug}-{counter}"
        counter += 1
    return candidate


def format_post_md(payload: dict[str, Any]) -> str:
    title = str(payload.get("title", "")).strip()
    date_str = str(payload.get("date", "")).strip() or datetime.now().strftime("%Y-%m-%d")
    category = str(payload.get("category", "")).strip() or "기타"
    status = str(payload.get("status", "idea")).strip().lower()
    if status not in build.STATUS_LABELS:
        status = "idea"
    monetization = str(payload.get("monetization", "")).strip() or "미정"
    source_type = str(payload.get("source_type", "")).strip() or "메모"
    source_url = str(payload.get("source_url", "")).strip()
    summary = str(payload.get("summary", "")).strip()
    tags_raw = payload.get("tags", [])
    if isinstance(tags_raw, str):
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
    elif isinstance(tags_raw, list):
        tags = [str(t).strip() for t in tags_raw if str(t).strip()]
    else:
        tags = []
    try:
        score = max(1, min(5, int(payload.get("idea_score", 3))))
    except (TypeError, ValueError):
        score = 3
    body = str(payload.get("body", "")).replace("\r\n", "\n").strip()

    tags_json = json.dumps(tags, ensure_ascii=False)
    return "\n".join(
        [
            "---",
            f"title: {json.dumps(title, ensure_ascii=False)}",
            f"date: {json.dumps(date_str, ensure_ascii=False)}",
            f"category: {json.dumps(category, ensure_ascii=False)}",
            f"status: {json.dumps(status, ensure_ascii=False)}",
            f"monetization: {json.dumps(monetization, ensure_ascii=False)}",
            f"source_type: {json.dumps(source_type, ensure_ascii=False)}",
            f"source_url: {json.dumps(source_url, ensure_ascii=False)}",
            f"tags: {tags_json}",
            f"summary: {json.dumps(summary, ensure_ascii=False)}",
            f"idea_score: {score}",
            "---",
            "",
            body,
            "",
        ]
    )


class Utf8Handler(SimpleHTTPRequestHandler):
    def _send_json(self, status: int, data: dict[str, Any]) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def guess_type(self, path: str) -> str:
        ext = Path(path).suffix.lower()
        if ext in UTF8_TYPES:
            return UTF8_TYPES[ext]
        guessed = super().guess_type(path)
        if guessed and guessed.startswith("text/") and "charset=" not in guessed:
            return f"{guessed}; charset=utf-8"
        return guessed or mimetypes.types_map.get(ext, "application/octet-stream")

    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/api/health":
            self._send_json(200, {"ok": True, "mode": "local"})
            return
        super().do_GET()

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/publish":
            self._handle_publish()
            return
        if path != "/api/posts":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw)
        except Exception as exc:
            self._send_json(400, {"ok": False, "error": f"잘못된 요청입니다: {exc}"})
            return

        title = str(payload.get("title", "")).strip()
        summary = str(payload.get("summary", "")).strip()
        if not title or not summary:
            self._send_json(400, {"ok": False, "error": "제목과 한 줄 요약은 필수입니다."})
            return

        POSTS_DIR.mkdir(parents=True, exist_ok=True)
        slug = make_unique_slug(str(payload.get("date", "")).strip(), title)
        target = POSTS_DIR / f"{slug}.md"
        target.write_text(format_post_md(payload), encoding="utf-8")

        try:
            build.main()
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": f"빌드 실패: {exc}"})
            return

        self._send_json(
            200,
            {"ok": True, "slug": slug, "filename": target.name, "url": f"posts/{slug}.html"},
        )

    def _handle_publish(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            payload = json.loads(raw) if raw.strip() else {}
            msg = str(payload.get("message", "")).strip() or "새 글 추가"
        except Exception as exc:
            self._send_json(400, {"ok": False, "error": f"잘못된 요청입니다: {exc}"})
            return

        try:
            build.main()
            add_res = subprocess.run(
                ["git", "add", "."],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if add_res.returncode != 0:
                self._send_json(500, {"ok": False, "error": f"git add 실패: {add_res.stderr.strip()}"})
                return

            diff_res = subprocess.run(
                ["git", "diff", "--cached", "--quiet"],
                cwd=str(ROOT),
                capture_output=True,
            )
            if diff_res.returncode == 0:
                self._send_json(
                    200,
                    {"ok": True, "message": "변경된 내용이 없습니다. 이미 최신 상태입니다."},
                )
                return

            commit_res = subprocess.run(
                ["git", "commit", "-m", msg],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if commit_res.returncode != 0:
                detail = (commit_res.stderr or commit_res.stdout).strip()
                self._send_json(500, {"ok": False, "error": f"git commit 실패: {detail}"})
                return

            push_res = subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if push_res.returncode != 0:
                detail = (push_res.stderr or push_res.stdout).strip()
                self._send_json(500, {"ok": False, "error": f"git push 실패: {detail}"})
                return

            self._send_json(
                200,
                {
                    "ok": True,
                    "message": f"GitHub 배포(Push) 완료! ({msg}) 약 1분 뒤 공개 사이트에 반영됩니다.",
                },
            )
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})


def main() -> None:
    handler = partial(Utf8Handler, directory=str(DIST_DIR))
    server = ThreadingHTTPServer((HOST, PORT), handler)
    print(f"[OK] Serving {DIST_DIR} at http://{HOST}:{PORT} (UTF-8 + local writer API enabled)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[OK] Server stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
