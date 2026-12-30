from __future__ import annotations

import os
import subprocess
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path

import flet as ft

from core import build_docx, format_digits, scrape_book, slugify_name
from state import StateManager

TRANSLATIONS: dict[str, dict] = {
    "fa": {
        "rtl": True,
        "app_title": "مخطوطه — دانلودر کتاب‌های ablibrary",
        "tab_main": "صفحهٔ اصلی",
        "tab_settings": "تنظیمات",
        "url_label": "نشانی کتاب در ablibrary.net",
        "add": "افزودن",
        "start_all": "شروع دانلود",
        "stop_all": "توقف",
        "open_output": "باز کردن پوشهٔ خروجی",
        "live_log": "گزارش زنده",
        "empty_title": "هنوز کتابی به فهرست اضافه نشده است.",
        "empty_hint": "نشانی یک کتاب از سایت ablibrary.net را وارد کنید و دکمهٔ افزودن را بزنید.",
        "book_prefix": "کتاب",
        "id_label": "شناسه",
        "of_pages": "از",
        "page_word": "صفحه",
        "rebuild_word": "ساخت مجدد Word",
        "delete_tip": "حذف کتاب",
        "summary_total": "کل کتاب‌ها",
        "summary_done": "تکمیل‌شده",
        "summary_pages": "مجموع صفحات دانلودشده",
        "resume_note": "ذخیرهٔ خودکار وضعیت و ادامهٔ امن",
        "settings_title": "تنظیمات دانلود و تولید فایل Word",
        "language_label": "زبان برنامه",
        "delay_label": "فاصلهٔ بین صفحات (ثانیه)",
        "font_label": "نام فونت Word",
        "page_size_label": "اندازهٔ صفحه",
        "concurrency_label": "سقف دانلود همزمان",
        "books_suffix": "کتاب",
        "retries_label": "تعداد تلاش مجدد",
        "output_dir_label": "پوشهٔ خروجی (خالی = کنار برنامه)",
        "choose_folder": "انتخاب پوشه",
        "save_settings": "ذخیرهٔ تنظیمات",
        "settings_saved": "تنظیمات با موفقیت ذخیره شد.",
        "settings_invalid": "مقادیر عددی را به‌درستی وارد کنید.",
        "font_note": "برای نمایش صحیح متون فارسی و عربی در فایل Word، لطفاً فونت B Nazanin را روی سیستم خود نصب کنید.",
        "invalid_url": "نشانی واردشده معتبر نیست. مثال: https://ablibrary.net/book_content/b/17696/1?lang=ar",
        "duplicate_url": "کتاب {id} قبلاً در فهرست افزوده شده است.",
        "added_url": "کتاب {id} با موفقیت افزوده شد.",
        "list_empty": "فهرست کتاب‌ها خالی است.",
        "stop_first": "ابتدا دانلود را متوقف کنید، سپس کتاب را حذف نمایید.",
        "removed_book": "کتاب {id} از فهرست حذف شد.",
        "all_done": "همهٔ کتاب‌های فهرست قبلاً تکمیل شده‌اند.",
        "started_batch": "دانلود {count} کتاب با سقف همزمانی {limit} آغاز شد.",
        "stop_sent": "درخواست توقف برای همهٔ دانلودها ارسال شد...",
        "folder_opened": "پوشهٔ خروجی باز شد: {path}",
        "folder_error": "امکان باز کردن پوشه وجود ندارد: {err}",
        "word_start": "آغاز ساخت مجدد فایل Word برای کتاب {id}...",
        "word_done": "فایل Word آماده است: {name}",
        "word_error": "خطا در ساخت فایل Word کتاب {id}: {err}",
        "no_ok_pages": "هیچ صفحهٔ سالمی برای کتاب {id} دریافت نشد.",
        "unexpected_error": "خطای غیرمنتظره در کتاب {id}: {err}",
        "ready": "برنامهٔ مخطوطه آماده است.",
        "status": {
            "idle": "آماده",
            "running": "در حال دانلود",
            "done": "تکمیل شده",
            "error": "خطا",
            "stopped": "متوقف‌شده",
        },
        "a5_label": "A5 (۱۴٫۸ × ۲۱ سانتی‌متر)",
        "a4_label": "A4 (۲۱ × ۲۹٫۷ سانتی‌متر)",
    },
    "ar": {
        "rtl": True,
        "app_title": "مخطوطه — محمّل كتب ablibrary",
        "tab_main": "الصفحة الرئيسية",
        "tab_settings": "الإعدادات",
        "url_label": "رابط الكتاب في ablibrary.net",
        "add": "إضافة",
        "start_all": "بدء التحميل",
        "stop_all": "إيقاف",
        "open_output": "فتح مجلد الإخراج",
        "live_log": "السجل المباشر",
        "empty_title": "لم يُضف أي كتاب إلى القائمة بعد.",
        "empty_hint": "أدخل رابط كتاب من موقع ablibrary.net ثم اضغط إضافة.",
        "book_prefix": "كتاب",
        "id_label": "المعرّف",
        "of_pages": "من",
        "page_word": "صفحة",
        "rebuild_word": "إعادة إنشاء Word",
        "delete_tip": "حذف الكتاب",
        "summary_total": "إجمالي الكتب",
        "summary_done": "المكتملة",
        "summary_pages": "مجموع الصفحات المحمّلة",
        "resume_note": "حفظ تلقائي واستكمال آمن",
        "settings_title": "إعدادات التحميل وإنشاء ملف Word",
        "language_label": "لغة التطبيق",
        "delay_label": "الفاصل بين الصفحات (ثانية)",
        "font_label": "اسم خط Word",
        "page_size_label": "حجم الصفحة",
        "concurrency_label": "الحد الأقصى للتحميل المتزامن",
        "books_suffix": "كتب",
        "retries_label": "عدد المحاولات",
        "output_dir_label": "مجلد الإخراج (فارغ = بجانب التطبيق)",
        "choose_folder": "اختيار مجلد",
        "save_settings": "حفظ الإعدادات",
        "settings_saved": "تم حفظ الإعدادات بنجاح.",
        "settings_invalid": "يرجى إدخال قيم رقمية صحيحة.",
        "font_note": "لعرض النصوص العربية والفارسية بشكل صحيح في Word، يرجى تثبيت خط B Nazanin.",
        "invalid_url": "الرابط غير صالح. مثال: https://ablibrary.net/book_content/b/17696/1?lang=ar",
        "duplicate_url": "الكتاب {id} مضاف مسبقاً إلى القائمة.",
        "added_url": "تمت إضافة الكتاب {id} بنجاح.",
        "list_empty": "قائمة الكتب فارغة.",
        "stop_first": "أوقف التحميل أولاً قبل حذف الكتاب.",
        "removed_book": "تم حذف الكتاب {id} من القائمة.",
        "all_done": "جميع الكتب في القائمة مكتملة مسبقاً.",
        "started_batch": "بدأ تحميل {count} كتاب بحد تزامن {limit}.",
        "stop_sent": "تم إرسال طلب إيقاف لجميع التحميلات...",
        "folder_opened": "تم فتح مجلد الإخراج: {path}",
        "folder_error": "تعذّر فتح المجلد: {err}",
        "word_start": "بدء إعادة إنشاء ملف Word للكتاب {id}...",
        "word_done": "ملف Word جاهز: {name}",
        "word_error": "خطأ في إنشاء Word للكتاب {id}: {err}",
        "no_ok_pages": "لم يتم استلام أي صفحة سليمة للكتاب {id}.",
        "unexpected_error": "خطأ غير متوقع في الكتاب {id}: {err}",
        "ready": "تطبيق مخطوطه جاهز.",
        "status": {
            "idle": "جاهز",
            "running": "جارٍ التحميل",
            "done": "مكتمل",
            "error": "خطأ",
            "stopped": "متوقف",
        },
        "a5_label": "A5 (١٤٫٨ × ٢١ سم)",
        "a4_label": "A4 (٢١ × ٢٩٫٧ سم)",
    },
    "en": {
        "rtl": False,
        "app_title": "Maxtoota (مخطوطه) — ablibrary Downloader",
        "tab_main": "Home",
        "tab_settings": "Settings",
        "url_label": "Book URL on ablibrary.net",
        "add": "Add",
        "start_all": "Start Download",
        "stop_all": "Stop",
        "open_output": "Open Output Folder",
        "live_log": "Live Log",
        "empty_title": "No books added yet.",
        "empty_hint": "Paste a book URL from ablibrary.net above and click Add.",
        "book_prefix": "Book",
        "id_label": "ID",
        "of_pages": "of",
        "page_word": "pages",
        "rebuild_word": "Rebuild Word",
        "delete_tip": "Remove book",
        "summary_total": "Total books",
        "summary_done": "Completed",
        "summary_pages": "Total pages downloaded",
        "resume_note": "Auto-saved and resume-safe",
        "settings_title": "Download & Word Export Settings",
        "language_label": "App Language",
        "delay_label": "Delay between pages (seconds)",
        "font_label": "Word Font Name",
        "page_size_label": "Page Size",
        "concurrency_label": "Max Concurrent Downloads",
        "books_suffix": "books",
        "retries_label": "Max Retries",
        "output_dir_label": "Output Folder (empty = next to app)",
        "choose_folder": "Browse",
        "save_settings": "Save Settings",
        "settings_saved": "Settings saved successfully.",
        "settings_invalid": "Please enter valid numeric values.",
        "font_note": "Install the B Nazanin font on your system for accurate Persian/Arabic rendering in Word.",
        "invalid_url": "Invalid URL. Example: https://ablibrary.net/book_content/b/17696/1?lang=ar",
        "duplicate_url": "Book {id} is already in the queue.",
        "added_url": "Book {id} added successfully.",
        "list_empty": "The book queue is empty.",
        "stop_first": "Stop the download before deleting this book.",
        "removed_book": "Book {id} removed from the list.",
        "all_done": "All books in the list are already completed.",
        "started_batch": "Started downloading {count} book(s) (concurrency: {limit}).",
        "stop_sent": "Stop signal sent to all active downloads...",
        "folder_opened": "Opened output folder: {path}",
        "folder_error": "Unable to open folder: {err}",
        "word_start": "Rebuilding Word document for book {id}...",
        "word_done": "Word file ready: {name}",
        "word_error": "Word build failed for book {id}: {err}",
        "no_ok_pages": "No healthy pages downloaded for book {id}.",
        "unexpected_error": "Unexpected error for book {id}: {err}",
        "ready": "Maxtoota is ready.",
        "status": {
            "idle": "Idle",
            "running": "Downloading",
            "done": "Done",
            "error": "Error",
            "stopped": "Stopped",
        },
        "a5_label": "A5 (14.8 x 21 cm)",
        "a4_label": "A4 (21 x 29.7 cm)",
    },
    "he": {
        "rtl": True,
        "app_title": "مخطوطه (maxtoota) — הורדת ספרים מ-ablibrary",
        "tab_main": "ראשי",
        "tab_settings": "הגדרות",
        "url_label": "קישור לספר ב-ablibrary.net",
        "add": "הוספה",
        "start_all": "התחל הורדה",
        "stop_all": "עצור",
        "open_output": "פתח תיקיית פלט",
        "live_log": "יומן חי",
        "empty_title": "עדיין לא נוספו ספרים לרשימה.",
        "empty_hint": "הדביקו קישור לספר מ-ablibrary.net ולחצו הוספה.",
        "book_prefix": "ספר",
        "id_label": "מזהה",
        "of_pages": "מתוך",
        "page_word": "עמודים",
        "rebuild_word": "בנייה מחדש של Word",
        "delete_tip": "מחק ספר",
        "summary_total": "סה״כ ספרים",
        "summary_done": "הושלמו",
        "summary_pages": "סה״כ עמודים שהורדו",
        "resume_note": "שמירה אוטומטית והמשך בטוח",
        "settings_title": "הגדרות הורדה ויצירת קובץ Word",
        "language_label": "שפת הממשק",
        "delay_label": "השהיה בין עמודים (שניות)",
        "font_label": "שם גופן Word",
        "page_size_label": "גודל עמוד",
        "concurrency_label": "מגבלת הורדות מקבילות",
        "books_suffix": "ספרים",
        "retries_label": "מספר ניסיונות חוזרים",
        "output_dir_label": "תיקיית פלט (ריק = ליד התוכנה)",
        "choose_folder": "בחירת תיקייה",
        "save_settings": "שמירת הגדרות",
        "settings_saved": "ההגדרות נשמרו בהצלחה.",
        "settings_invalid": "יש להזין ערכים מספריים תקינים.",
        "font_note": "להצגה תקינה של פרסית וערבית ב-Word, יש להתקין את הגופן B Nazanin.",
        "invalid_url": "כתובת לא תקינה. דוגמה: https://ablibrary.net/book_content/b/17696/1?lang=ar",
        "duplicate_url": "ספר {id} כבר נמצא ברשימה.",
        "added_url": "ספר {id} נוסף בהצלחה.",
        "list_empty": "רשימת הספרים ריקה.",
        "stop_first": "עצרו את ההורדה לפני מחיקת הספר.",
        "removed_book": "ספר {id} הוסר מהרשימה.",
        "all_done": "כל הספרים ברשימה כבר הושלמו.",
        "started_batch": "הורדת {count} ספרים החלה (מקביליות: {limit}).",
        "stop_sent": "נשלחה בקשת עצירה לכל ההורדות...",
        "folder_opened": "תיקיית הפלט נפתחה: {path}",
        "folder_error": "לא ניתן לפתוח את התיקייה: {err}",
        "word_start": "בונה מחדש קובץ Word עבור ספר {id}...",
        "word_done": "קובץ Word מוכן: {name}",
        "word_error": "שגיאה ביצירת Word עבור ספר {id}: {err}",
        "no_ok_pages": "לא התקבלו עמודים תקינים עבור ספר {id}.",
        "unexpected_error": "שגיאה לא צפויה בספר {id}: {err}",
        "ready": "مخطوطه מוכנה לעבודה.",
        "status": {
            "idle": "מוכן",
            "running": "מוריד",
            "done": "הושלם",
            "error": "שגיאה",
            "stopped": "נעצר",
        },
        "a5_label": "A5 (14.8 × 21 ס״מ)",
        "a4_label": "A4 (21 × 29.7 ס״מ)",
    },
}

STATUS_COLORS = {
    "idle": (ft.Colors.BLUE_GREY_700, ft.Colors.BLUE_GREY_50),
    "running": (ft.Colors.BLUE_800, ft.Colors.BLUE_50),
    "done": (ft.Colors.GREEN_800, ft.Colors.GREEN_50),
    "error": (ft.Colors.RED_800, ft.Colors.RED_50),
    "stopped": (ft.Colors.AMBER_900, ft.Colors.AMBER_50),
}

LANGUAGE_OPTIONS = [
    ("fa", "فارسی"),
    ("ar", "العربية"),
    ("en", "English"),
    ("he", "עברית"),
]


def resolve_data_dir(app_dir: Path) -> Path:
    storage_env = os.environ.get("FLET_APP_STORAGE_DATA", "").strip()
    if storage_env:
        target = Path(storage_env).resolve()
        target.mkdir(parents=True, exist_ok=True)
        return target
    try:
        probe = app_dir / ".write_check"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return app_dir.resolve()
    except OSError:
        fallback = Path.home() / "Maxtoota"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback.resolve()


def resolve_output_base(app_dir: Path, settings: dict) -> Path:
    custom = str(settings.get("output_dir", "") or "").replace("\x00", "").strip()
    if custom:
        return Path(custom).resolve()
    return app_dir.resolve()


def open_folder(path: Path) -> tuple[bool, str]:
    try:
        resolved = path.resolve()
        resolved.mkdir(parents=True, exist_ok=True)
        if not resolved.is_dir():
            return False, str(resolved)
        if sys.platform.startswith("win"):
            os.startfile(str(resolved))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "--", str(resolved)])
        else:
            subprocess.Popen(["xdg-open", str(resolved)])
        return True, str(resolved)
    except Exception as exc:
        return False, str(exc)


def _build_app(page: ft.Page) -> None:
    app_dir = Path(__file__).resolve().parent
    data_dir = resolve_data_dir(app_dir)
    state = StateManager(data_dir / "state.json")
    initial_settings = state.get_settings()
    current_lang = str(initial_settings.get("language", "fa"))
    if current_lang not in TRANSLATIONS:
        current_lang = "fa"

    def tr(key: str) -> str:
        return TRANSLATIONS[current_lang][key]

    def is_rtl() -> bool:
        return bool(TRANSLATIONS[current_lang]["rtl"])

    is_desktop = page.platform in (
        ft.PagePlatform.WINDOWS,
        ft.PagePlatform.LINUX,
        ft.PagePlatform.MACOS,
    )
    if is_desktop:
        try:
            ico_path = app_dir / "assets" / "icon.ico"
            png_path = app_dir / "assets" / "icon.png"
            if ico_path.exists():
                page.window.icon = str(ico_path)
            elif png_path.exists():
                page.window.icon = str(png_path)
            page.window.width = 1040
            page.window.height = 780
            page.window.min_width = 760
            page.window.min_height = 560
        except Exception:
            pass

    page.title = tr("app_title")
    page.rtl = is_rtl()
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = ft.Colors.GREY_50

    stop_event = threading.Event()
    active_lock = threading.Lock()
    active_threads: list[threading.Thread] = []
    running_ids: set[int] = set()
    log_lines: list[str] = []

    header_title = ft.Text(
        tr("app_title"),
        size=17,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
    )

    header_lang_dropdown = ft.Dropdown(
        value=current_lang,
        options=[ft.dropdown.Option(code, label) for code, label in LANGUAGE_OPTIONS],
        width=128,
        dense=True,
        bgcolor=ft.Colors.WHITE,
        content_padding=ft.padding.symmetric(horizontal=10, vertical=4),
    )

    url_input = ft.TextField(
        label=tr("url_label"),
        hint_text="https://ablibrary.net/book_content/b/17696/1?lang=ar",
        expand=True,
        text_align=ft.TextAlign.LEFT,
        rtl=False,
        border_radius=8,
        dense=True,
        bgcolor=ft.Colors.WHITE,
    )

    add_btn = ft.ElevatedButton(
        text=tr("add"),
        icon=ft.Icons.ADD,
        bgcolor=ft.Colors.RED_900,
        color=ft.Colors.WHITE,
        height=44,
    )

    start_btn = ft.ElevatedButton(
        text=tr("start_all"),
        icon=ft.Icons.PLAY_ARROW,
        bgcolor=ft.Colors.GREEN_800,
        color=ft.Colors.WHITE,
    )

    stop_btn = ft.OutlinedButton(text=tr("stop_all"), icon=ft.Icons.STOP)

    open_btn = ft.OutlinedButton(text=tr("open_output"), icon=ft.Icons.FOLDER_OPEN)

    feedback_text = ft.Text("", size=12, color=ft.Colors.RED_700)
    books_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    log_title_text = ft.Text(tr("live_log"), size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_700)
    log_view = ft.ListView(expand=True, spacing=2, auto_scroll=True, padding=10)
    status_summary = ft.Text("", size=12, color=ft.Colors.BLUE_GREY_800, weight=ft.FontWeight.W_500)
    resume_note_text = ft.Text(tr("resume_note"), size=11, color=ft.Colors.BLUE_GREY_600)

    def safe_update() -> None:
        try:
            page.update()
        except Exception:
            pass

    def append_log(message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{format_digits(stamp, current_lang)}] {message}"
        with active_lock:
            log_lines.append(line)
            if len(log_lines) > 100:
                del log_lines[:-100]
            snapshot = list(log_lines)
        log_view.controls = [
            ft.Text(item, size=12, color=ft.Colors.BLUE_GREY_900, selectable=True)
            for item in snapshot
        ]
        safe_update()

    def refresh_summary() -> None:
        books = state.get_books()
        total_books = len(books)
        total_pages = sum(int(b.get("pages_ok", 0) or 0) for b in books)
        done_count = sum(1 for b in books if b.get("status") == "done")
        status_summary.value = (
            f"{tr('summary_total')}: {format_digits(total_books, current_lang)}   |   "
            f"{tr('summary_done')}: {format_digits(done_count, current_lang)}   |   "
            f"{tr('summary_pages')}: {format_digits(total_pages, current_lang)}"
        )

    def regenerate_docx_worker(book: dict) -> None:
        book_id = int(book["book_id"])
        settings = state.get_settings()
        base = resolve_output_base(data_dir, settings)
        scrape_dir = base / "scrape_output"
        docx_dir = base / "docx_output"
        title = str(book.get("title", "") or "").strip() or f"{tr('book_prefix')} {format_digits(book_id, current_lang)}"
        slug = slugify_name(str(book.get("slug", "") or title), f"book_{book_id}")
        append_log(tr("word_start").format(id=format_digits(book_id, current_lang)))
        try:
            out_path = build_docx(
                book_id=book_id,
                slug=slug,
                title=title,
                scrape_dir=scrape_dir,
                docx_dir=docx_dir,
                settings=settings,
                progress_callback=append_log,
            )
            state.update_book_progress(
                book_id,
                int(book.get("pages_ok", 0)),
                int(book.get("pages_total", 0)),
                title=title,
                docx_path=str(out_path),
            )
            append_log(tr("word_done").format(name=out_path.name))
        except Exception as exc:
            append_log(tr("word_error").format(id=format_digits(book_id, current_lang), err=exc))
        render_books()

    def build_book_card(book: dict) -> ft.Container:
        book_id = int(book["book_id"])
        title = str(book.get("title", "") or "").strip() or f"{tr('book_prefix')} {format_digits(book_id, current_lang)}"
        status_key = str(book.get("status", "idle"))
        status_label = TRANSLATIONS[current_lang]["status"].get(status_key, status_key)
        fg, bg = STATUS_COLORS.get(status_key, STATUS_COLORS["idle"])
        pages_ok = int(book.get("pages_ok", 0) or 0)
        pages_total = int(book.get("pages_total", 0) or 0)
        ratio = max(0.0, min(1.0, (pages_ok / pages_total) if pages_total > 0 else 0.0))
        pct = int(round(ratio * 100))

        def on_delete(_e) -> None:
            with active_lock:
                if book_id in running_ids:
                    feedback_text.value = tr("stop_first")
                    feedback_text.color = ft.Colors.RED_700
                    safe_update()
                    return
            state.remove_book(book_id)
            append_log(tr("removed_book").format(id=format_digits(book_id, current_lang)))
            render_books()

        def on_rebuild(_e) -> None:
            threading.Thread(target=regenerate_docx_worker, args=(dict(book),), daemon=True).start()

        actions: list[ft.Control] = []
        if status_key == "done":
            actions.append(
                ft.OutlinedButton(
                    text=tr("rebuild_word"),
                    icon=ft.Icons.DESCRIPTION_OUTLINED,
                    on_click=on_rebuild,
                )
            )
        actions.append(
            ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                icon_color=ft.Colors.RED_700,
                tooltip=tr("delete_tip"),
                on_click=on_delete,
            )
        )

        badge = ft.Container(
            content=ft.Text(status_label, size=11, color=fg, weight=ft.FontWeight.BOLD),
            bgcolor=bg,
            border_radius=6,
            padding=ft.padding.symmetric(horizontal=10, vertical=4),
        )

        return ft.Container(
            bgcolor=ft.Colors.WHITE,
            border=ft.border.all(1, ft.Colors.BLUE_GREY_100),
            border_radius=10,
            padding=14,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=10,
                                expand=True,
                                controls=[
                                    ft.Icon(ft.Icons.MENU_BOOK_OUTLINED, color=ft.Colors.RED_900, size=20),
                                    ft.Column(
                                        spacing=2,
                                        expand=True,
                                        controls=[
                                            ft.Text(
                                                title,
                                                size=14,
                                                weight=ft.FontWeight.W_600,
                                                color=ft.Colors.BLUE_GREY_900,
                                                max_lines=1,
                                                overflow=ft.TextOverflow.ELLIPSIS,
                                            ),
                                            ft.Text(
                                                f"{tr('id_label')}: {format_digits(book_id, current_lang)}  ·  "
                                                f"{format_digits(pages_ok, current_lang)} {tr('of_pages')} "
                                                f"{format_digits(pages_total, current_lang)} {tr('page_word')} "
                                                f"({format_digits(pct, current_lang)}%)",
                                                size=12,
                                                color=ft.Colors.BLUE_GREY_600,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(spacing=8, controls=[badge, *actions]),
                        ],
                    ),
                    ft.ProgressBar(
                        value=ratio,
                        height=6,
                        color=ft.Colors.GREEN_700 if status_key == "done" else ft.Colors.RED_900,
                        bgcolor=ft.Colors.BLUE_GREY_50,
                        border_radius=4,
                    ),
                ],
            ),
        )

    def render_books() -> None:
        books = state.get_books()
        if not books:
            books_list.controls = [
                ft.Container(
                    padding=32,
                    alignment=ft.alignment.center,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(1, ft.Colors.BLUE_GREY_100),
                    border_radius=10,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.LIBRARY_BOOKS_OUTLINED, size=40, color=ft.Colors.BLUE_GREY_300),
                            ft.Text(tr("empty_title"), size=14, weight=ft.FontWeight.W_500, color=ft.Colors.BLUE_GREY_700),
                            ft.Text(tr("empty_hint"), size=12, color=ft.Colors.BLUE_GREY_500),
                        ],
                    ),
                )
            ]
        else:
            books_list.controls = [build_book_card(b) for b in books]
        refresh_summary()
        safe_update()

    def on_add_click(_e) -> None:
        ok, code, book = state.add_book(url_input.value or "")
        if not ok:
            if code == "invalid_url":
                msg = tr("invalid_url")
            elif code.startswith("duplicate:"):
                msg = tr("duplicate_url").format(id=code.split(":", 1)[1])
            else:
                msg = tr("invalid_url")
            feedback_text.value = msg
            feedback_text.color = ft.Colors.RED_700
            safe_update()
            return
        bid = format_digits(book["book_id"], current_lang) if book else ""
        msg = tr("added_url").format(id=bid)
        feedback_text.value = msg
        feedback_text.color = ft.Colors.GREEN_800
        url_input.value = ""
        append_log(msg)
        render_books()

    def on_progress(book_id: int, ok_count: int, total_count: int, active_title: str) -> None:
        state.update_book_progress(book_id, ok_count, total_count, title=active_title or None)
        render_books()

    def run_book_task(book: dict, semaphore: threading.Semaphore, settings: dict) -> None:
        book_id = int(book["book_id"])
        base = resolve_output_base(data_dir, settings)
        scrape_dir = base / "scrape_output"
        docx_dir = base / "docx_output"

        acquired = False
        try:
            while not stop_event.is_set():
                if semaphore.acquire(timeout=0.3):
                    acquired = True
                    break
            if not acquired or stop_event.is_set():
                state.update_status(book_id, "stopped")
                render_books()
                return

            state.update_status(book_id, "running")
            render_books()

            meta = scrape_book(
                book_id=book_id,
                slug=str(book.get("slug", "") or f"book_{book_id}"),
                title=str(book.get("title", "") or ""),
                start_page=int(book.get("start_page", 1) or 1),
                output_dir=scrape_dir,
                progress_callback=on_progress,
                log_callback=append_log,
                stop_event=stop_event,
                settings=settings,
            )

            if stop_event.is_set():
                state.update_status(book_id, "stopped")
                render_books()
                return

            final_title = str(meta.get("title", "") or f"{tr('book_prefix')} {format_digits(book_id, current_lang)}")
            final_slug = str(meta.get("slug", "") or f"book_{book_id}")
            if meta.get("pages_ok", 0) > 0:
                docx_path = build_docx(
                    book_id=book_id,
                    slug=final_slug,
                    title=final_title,
                    scrape_dir=scrape_dir,
                    docx_dir=docx_dir,
                    settings=settings,
                    progress_callback=append_log,
                )
                state.update_book_progress(
                    book_id,
                    int(meta.get("pages_ok", 0)),
                    int(meta.get("pages_total", 0)),
                    title=final_title,
                    docx_path=str(docx_path),
                )
                state.update_status(book_id, "done")
                append_log(tr("word_done").format(name=docx_path.name))
            else:
                state.update_status(book_id, "error")
                append_log(tr("no_ok_pages").format(id=format_digits(book_id, current_lang)))
        except Exception as exc:
            state.update_status(book_id, "error")
            append_log(tr("unexpected_error").format(id=format_digits(book_id, current_lang), err=exc))
        finally:
            if acquired:
                semaphore.release()
            with active_lock:
                running_ids.discard(book_id)
            render_books()

    def on_start_all(_e) -> None:
        books = state.get_books()
        if not books:
            feedback_text.value = tr("list_empty")
            feedback_text.color = ft.Colors.RED_700
            safe_update()
            return

        pending = [b for b in books if b.get("status") != "done"]
        if not pending:
            append_log(tr("all_done"))
            return

        stop_event.clear()
        settings = state.get_settings()
        max_concurrent = max(1, min(8, int(settings.get("max_concurrent", 4) or 4)))
        semaphore = threading.Semaphore(max_concurrent)
        feedback_text.value = ""

        started = 0
        with active_lock:
            for book in pending:
                bid = int(book["book_id"])
                if bid in running_ids:
                    continue
                running_ids.add(bid)
                worker = threading.Thread(target=run_book_task, args=(dict(book), semaphore, settings), daemon=True)
                active_threads.append(worker)
                worker.start()
                started += 1

        if started > 0:
            append_log(
                tr("started_batch").format(
                    count=format_digits(started, current_lang),
                    limit=format_digits(max_concurrent, current_lang),
                )
            )

    def on_stop_all(_e) -> None:
        stop_event.set()
        append_log(tr("stop_sent"))

    def on_open_output(_e) -> None:
        settings = state.get_settings()
        base = resolve_output_base(data_dir, settings)
        ok, detail = open_folder(base / "docx_output")
        if ok:
            append_log(tr("folder_opened").format(path=detail))
        else:
            msg = tr("folder_error").format(err=detail)
            append_log(msg)
            feedback_text.value = msg
            feedback_text.color = ft.Colors.RED_700
            safe_update()

    add_btn.on_click = on_add_click
    start_btn.on_click = on_start_all
    stop_btn.on_click = on_stop_all
    open_btn.on_click = on_open_output

    settings_heading = ft.Text(tr("settings_title"), size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900)
    settings_lang_dropdown = ft.Dropdown(
        label=tr("language_label"),
        value=current_lang,
        options=[ft.dropdown.Option(code, label) for code, label in LANGUAGE_OPTIONS],
        bgcolor=ft.Colors.WHITE,
    )
    delay_field = ft.TextField(
        label=tr("delay_label"),
        value=str(initial_settings.get("delay", 1.5)),
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=8,
        bgcolor=ft.Colors.WHITE,
    )
    font_field = ft.TextField(
        label=tr("font_label"),
        value=str(initial_settings.get("font_name", "B Nazanin")),
        border_radius=8,
        bgcolor=ft.Colors.WHITE,
    )
    page_size_dropdown = ft.Dropdown(
        label=tr("page_size_label"),
        value=str(initial_settings.get("page_size", "A5")).upper(),
        options=[
            ft.dropdown.Option("A5", tr("a5_label")),
            ft.dropdown.Option("A4", tr("a4_label")),
        ],
        bgcolor=ft.Colors.WHITE,
    )
    concurrency_dropdown = ft.Dropdown(
        label=tr("concurrency_label"),
        value=str(max(1, min(8, int(initial_settings.get("max_concurrent", 4))))),
        options=[ft.dropdown.Option(str(i), f"{format_digits(i, current_lang)} {tr('books_suffix')}") for i in range(1, 9)],
        bgcolor=ft.Colors.WHITE,
    )
    retries_field = ft.TextField(
        label=tr("retries_label"),
        value=str(initial_settings.get("max_retries", 6)),
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=8,
        bgcolor=ft.Colors.WHITE,
    )
    output_dir_field = ft.TextField(
        label=tr("output_dir_label"),
        value=str(initial_settings.get("output_dir", "")),
        expand=True,
        rtl=False,
        border_radius=8,
        bgcolor=ft.Colors.WHITE,
    )
    choose_folder_btn = ft.OutlinedButton(text=tr("choose_folder"), icon=ft.Icons.FOLDER, height=44)
    save_settings_btn = ft.ElevatedButton(text=tr("save_settings"), icon=ft.Icons.SAVE, bgcolor=ft.Colors.RED_900, color=ft.Colors.WHITE)
    settings_message = ft.Text("", size=12, color=ft.Colors.GREEN_800)
    font_note_text = ft.Text(tr("font_note"), size=12, color=ft.Colors.BLUE_GREY_600)

    def on_pick_dir_result(e: ft.FilePickerResultEvent) -> None:
        if e.path:
            output_dir_field.value = e.path
            safe_update()

    dir_picker = ft.FilePicker(on_result=on_pick_dir_result)
    page.overlay.append(dir_picker)
    choose_folder_btn.on_click = lambda _e: dir_picker.get_directory_path()

    main_tab = ft.Tab(text=tr("tab_main"), icon=ft.Icons.DOWNLOAD)
    settings_tab = ft.Tab(text=tr("tab_settings"), icon=ft.Icons.SETTINGS)

    def apply_language(new_lang: str) -> None:
        nonlocal current_lang
        if new_lang not in TRANSLATIONS:
            return
        current_lang = new_lang
        state.update_settings({"language": new_lang})
        page.rtl = is_rtl()
        page.title = tr("app_title")
        header_title.value = tr("app_title")
        header_lang_dropdown.value = new_lang
        settings_lang_dropdown.value = new_lang
        settings_lang_dropdown.label = tr("language_label")
        main_tab.text = tr("tab_main")
        settings_tab.text = tr("tab_settings")
        url_input.label = tr("url_label")
        add_btn.text = tr("add")
        start_btn.text = tr("start_all")
        stop_btn.text = tr("stop_all")
        open_btn.text = tr("open_output")
        log_title_text.value = tr("live_log")
        resume_note_text.value = tr("resume_note")
        settings_heading.value = tr("settings_title")
        delay_field.label = tr("delay_label")
        font_field.label = tr("font_label")
        page_size_dropdown.label = tr("page_size_label")
        page_size_dropdown.options = [
            ft.dropdown.Option("A5", tr("a5_label")),
            ft.dropdown.Option("A4", tr("a4_label")),
        ]
        concurrency_dropdown.label = tr("concurrency_label")
        concurrency_dropdown.options = [
            ft.dropdown.Option(str(i), f"{format_digits(i, current_lang)} {tr('books_suffix')}")
            for i in range(1, 9)
        ]
        retries_field.label = tr("retries_label")
        output_dir_field.label = tr("output_dir_label")
        choose_folder_btn.text = tr("choose_folder")
        save_settings_btn.text = tr("save_settings")
        font_note_text.value = tr("font_note")
        render_books()

    header_lang_dropdown.on_change = lambda e: apply_language(str(e.control.value or "fa"))

    def on_save_settings(_e) -> None:
        try:
            delay_val = max(0.0, min(60.0, float((delay_field.value or "1.5").strip())))
            retries_val = max(1, min(20, int((retries_field.value or "6").strip())))
            conc_val = max(1, min(8, int((concurrency_dropdown.value or "4").strip())))
        except ValueError:
            settings_message.value = tr("settings_invalid")
            settings_message.color = ft.Colors.RED_700
            safe_update()
            return

        selected_lang = str(settings_lang_dropdown.value or current_lang)
        if selected_lang not in TRANSLATIONS:
            selected_lang = "fa"
        selected_size = str(page_size_dropdown.value or "A5").upper()
        if selected_size not in {"A5", "A4"}:
            selected_size = "A5"
        new_settings = {
            "delay": delay_val,
            "font_name": (font_field.value or "B Nazanin").replace("\x00", "").strip()[:80] or "B Nazanin",
            "page_size": selected_size,
            "max_concurrent": conc_val,
            "output_dir": (output_dir_field.value or "").replace("\x00", "").strip()[:500],
            "max_retries": retries_val,
            "language": selected_lang,
        }
        state.update_settings(new_settings)
        apply_language(selected_lang)
        settings_message.value = tr("settings_saved")
        settings_message.color = ft.Colors.GREEN_800
        append_log(tr("settings_saved"))
        safe_update()

    save_settings_btn.on_click = on_save_settings

    main_tab_content = ft.Container(
        padding=18,
        expand=True,
        content=ft.Column(
            spacing=14,
            expand=True,
            controls=[
                ft.Column(
                    spacing=6,
                    controls=[
                        ft.Row(spacing=10, controls=[url_input, add_btn]),
                        feedback_text,
                    ],
                ),
                ft.Row(spacing=10, wrap=True, controls=[start_btn, stop_btn, open_btn]),
                ft.Container(expand=3, content=books_list),
                ft.Container(
                    expand=2,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(1, ft.Colors.BLUE_GREY_100),
                    border_radius=10,
                    padding=ft.padding.only(top=8, left=8, right=8, bottom=4),
                    content=ft.Column(
                        spacing=4,
                        expand=True,
                        controls=[
                            log_title_text,
                            ft.Divider(height=1, color=ft.Colors.BLUE_GREY_100),
                            log_view,
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=ft.Colors.BLUE_GREY_50,
                    border_radius=8,
                    padding=ft.padding.symmetric(horizontal=12, vertical=8),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[status_summary, resume_note_text],
                    ),
                ),
            ],
        ),
    )

    settings_tab_content = ft.Container(
        padding=24,
        expand=True,
        content=ft.Column(
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                settings_heading,
                ft.Container(
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(1, ft.Colors.BLUE_GREY_100),
                    border_radius=10,
                    padding=20,
                    content=ft.Column(
                        spacing=14,
                        controls=[
                            settings_lang_dropdown,
                            delay_field,
                            font_field,
                            page_size_dropdown,
                            concurrency_dropdown,
                            retries_field,
                            ft.Row(spacing=10, controls=[output_dir_field, choose_folder_btn]),
                            ft.Row(
                                spacing=12,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[save_settings_btn, settings_message],
                            ),
                        ],
                    ),
                ),
                font_note_text,
            ],
        ),
    )

    main_tab.content = main_tab_content
    settings_tab.content = settings_tab_content

    header = ft.Container(
        bgcolor=ft.Colors.RED_900,
        padding=ft.padding.symmetric(horizontal=20, vertical=12),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=10,
                    expand=True,
                    controls=[
                        ft.Image(
                            src="icon.png",
                            width=30,
                            height=30,
                            border_radius=6,
                            fit=ft.ImageFit.CONTAIN,
                        ),
                        header_title,
                    ],
                ),
                ft.Container(
                    bgcolor=ft.Colors.WHITE,
                    border_radius=8,
                    content=header_lang_dropdown,
                ),
            ],
        ),
    )

    tabs = ft.Tabs(
        selected_index=0,
        expand=True,
        animation_duration=180,
        tabs=[main_tab, settings_tab],
    )

    footer = ft.Container(
        bgcolor=ft.Colors.WHITE,
        border=ft.border.only(top=ft.BorderSide(1, ft.Colors.BLUE_GREY_100)),
        padding=ft.padding.symmetric(horizontal=20, vertical=8),
        rtl=False,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    "github.com/kanashi13",
                    size=12,
                    color=ft.Colors.BLUE_GREY_600,
                    selectable=True,
                )
            ],
        ),
    )

    if is_desktop:
        try:
            def on_window_event(e: ft.WindowEvent) -> None:
                if e.data == "close":
                    stop_event.set()
                    state.save()
                    page.window.destroy()

            page.window.prevent_close = True
            page.window.on_event = on_window_event
        except Exception:
            pass

    page.add(ft.Column(spacing=0, expand=True, controls=[header, tabs, footer]))
    render_books()
    append_log(tr("ready"))


def main(page: ft.Page) -> None:
    try:
        _build_app(page)
    except Exception:
        page.controls.clear()
        page.bgcolor = ft.Colors.WHITE
        page.scroll = ft.ScrollMode.AUTO
        page.padding = 20
        page.add(
            ft.Text("Startup Error", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_800),
            ft.Text(traceback.format_exc(), size=12, color=ft.Colors.BLACK, selectable=True),
        )
        page.update()


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
