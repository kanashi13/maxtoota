from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

DEFAULT_RETRY_DELAYS = [2, 4, 8, 15, 30, 45]
ALLOWED_HOSTS = {"ablibrary.net", "www.ablibrary.net"}
WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
}

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ar,fa;q=0.9,en;q=0.8",
    "Referer": "https://ablibrary.net/",
}

JALALI_MONTHS = [
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
]


def fa_digits(value: object) -> str:
    return str(value).translate(PERSIAN_DIGITS)


def format_digits(value: object, lang: str = "fa") -> str:
    text = str(value)
    if lang == "fa":
        return text.translate(PERSIAN_DIGITS)
    if lang == "ar":
        return text.translate(ARABIC_DIGITS)
    return text


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        365 * gy
        + (gy2 + 3) // 4
        - (gy2 + 99) // 100
        + (gy2 + 399) // 400
        - 80
        + gd
        + g_d_m[gm - 1]
    )
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


def format_jalali_today() -> str:
    now = datetime.now()
    jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    month_name = JALALI_MONTHS[jm - 1] if 1 <= jm <= 12 else str(jm)
    return f"{fa_digits(jd)} {month_name} {fa_digits(jy)}"


def format_doc_date(lang: str = "fa") -> str:
    if lang == "fa":
        return format_jalali_today()
    return datetime.now().strftime("%Y-%m-%d")


def _validate_positive_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"invalid {name}")
    return value


def _resolve_within(base_dir: Path, child: Path) -> Path:
    resolved_base = base_dir.resolve()
    resolved_child = child.resolve()
    if resolved_child != resolved_base and not resolved_child.is_relative_to(resolved_base):
        raise ValueError("path outside base directory")
    return resolved_child


def extract_book_id(url: str) -> int | None:
    if not isinstance(url, str):
        return None
    raw = url.strip()
    if not raw or len(raw) > 2048:
        return None
    try:
        parsed = urlparse(raw)
    except ValueError:
        return None
    if parsed.scheme.lower() not in {"http", "https"}:
        return None
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_HOSTS:
        return None
    match = re.search(r"^/book_content/b/(\d+)(?:/|$)", parsed.path)
    if not match:
        return None
    try:
        book_id = int(match.group(1))
        return book_id if book_id > 0 else None
    except ValueError:
        return None


def extract_start_page(url: str) -> int:
    if extract_book_id(url) is None:
        return 1
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return 1
    match = re.search(r"^/book_content/b/\d+/(\d+)(?:/|$)", parsed.path)
    if not match:
        return 1
    try:
        page_num = int(match.group(1))
        return page_num if page_num >= 1 else 1
    except ValueError:
        return 1


def slugify_name(text: str, fallback: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\x00-\x1f\r\n\t]+', "_", (text or "").strip())
    cleaned = cleaned.replace("..", "_")
    cleaned = re.sub(r"\s+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_.")
    if not cleaned:
        return fallback
    if cleaned.upper() in WINDOWS_RESERVED_NAMES:
        return f"_{cleaned}"[:80]
    return cleaned[:80]


def atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    try:
        tmp_path.write_text(payload, encoding="utf-8")
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def read_json_safe(path: Path) -> dict | None:
    try:
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def classify_kind(char_count: int) -> str:
    if char_count < 3:
        return "image_or_empty"
    if char_count < 200:
        return "short"
    return "text"


def fetch_page(
    book_id: int,
    page: int,
    session: requests.Session | None = None,
    timeout: int = 45,
    retry_delays: list[int] | None = None,
) -> tuple[str, requests.Response | None, str | None]:
    valid_book_id = _validate_positive_int(book_id, "book_id")
    valid_page = _validate_positive_int(page, "page")
    safe_timeout = max(5, min(120, int(timeout)))
    url = f"https://ablibrary.net/book_content/b/{valid_book_id}/{valid_page}?lang=ar"
    delays = retry_delays if retry_delays is not None else list(DEFAULT_RETRY_DELAYS)
    client = session if session is not None else requests.Session()
    if hasattr(client, "max_redirects"):
        client.max_redirects = 5
    last_error = "خطای نامشخص در دریافت صفحه"

    attempts = max(1, len(delays) + 1)
    for attempt in range(attempts):
        try:
            response = client.get(
                url,
                headers=DEFAULT_HEADERS,
                timeout=safe_timeout,
                verify=True,
                allow_redirects=True,
            )
            final_host = (urlparse(str(getattr(response, "url", url))).hostname or "").lower()
            if final_host and final_host not in ALLOWED_HOSTS:
                return url, None, "تغییر مسیر غیرمجاز مسدود شد"
            if response.status_code == 200:
                return url, response, None
            if response.status_code == 404:
                return url, response, "صفحه یافت نشد (کد ۴۰۴)"
            if response.status_code in (403, 429):
                last_error = f"محدودیت دسترسی سرور (کد {fa_digits(response.status_code)})"
                if attempt < attempts - 1:
                    time.sleep(60)
                    continue
                return url, response, last_error
            last_error = f"پاسخ غیرمنتظره از سرور (کد {fa_digits(response.status_code)})"
        except requests.exceptions.Timeout:
            last_error = "زمان انتظار برای پاسخ سرور به پایان رسید"
        except requests.exceptions.ConnectionError:
            last_error = "خطا در اتصال به اینترنت یا سرور"
        except requests.exceptions.RequestException as exc:
            last_error = f"خطای شبکه: {exc}"

        if attempt < len(delays):
            time.sleep(delays[attempt])

    return url, None, last_error


def extract_text(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    selectors = [
        "span.select-text.whitespace-pre-line",
        "div.imp-noto-naskh-arabic-font",
        "div.max-w-4xl",
    ]
    for selector in selectors:
        nodes = soup.select(selector)
        if not nodes:
            continue
        if selector == "span.select-text.whitespace-pre-line":
            parts = [node.get_text("\n", strip=False).strip() for node in nodes]
            combined = "\n".join(part for part in parts if part).strip()
            if combined:
                return combined
        else:
            best = max((node.get_text("\n", strip=False).strip() for node in nodes), key=len, default="")
            if best:
                return best
    return ""


def extract_meta(html: str) -> tuple[str, int, bool]:
    if not html:
        return "", 1, False
    soup = BeautifulSoup(html, "html.parser")

    title = ""
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(" ", strip=True)
    if not title:
        title_tag = soup.find("title")
        if title_tag:
            raw_title = title_tag.get_text(" ", strip=True)
            title = re.sub(r"\s*[-|–]\s*ablibrary.*$", "", raw_title, flags=re.IGNORECASE).strip()

    page_numbers = [int(n) for n in re.findall(r"/b/\d+/(\d+)", html)]
    last_page = max(page_numbers) if page_numbers else 1

    has_next = False
    for tag in soup.find_all(["a", "button"]):
        label = tag.get_text(" ", strip=True).lower()
        aria = str(tag.get("aria-label", "")).lower()
        rel = " ".join(tag.get("rel", [])).lower() if isinstance(tag.get("rel"), list) else str(tag.get("rel", "")).lower()
        if (
            "التالية" in label
            or "next" in label
            or "التالية" in aria
            or "next" in aria
            or rel == "next"
        ):
            disabled = tag.has_attr("disabled") or tag.get("aria-disabled") == "true"
            if not disabled:
                has_next = True
                break

    return title, last_page, has_next


def _collect_book_stats(book_dir: Path) -> tuple[int, int, int, dict[str, int], int, str]:
    pages_total = 0
    pages_ok = 0
    pages_error = 0
    kinds: dict[str, int] = {"text": 0, "short": 0, "image_or_empty": 0}
    max_last_page = 1
    discovered_title = ""

    if not book_dir.exists():
        return 0, 0, 0, kinds, 1, ""

    for json_file in sorted(book_dir.glob("[0-9]*.json")):
        record = read_json_safe(json_file)
        if not record:
            continue
        pages_total += 1
        status = record.get("status")
        if status == "ok":
            pages_ok += 1
            kind = str(record.get("kind", "image_or_empty"))
            kinds[kind] = kinds.get(kind, 0) + 1
        else:
            pages_error += 1
        lp = record.get("last_page")
        if isinstance(lp, int) and lp > max_last_page:
            max_last_page = lp
        t = record.get("title")
        if isinstance(t, str) and t.strip() and not discovered_title:
            discovered_title = t.strip()

    return pages_total, pages_ok, pages_error, kinds, max_last_page, discovered_title


def scrape_book(
    book_id: int,
    slug: str,
    title: str,
    start_page: int,
    output_dir: str | Path,
    progress_callback: Callable[[int, int, int, str], None] | None = None,
    log_callback: Callable[[str], None] | None = None,
    stop_event=None,
    settings: dict | None = None,
) -> dict:
    valid_book_id = _validate_positive_int(book_id, "book_id")
    cfg = settings or {}
    delay = max(0.0, min(60.0, float(cfg.get("delay", 1.5))))
    max_retries = max(0, min(20, int(cfg.get("max_retries", 6))))
    timeout = max(5, min(120, int(cfg.get("timeout", 45))))
    retry_delays = list(DEFAULT_RETRY_DELAYS[: max(1, max_retries)])
    while len(retry_delays) < max(0, max_retries):
        retry_delays.append(DEFAULT_RETRY_DELAYS[-1])

    base_out = Path(output_dir).resolve()
    book_dir = _resolve_within(base_out, base_out / str(valid_book_id))
    book_dir.mkdir(parents=True, exist_ok=True)
    meta_path = book_dir / "meta.json"
    existing_meta = read_json_safe(meta_path) or {}

    now_iso = datetime.now(timezone.utc).isoformat()
    started_at = existing_meta.get("started_at") or now_iso
    current_title = title.strip() if title else str(existing_meta.get("title", "")).strip()
    current_slug = slug.strip() if slug else str(existing_meta.get("slug", "")).strip() or f"book_{book_id}"

    session = requests.Session()
    last_page_seen = max(int(existing_meta.get("last_page", 1) or 1), max(1, start_page))
    page_no = max(1, start_page)
    finished = False
    consecutive_errors = 0

    def emit_log(msg: str) -> None:
        if log_callback:
            log_callback(msg)

    def emit_progress(ok_count: int, total_estimate: int, active_title: str) -> None:
        if progress_callback:
            progress_callback(book_id, ok_count, max(ok_count, total_estimate, 1), active_title)

    _, pages_ok_initial, _, _, discovered_last, discovered_title = _collect_book_stats(book_dir)
    if discovered_last > last_page_seen:
        last_page_seen = discovered_last
    if not current_title and discovered_title:
        current_title = discovered_title
    emit_progress(pages_ok_initial, last_page_seen, current_title)
    emit_log(f"شروع بررسی و دانلود کتاب {fa_digits(book_id)} از صفحهٔ {fa_digits(page_no)}")

    while True:
        if stop_event is not None and stop_event.is_set():
            emit_log(f"دانلود کتاب {fa_digits(book_id)} متوقف شد.")
            break

        page_file = book_dir / f"{page_no:04d}.json"
        existing = read_json_safe(page_file)
        if existing and existing.get("status") == "ok":
            existing_last = existing.get("last_page")
            if isinstance(existing_last, int) and existing_last > last_page_seen:
                last_page_seen = existing_last
            existing_title = str(existing.get("title", "")).strip()
            if existing_title and not current_title:
                current_title = existing_title
            if existing.get("has_next") is False and int(existing.get("char_count", 0)) > 0 and page_no >= last_page_seen:
                finished = True
                break
            page_no += 1
            continue

        url, response, error = fetch_page(book_id, page_no, session, timeout, retry_delays)
        fetched_at = datetime.now(timezone.utc).isoformat()

        if error or response is None:
            consecutive_errors += 1
            error_record = {
                "page": page_no,
                "url": url,
                "status": "error",
                "kind": "image_or_empty",
                "char_count": 0,
                "title": current_title,
                "last_page": last_page_seen,
                "has_next": page_no < last_page_seen,
                "text": "",
                "error": error or "خطای نامشخص",
                "fetched_at": fetched_at,
            }
            atomic_write_json(page_file, error_record)
            emit_log(f"خطا در صفحهٔ {fa_digits(page_no)} از کتاب {fa_digits(book_id)}: {error}")

            if response is not None and response.status_code == 404 and page_no > last_page_seen:
                finished = True
                break
            if consecutive_errors >= 5:
                emit_log(f"تعداد خطاهای پیاپی در کتاب {fa_digits(book_id)} به حد مجاز رسید.")
                break
            page_no += 1
            if delay > 0:
                if stop_event is not None:
                    stop_event.wait(delay)
                else:
                    time.sleep(delay)
            continue

        consecutive_errors = 0
        response.encoding = response.encoding or "utf-8"
        html = response.text
        text = extract_text(html)
        page_title, extracted_last, has_next = extract_meta(html)
        char_count = len(text)
        kind = classify_kind(char_count)

        if page_title and not current_title:
            current_title = page_title
            current_slug = slugify_name(current_title, f"book_{book_id}")
        if extracted_last > last_page_seen:
            last_page_seen = extracted_last

        record = {
            "page": page_no,
            "url": url,
            "status": "ok",
            "kind": kind,
            "char_count": char_count,
            "title": current_title,
            "last_page": last_page_seen,
            "has_next": has_next,
            "text": text,
            "fetched_at": fetched_at,
        }
        atomic_write_json(page_file, record)

        pages_total, pages_ok, pages_error, kinds, stats_last, _ = _collect_book_stats(book_dir)
        if stats_last > last_page_seen:
            last_page_seen = stats_last
        emit_progress(pages_ok, last_page_seen, current_title)
        emit_log(
            f"کتاب {fa_digits(book_id)} — صفحهٔ {fa_digits(page_no)} از {fa_digits(last_page_seen)} ذخیره شد "
            f"({fa_digits(char_count)} نویسه)"
        )

        if (not has_next) and char_count > 0 and page_no >= last_page_seen:
            finished = True
            break

        if (not has_next) and page_no >= last_page_seen and page_no > 1:
            finished = True
            break

        page_no += 1
        if delay > 0:
            if stop_event is not None:
                if stop_event.wait(delay):
                    emit_log(f"دانلود کتاب {fa_digits(book_id)} متوقف شد.")
                    break
            else:
                time.sleep(delay)

    pages_total, pages_ok, pages_error, kinds, stats_last, discovered_title = _collect_book_stats(book_dir)
    if stats_last > last_page_seen:
        last_page_seen = stats_last
    if discovered_title and not current_title:
        current_title = discovered_title
        current_slug = slugify_name(current_title, f"book_{book_id}")

    meta = {
        "book_id": book_id,
        "slug": current_slug,
        "title": current_title or f"کتاب {fa_digits(book_id)}",
        "started_at": started_at,
        "last_run_at": datetime.now(timezone.utc).isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat() if finished else None,
        "pages_total": max(pages_total, last_page_seen),
        "pages_ok": pages_ok,
        "pages_error": pages_error,
        "kinds": kinds,
        "last_page": last_page_seen,
    }
    atomic_write_json(meta_path, meta)
    emit_progress(pages_ok, meta["pages_total"], meta["title"])
    return meta


DOCX_STRINGS = {
    "fa": {
        "book_id": "شناسهٔ کتاب",
        "pages_total": "کل صفحات",
        "source": "منبع: ablibrary.net",
        "date": "تاریخ تهیه",
        "toc": "فهرست مطالب",
        "toc_hint": "برای به‌روزرسانی فهرست مطالب، در Word روی این متن کلیک راست کرده و Update Field را بزنید.",
        "page": "صفحهٔ",
        "colophon": "شناسنامهٔ نسخه",
        "title_label": "عنوان کتاب",
        "page_size": "اندازهٔ صفحه",
        "font": "قلم مورد استفاده",
        "generated_by": "تهیه‌شده با نرم‌افزار مخطوطه · github.com/kanashi13",
        "copyright": "کلیهٔ حقوق معنوی اثر متعلق به صاحب اثر و ناشر اصلی می‌باشد. این نسخه صرفاً برای مطالعه و پژوهش شخصی تهیه شده است.",
        "err_prefix": "این صفحه با خطا مواجه شد",
        "empty": "﴾ این صفحه تصویری است یا متن قابل استخراج ندارد ﴿",
        "default_title": "کتاب",
    },
    "ar": {
        "book_id": "معرّف الكتاب",
        "pages_total": "إجمالي الصفحات",
        "source": "المصدر: ablibrary.net",
        "date": "تاريخ الإعداد",
        "toc": "فهرس المحتويات",
        "toc_hint": "لتحديث فهرس المحتويات في Word انقر بزر الفأرة الأيمن واختر Update Field.",
        "page": "صفحة",
        "colophon": "بطاقة النسخة",
        "title_label": "عنوان الكتاب",
        "page_size": "حجم الصفحة",
        "font": "الخط المستخدم",
        "generated_by": "تم الإنشاء بواسطة مخطوطه · github.com/kanashi13",
        "copyright": "جميع الحقوق الفكرية محفوظة للمؤلف والناشر الأصلي. أُعدّت هذه النسخة للمطالعة والبحث الشخصي فقط.",
        "err_prefix": "واجهت هذه الصفحة خطأ",
        "empty": "﴾ هذه الصفحة مصوّرة أو لا تحتوي على نص قابل للاستخراج ﴿",
        "default_title": "كتاب",
    },
    "en": {
        "book_id": "Book ID",
        "pages_total": "Total Pages",
        "source": "Source: ablibrary.net",
        "date": "Generated On",
        "toc": "Table of Contents",
        "toc_hint": "Right-click this field in Word and select Update Field to refresh the table of contents.",
        "page": "Page",
        "colophon": "Colophon",
        "title_label": "Book Title",
        "page_size": "Page Size",
        "font": "Font",
        "generated_by": "Generated with Maxtoota (مخطوطه) · github.com/kanashi13",
        "copyright": "All rights remain with the original author and publisher. This copy is prepared solely for personal study and research.",
        "err_prefix": "Page error",
        "empty": "﴾ This page is an image or contains no extractable text ﴿",
        "default_title": "Book",
    },
    "he": {
        "book_id": "מזהה ספר",
        "pages_total": "סה״כ עמודים",
        "source": "מקור: ablibrary.net",
        "date": "תאריך הפקה",
        "toc": "תוכן עניינים",
        "toc_hint": "כדי לעדכן את תוכן העניינים ב-Word, לחצו לחיצה ימנית ובחרו Update Field.",
        "page": "עמוד",
        "colophon": "פרטי מהדורה",
        "title_label": "שם הספר",
        "page_size": "גודל עמוד",
        "font": "גופן",
        "generated_by": "הופק באמצעות مخطوطه (maxtoota) · github.com/kanashi13",
        "copyright": "כל הזכויות שמורות למחבר ולמוציא לאור המקורי. עותק זה הוכן לעיון ולמחקר אישי בלבד.",
        "err_prefix": "שגיאה בעמוד",
        "empty": "﴾ עמוד זה הוא תמונה או שאינו מכיל טקסט לחילוץ ﴿",
        "default_title": "ספר",
    },
}


def _set_paragraph_rtl(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    bidi = p_pr.find(qn("w:bidi"))
    if bidi is None:
        bidi = OxmlElement("w:bidi")
        p_pr.append(bidi)
    bidi.set(qn("w:val"), "1")


def _set_paragraph_bottom_border(paragraph, color: str = "8B0000", sz: str = "6") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)


def _set_run_font_rtl(
    run,
    font_name: str,
    size_pt: float,
    color: RGBColor | None = None,
    bold: bool = False,
    italic: bool = False,
) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color

    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:ascii"), font_name)
    r_fonts.set(qn("w:hAnsi"), font_name)
    r_fonts.set(qn("w:cs"), font_name)
    r_fonts.set(qn("w:eastAsia"), font_name)

    sz_cs = r_pr.find(qn("w:szCs"))
    if sz_cs is None:
        sz_cs = OxmlElement("w:szCs")
        r_pr.append(sz_cs)
    sz_cs.set(qn("w:val"), str(int(size_pt * 2)))

    if bold:
        b_cs = r_pr.find(qn("w:bCs"))
        if b_cs is None:
            b_cs = OxmlElement("w:bCs")
            r_pr.append(b_cs)

    if italic:
        i_cs = r_pr.find(qn("w:iCs"))
        if i_cs is None:
            i_cs = OxmlElement("w:iCs")
            r_pr.append(i_cs)

    rtl = r_pr.find(qn("w:rtl"))
    if rtl is None:
        rtl = OxmlElement("w:rtl")
        r_pr.append(rtl)
    rtl.set(qn("w:val"), "1")


def _add_field(paragraph, instruction: str, placeholder: str, font_name: str, size_pt: float, color: RGBColor) -> None:
    run_begin = paragraph.add_run()
    _set_run_font_rtl(run_begin, font_name, size_pt, color)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    _set_run_font_rtl(run_instr, font_name, size_pt, color)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    _set_run_font_rtl(run_sep, font_name, size_pt, color)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_text = paragraph.add_run(placeholder)
    _set_run_font_rtl(run_text, font_name, size_pt, color)

    run_end = paragraph.add_run()
    _set_run_font_rtl(run_end, font_name, size_pt, color)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def build_docx(
    book_id: int,
    slug: str,
    title: str,
    scrape_dir: str | Path,
    docx_dir: str | Path,
    settings: dict | None = None,
    progress_callback: Callable[[str], None] | None = None,
) -> Path:
    cfg = settings or {}
    font_name = str(cfg.get("font_name", "B Nazanin") or "B Nazanin")
    page_size = str(cfg.get("page_size", "A5") or "A5").upper()
    lang = str(cfg.get("language", "fa") or "fa")
    labels = DOCX_STRINGS.get(lang, DOCX_STRINGS["fa"])

    heading_color = RGBColor(0x8B, 0x00, 0x00)
    muted_color = RGBColor(0x66, 0x66, 0x66)
    error_color = RGBColor(0xB0, 0x00, 0x00)
    empty_color = RGBColor(0x88, 0x88, 0x88)
    body_color = RGBColor(0x1A, 0x1A, 0x1A)

    valid_book_id = _validate_positive_int(book_id, "book_id")
    scrape_root = Path(scrape_dir).resolve()
    book_dir = _resolve_within(scrape_root, scrape_root / str(valid_book_id))
    out_dir = Path(docx_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = read_json_safe(book_dir / "meta.json") or {}
    display_title = (title or str(meta.get("title", ""))).strip() or f"{labels['default_title']} {format_digits(book_id, lang)}"
    safe_slug = slugify_name(slug or str(meta.get("slug", "")) or display_title, f"book_{book_id}")

    page_files = sorted(book_dir.glob("[0-9]*.json")) if book_dir.exists() else []
    records = [r for r in (read_json_safe(p) for p in page_files) if r is not None]
    pages_total = max(len(records), int(meta.get("pages_total", 0) or 0))
    doc_date = format_doc_date(lang)

    doc = Document()

    normal_style = doc.styles["Normal"]
    normal_style.font.name = font_name
    normal_style.font.size = Pt(13)
    normal_style.paragraph_format.space_before = Pt(0)
    normal_style.paragraph_format.space_after = Pt(0)

    section = doc.sections[0]
    if page_size == "A4":
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
    else:
        section.page_width = Cm(14.8)
        section.page_height = Cm(21.0)

    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)
    section.different_first_page_header_footer = True

    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _set_paragraph_rtl(header_p)
    _set_paragraph_bottom_border(header_p, color="CCCCCC", sz="4")
    h_run = header_p.add_run(display_title)
    _set_run_font_rtl(h_run, font_name, 9, muted_color, italic=True)

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_paragraph_rtl(footer_p)
    f_prefix = footer_p.add_run(f"{labels['page']} ")
    _set_run_font_rtl(f_prefix, font_name, 9, muted_color)
    _add_field(footer_p, "PAGE", format_digits(1, lang), font_name, 9, muted_color)

    cover_spacer = doc.add_paragraph()
    _set_paragraph_rtl(cover_spacer)
    cover_spacer.paragraph_format.space_before = Pt(90)

    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_paragraph_rtl(title_p)
    title_p.paragraph_format.space_after = Pt(16)
    t_run = title_p.add_run(display_title)
    _set_run_font_rtl(t_run, font_name, 28, heading_color, bold=True)

    ornament_p = doc.add_paragraph()
    ornament_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_paragraph_rtl(ornament_p)
    ornament_p.paragraph_format.space_after = Pt(42)
    o_run = ornament_p.add_run("❖")
    _set_run_font_rtl(o_run, font_name, 18, heading_color)

    meta_rows = [
        f"{labels['book_id']}: {format_digits(book_id, lang)}",
        f"{labels['pages_total']}: {format_digits(pages_total, lang)}",
        labels["source"],
        f"{labels['date']}: {doc_date}",
    ]
    for row in meta_rows:
        mp = doc.add_paragraph()
        mp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_paragraph_rtl(mp)
        mp.paragraph_format.space_after = Pt(4)
        mr = mp.add_run(row)
        _set_run_font_rtl(mr, font_name, 11, muted_color)

    doc.add_page_break()

    toc_title = doc.add_paragraph()
    toc_title.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _set_paragraph_rtl(toc_title)
    _set_paragraph_bottom_border(toc_title, color="8B0000", sz="6")
    toc_title.paragraph_format.space_after = Pt(12)
    tt_run = toc_title.add_run(labels["toc"])
    _set_run_font_rtl(tt_run, font_name, 15, heading_color, bold=True)

    toc_p = doc.add_paragraph()
    toc_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _set_paragraph_rtl(toc_p)
    _add_field(
        toc_p,
        'TOC \\o "1-2" \\h \\z \\u',
        labels["toc_hint"],
        font_name,
        11,
        muted_color,
    )

    doc.add_page_break()

    merged_lines: list[tuple[str, str]] = []
    total_records = len(records)
    for idx, rec in enumerate(records, start=1):
        status = rec.get("status")
        text = str(rec.get("text", "") or "")
        if status != "ok":
            err_msg = str(rec.get("error", ""))
            merged_lines.append(("error", f"[{labels['err_prefix']}: {err_msg}]"))
        elif not text.strip() or rec.get("kind") == "image_or_empty":
            merged_lines.append(("empty", labels["empty"]))
        else:
            for line in text.splitlines():
                cleaned = line.strip()
                if cleaned:
                    merged_lines.append(("text", cleaned))

        if progress_callback and (idx % 10 == 0 or idx == total_records):
            progress_callback(f"Word {format_digits(book_id, lang)}: {format_digits(idx, lang)} / {format_digits(total_records, lang)}")

    for kind, content in merged_lines:
        bp = doc.add_paragraph()
        _set_paragraph_rtl(bp)
        bp.paragraph_format.space_before = Pt(0)
        bp.paragraph_format.space_after = Pt(0)
        bp.paragraph_format.line_spacing = 1.0
        if kind == "error":
            bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            br = bp.add_run(content)
            _set_run_font_rtl(br, font_name, 12, error_color, italic=True)
        elif kind == "empty":
            bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            br = bp.add_run(content)
            _set_run_font_rtl(br, font_name, 12, empty_color, italic=True)
        else:
            bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            br = bp.add_run(content)
            _set_run_font_rtl(br, font_name, 13, body_color)

    doc.add_page_break()

    colophon_title = doc.add_paragraph()
    colophon_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_paragraph_rtl(colophon_title)
    _set_paragraph_bottom_border(colophon_title, color="8B0000", sz="6")
    colophon_title.paragraph_format.space_before = Pt(48)
    colophon_title.paragraph_format.space_after = Pt(18)
    ct_run = colophon_title.add_run(labels["colophon"])
    _set_run_font_rtl(ct_run, font_name, 15, heading_color, bold=True)

    colophon_items = [
        f"{labels['title_label']}: {display_title}",
        f"{labels['book_id']}: {format_digits(book_id, lang)}",
        f"{labels['pages_total']}: {format_digits(pages_total, lang)}",
        f"{labels['page_size']}: {page_size}",
        f"{labels['font']}: {font_name}",
        f"{labels['date']}: {doc_date}",
        labels["generated_by"],
    ]
    for item in colophon_items:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_paragraph_rtl(cp)
        cp.paragraph_format.space_after = Pt(6)
        cr = cp.add_run(item)
        _set_run_font_rtl(cr, font_name, 11, muted_color)

    notice_p = doc.add_paragraph()
    notice_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_paragraph_rtl(notice_p)
    notice_p.paragraph_format.space_before = Pt(24)
    nr = notice_p.add_run(labels["copyright"])
    _set_run_font_rtl(nr, font_name, 10, muted_color, italic=True)

    output_path = _resolve_within(out_dir, out_dir / f"{valid_book_id}_{safe_slug}.docx")
    tmp_path = output_path.with_suffix(".docx.tmp")
    try:
        doc.save(str(tmp_path))
        os.replace(tmp_path, output_path)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise
    return output_path


def merge_text(
    book_id: int,
    slug: str,
    title: str,
    scrape_dir: str | Path,
    merged_dir: str | Path,
) -> Path:
    valid_book_id = _validate_positive_int(book_id, "book_id")
    scrape_root = Path(scrape_dir).resolve()
    book_dir = _resolve_within(scrape_root, scrape_root / str(valid_book_id))
    out_dir = Path(merged_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = read_json_safe(book_dir / "meta.json") or {}
    display_title = (title or str(meta.get("title", ""))).strip() or f"کتاب {fa_digits(valid_book_id)}"
    safe_slug = slugify_name(slug or str(meta.get("slug", "")) or display_title, f"book_{valid_book_id}")

    lines: list[str] = []
    page_files = sorted(book_dir.glob("[0-9]*.json")) if book_dir.exists() else []
    for pf in page_files:
        rec = read_json_safe(pf)
        if not rec:
            continue
        if rec.get("status") != "ok":
            continue
        txt = str(rec.get("text", "") or "")
        for line in txt.splitlines():
            cleaned = line.strip()
            if cleaned:
                lines.append(cleaned)

    output_path = _resolve_within(out_dir, out_dir / f"{valid_book_id}_{safe_slug}.txt")
    tmp_path = output_path.with_suffix(".txt.tmp")
    try:
        tmp_path.write_text("\n".join(lines), encoding="utf-8")
        os.replace(tmp_path, output_path)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise
    return output_path
