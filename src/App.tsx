import {useEffect, useState} from 'react';
import {Download} from 'lucide-react';
import {MaxtootaPreview} from './components/MaxtootaPreview';
import {ProjectFilesView} from './components/ProjectFilesView';
import {WordPreview} from './components/WordPreview';
import {
  type AppLanguage,
  type BookItem,
  type BookStatus,
  DEFAULT_SETTINGS,
  I18N,
  type MaxtootaSettings,
  extractBookId,
} from './lib/maxtoota';

type RouteTab = 'preview' | 'files' | 'word';

const BOOKS_KEY = 'maxtoota_preview_books_v1';
const SETTINGS_KEY = 'maxtoota_preview_settings_v1';
const VALID_STATUSES = new Set<BookStatus>(['idle', 'running', 'done', 'error', 'stopped']);
const VALID_LANGS = new Set<AppLanguage>(['fa', 'ar', 'en', 'he']);

function sanitizeBook(raw: unknown): BookItem | null {
  if (!raw || typeof raw !== 'object') return null;
  const item = raw as Record<string, unknown>;
  const url = typeof item.url === 'string' ? item.url : '';
  const verifiedId = extractBookId(url);
  if (verifiedId === null) return null;
  const statusRaw = typeof item.status === 'string' ? item.status : 'idle';
  const status: BookStatus = VALID_STATUSES.has(statusRaw as BookStatus)
    ? (statusRaw as BookStatus)
    : 'idle';
  const startPage =
    typeof item.start_page === 'number' && Number.isFinite(item.start_page) && item.start_page >= 1
      ? Math.floor(item.start_page)
      : 1;
  const pagesOk =
    typeof item.pages_ok === 'number' && Number.isFinite(item.pages_ok) && item.pages_ok >= 0
      ? Math.floor(item.pages_ok)
      : 0;
  const pagesTotal =
    typeof item.pages_total === 'number' && Number.isFinite(item.pages_total) && item.pages_total >= 0
      ? Math.floor(item.pages_total)
      : 0;
  return {
    url,
    book_id: verifiedId,
    start_page: startPage,
    slug: typeof item.slug === 'string' ? item.slug.slice(0, 80) : `book_${verifiedId}`,
    title: typeof item.title === 'string' ? item.title.slice(0, 300) : '',
    status,
    pages_ok: pagesOk,
    pages_total: pagesTotal,
  };
}

function loadInitialBooks(): BookItem[] {
  try {
    const raw = window.localStorage.getItem(BOOKS_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.map(sanitizeBook).filter((b): b is BookItem => b !== null);
  } catch {
    return [];
  }
}

function loadInitialSettings(): MaxtootaSettings {
  try {
    const raw = window.localStorage.getItem(SETTINGS_KEY);
    if (!raw) return DEFAULT_SETTINGS;
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object') return DEFAULT_SETTINGS;
    const s = parsed as Record<string, unknown>;
    const lang =
      typeof s.language === 'string' && VALID_LANGS.has(s.language as AppLanguage)
        ? (s.language as AppLanguage)
        : 'fa';
    const pageSize = s.page_size === 'A4' ? 'A4' : 'A5';
    const delay =
      typeof s.delay === 'number' && Number.isFinite(s.delay)
        ? Math.max(0, Math.min(60, s.delay))
        : DEFAULT_SETTINGS.delay;
    const maxConcurrent =
      typeof s.max_concurrent === 'number' && Number.isFinite(s.max_concurrent)
        ? Math.max(1, Math.min(8, Math.floor(s.max_concurrent)))
        : DEFAULT_SETTINGS.max_concurrent;
    const maxRetries =
      typeof s.max_retries === 'number' && Number.isFinite(s.max_retries)
        ? Math.max(1, Math.min(20, Math.floor(s.max_retries)))
        : DEFAULT_SETTINGS.max_retries;
    return {
      delay,
      font_name:
        typeof s.font_name === 'string' && s.font_name.trim()
          ? s.font_name.trim().slice(0, 80)
          : DEFAULT_SETTINGS.font_name,
      page_size: pageSize,
      max_concurrent: maxConcurrent,
      output_dir: typeof s.output_dir === 'string' ? s.output_dir.trim().slice(0, 500) : '',
      max_retries: maxRetries,
      language: lang,
    };
  } catch {
    return DEFAULT_SETTINGS;
  }
}

export default function App() {
  const [activeTab, setActiveTab] = useState<RouteTab>('preview');
  const [books, setBooks] = useState<BookItem[]>(loadInitialBooks);
  const [settings, setSettings] = useState<MaxtootaSettings>(loadInitialSettings);
  const [wordBook, setWordBook] = useState<BookItem | null>(null);

  const lang = settings.language;
  const t = I18N[lang];

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = t.dir;
  }, [lang, t.dir]);

  useEffect(() => {
    try {
      window.localStorage.setItem(BOOKS_KEY, JSON.stringify(books));
    } catch {
      return;
    }
  }, [books]);

  useEffect(() => {
    try {
      window.localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    } catch {
      return;
    }
  }, [settings]);

  const handleOpenWordPreview = (book: BookItem) => {
    setWordBook(book);
    setActiveTab('word');
  };

  return (
    <div dir={t.dir} className="min-h-screen bg-[#F8F7F4] text-[#1C1917] flex flex-col">
      <header className="sticky top-0 z-20 border-b border-[#E5E2DC] bg-[#F8F7F4]/95 backdrop-blur-xs">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-8 px-4 py-3.5 sm:px-6">
          <a
            href="#top"
            onClick={(e) => {
              e.preventDefault();
              setActiveTab('preview');
            }}
            className="text-lg font-bold tracking-tight text-stone-900 whitespace-nowrap shrink-0"
          >
            {t.brand}
          </a>

          <nav
            className="flex items-center gap-5 sm:gap-7 text-sm font-medium text-stone-600"
            aria-label={t.brand}
          >
            <button
              type="button"
              onClick={() => setActiveTab('preview')}
              className={`whitespace-nowrap shrink-0 transition-colors underline-offset-8 ${
                activeTab === 'preview'
                  ? 'text-[#7A1219] underline decoration-2'
                  : 'hover:text-stone-900'
              }`}
            >
              {t.navPreview}
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('files')}
              className={`whitespace-nowrap shrink-0 transition-colors underline-offset-8 ${
                activeTab === 'files'
                  ? 'text-[#7A1219] underline decoration-2'
                  : 'hover:text-stone-900'
              }`}
            >
              {t.navFiles}
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('word')}
              className={`whitespace-nowrap shrink-0 transition-colors underline-offset-8 ${
                activeTab === 'word'
                  ? 'text-[#7A1219] underline decoration-2'
                  : 'hover:text-stone-900'
              }`}
            >
              {t.navWord}
            </button>
          </nav>

          <a
            href="/maxtoota.zip"
            download="maxtoota.zip"
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#7A1219] px-4 py-2 text-xs font-medium text-white whitespace-nowrap shrink-0 transition-colors hover:bg-[#5E0D13]"
          >
            <Download className="h-3.5 w-3.5" />
            {t.downloadZip}
          </a>
        </div>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        {activeTab === 'preview' && (
          <MaxtootaPreview
            books={books}
            settings={settings}
            onBooksChange={setBooks}
            onSettingsChange={setSettings}
            onOpenWordPreview={handleOpenWordPreview}
          />
        )}
        {activeTab === 'files' && <ProjectFilesView lang={lang} />}
        {activeTab === 'word' && (
          <WordPreview
            book={wordBook ?? books.find((b) => b.status === 'done') ?? books[0] ?? null}
            settings={settings}
          />
        )}
      </main>

      <footer className="border-t border-[#E5E2DC] bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-4 text-xs text-stone-500 sm:px-6">
          <span>{t.footerText}</span>
          <a
            href="https://github.com/kanashi13"
            target="_blank"
            rel="noopener noreferrer"
            dir="ltr"
            className="font-mono-code text-stone-600 hover:text-[#7A1219] underline-offset-4 hover:underline"
          >
            github.com/kanashi13
          </a>
        </div>
      </footer>
    </div>
  );
}
