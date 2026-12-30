from __future__ import annotations

import json
import os
import threading
from pathlib import Path

from core import extract_book_id, extract_start_page, format_digits

ALLOWED_STATUSES = {"idle", "running", "done", "error", "stopped"}
ALLOWED_LANGUAGES = {"fa", "ar", "en", "he"}
ALLOWED_PAGE_SIZES = {"A5", "A4"}

DEFAULT_SETTINGS = {
    "delay": 1.5,
    "font_name": "B Nazanin",
    "page_size": "A5",
    "max_concurrent": 4,
    "output_dir": "",
    "max_retries": 6,
    "language": "fa",
}


class StateManager:
    def __init__(self, state_path: Path | None = None) -> None:
        base_dir = Path(__file__).resolve().parent
        self.path = Path(state_path) if state_path is not None else base_dir / "state.json"
        self._lock = threading.Lock()
        self._data: dict = {"books": [], "settings": dict(DEFAULT_SETTINGS)}
        self.load()

    def load(self) -> dict:
        with self._lock:
            try:
                if self.path.exists():
                    loaded = json.loads(self.path.read_text(encoding="utf-8"))
                    if isinstance(loaded, dict):
                        books = loaded.get("books", [])
                        settings = dict(DEFAULT_SETTINGS)
                        if isinstance(loaded.get("settings"), dict):
                            settings.update(loaded["settings"])
                        self._data = {
                            "books": books if isinstance(books, list) else [],
                            "settings": settings,
                        }
                        return dict(self._data)
            except (OSError, json.JSONDecodeError, ValueError):
                pass
            self._data = {"books": [], "settings": dict(DEFAULT_SETTINGS)}
            return dict(self._data)

    def save(self) -> None:
        with self._lock:
            self._save_unlocked()

    def _save_unlocked(self) -> None:
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            payload = json.dumps(self._data, ensure_ascii=False, indent=2)
            tmp_path.write_text(payload, encoding="utf-8")
            os.replace(tmp_path, self.path)
        except OSError:
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass

    def add_book(self, url: str) -> tuple[bool, str, dict | None]:
        cleaned_url = (url or "").strip()
        lang = str(self._data.get("settings", {}).get("language", "fa"))
        book_id = extract_book_id(cleaned_url)
        if book_id is None:
            return False, "invalid_url", None

        start_page = extract_start_page(cleaned_url)
        with self._lock:
            for item in self._data["books"]:
                if item.get("book_id") == book_id:
                    return False, f"duplicate:{format_digits(book_id, lang)}", None

            book = {
                "url": cleaned_url,
                "book_id": book_id,
                "start_page": start_page,
                "slug": f"book_{book_id}",
                "title": "",
                "status": "idle",
                "pages_ok": 0,
                "pages_total": 0,
                "docx_path": "",
            }
            self._data["books"].append(book)
            self._save_unlocked()
            return True, f"added:{format_digits(book_id, lang)}", dict(book)

    def remove_book(self, book_id: int) -> bool:
        with self._lock:
            original_len = len(self._data["books"])
            self._data["books"] = [b for b in self._data["books"] if b.get("book_id") != book_id]
            changed = len(self._data["books"]) != original_len
            if changed:
                self._save_unlocked()
            return changed

    def update_status(self, book_id: int, status: str) -> None:
        if status not in ALLOWED_STATUSES:
            return
        with self._lock:
            for item in self._data["books"]:
                if item.get("book_id") == book_id:
                    item["status"] = status
                    self._save_unlocked()
                    return

    def update_book_progress(
        self,
        book_id: int,
        pages_ok: int,
        pages_total: int,
        title: str | None = None,
        docx_path: str | None = None,
    ) -> None:
        with self._lock:
            for item in self._data["books"]:
                if item.get("book_id") == book_id:
                    item["pages_ok"] = max(0, int(pages_ok))
                    item["pages_total"] = max(0, int(pages_total))
                    if title:
                        item["title"] = str(title)[:300]
                    if docx_path is not None:
                        item["docx_path"] = str(docx_path)
                    self._save_unlocked()
                    return

    def get_books(self) -> list[dict]:
        with self._lock:
            return [dict(b) for b in self._data["books"]]

    def get_settings(self) -> dict:
        with self._lock:
            return dict(self._data["settings"])

    def update_settings(self, new_settings: dict) -> dict:
        with self._lock:
            merged = dict(DEFAULT_SETTINGS)
            merged.update(self._data.get("settings", {}))
            if isinstance(new_settings, dict):
                if "delay" in new_settings:
                    try:
                        merged["delay"] = max(0.0, min(60.0, float(new_settings["delay"])))
                    except (TypeError, ValueError):
                        pass
                if "max_retries" in new_settings:
                    try:
                        merged["max_retries"] = max(1, min(20, int(new_settings["max_retries"])))
                    except (TypeError, ValueError):
                        pass
                if "max_concurrent" in new_settings:
                    try:
                        merged["max_concurrent"] = max(1, min(8, int(new_settings["max_concurrent"])))
                    except (TypeError, ValueError):
                        pass
                if "font_name" in new_settings:
                    font = str(new_settings["font_name"] or "").replace("\x00", "").strip()[:80]
                    merged["font_name"] = font or "B Nazanin"
                if "page_size" in new_settings:
                    size = str(new_settings["page_size"] or "A5").upper()
                    if size in ALLOWED_PAGE_SIZES:
                        merged["page_size"] = size
                if "language" in new_settings:
                    lang = str(new_settings["language"] or "fa")
                    if lang in ALLOWED_LANGUAGES:
                        merged["language"] = lang
                if "output_dir" in new_settings:
                    out = str(new_settings["output_dir"] or "").replace("\x00", "").strip()[:500]
                    merged["output_dir"] = out
            self._data["settings"] = merged
            self._save_unlocked()
            return dict(merged)
