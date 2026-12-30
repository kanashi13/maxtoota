import {useEffect, useRef, useState} from 'react';
import {
  BookOpen,
  Download,
  FileText,
  FolderOpen,
  Library,
  Play,
  Plus,
  Save,
  Settings as SettingsIcon,
  Square,
  Trash2,
} from 'lucide-react';
import {
  type AppLanguage,
  type BookItem,
  I18N,
  LANGUAGE_LIST,
  type MaxtootaSettings,
  STATUS_CLASSES,
  extractBookId,
  extractStartPage,
  formatDigits,
} from '../lib/maxtoota';

interface MaxtootaPreviewProps {
  books: BookItem[];
  settings: MaxtootaSettings;
  onBooksChange: (updater: (prev: BookItem[]) => BookItem[]) => void;
  onSettingsChange: (next: MaxtootaSettings) => void;
  onOpenWordPreview: (book: BookItem) => void;
}

const SAMPLE_URLS = [
  {
    id: 17696,
    url: 'https://ablibrary.net/book_content/b/17696/1?lang=ar',
    title: 'نهج‌البلاغة — نسخة نمونه',
  },
  {
    id: 769,
    url: 'https://ablibrary.net/book_content/b/769/3',
    title: 'مخطوطة 769',
  },
];

export function MaxtootaPreview({
  books,
  settings,
  onBooksChange,
  onSettingsChange,
  onOpenWordPreview,
}: MaxtootaPreviewProps) {
  const lang = settings.language;
  const t = I18N[lang];
  const d = (v: string | number) => formatDigits(v, lang);

  const [innerTab, setInnerTab] = useState<'main' | 'settings'>('main');
  const [urlInput, setUrlInput] = useState('');
  const [feedback, setFeedback] = useState<{text: string; isError: boolean} | null>(
    null,
  );
  const [logs, setLogs] = useState<string[]>([
    `[${d(new Date().toLocaleTimeString('en-GB', {hour12: false}))}] ${t.readyLog}`,
  ]);
  const [isRunning, setIsRunning] = useState(false);

  const [draftDelay, setDraftDelay] = useState(String(settings.delay));
  const [draftFont, setDraftFont] = useState(settings.font_name);
  const [draftPageSize, setDraftPageSize] = useState<'A5' | 'A4'>(settings.page_size);
  const [draftConcurrency, setDraftConcurrency] = useState(
    String(settings.max_concurrent),
  );
  const [draftOutputDir, setDraftOutputDir] = useState(settings.output_dir);
  const [draftRetries, setDraftRetries] = useState(String(settings.max_retries));
  const [draftLanguage, setDraftLanguage] = useState<AppLanguage>(settings.language);
  const [settingsFeedback, setSettingsFeedback] = useState<{
    text: string;
    isError: boolean;
  } | null>(null);

  const timerRef = useRef<number | null>(null);
  const logEndRef = useRef<HTMLDivElement | null>(null);
  const booksRef = useRef<BookItem[]>(books);

  useEffect(() => {
    booksRef.current = books;
  }, [books]);

  useEffect(() => {
    setDraftLanguage(settings.language);
  }, [settings.language]);

  useEffect(() => {
    logEndRef.current?.scrollIntoView({behavior: 'smooth', block: 'end'});
  }, [logs]);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearInterval(timerRef.current);
      }
    };
  }, []);

  const pushLog = (message: string) => {
    const now = new Date().toLocaleTimeString('en-GB', {hour12: false});
    setLogs((prev) => [...prev, `[${d(now)}] ${message}`].slice(-100));
  };

  const handleAddBook = (rawUrl?: string) => {
    const value = (rawUrl ?? urlInput).trim();
    const bookId = extractBookId(value);
    if (bookId === null) {
      setFeedback({text: t.invalidUrl, isError: true});
      return;
    }
    if (books.some((b) => b.book_id === bookId)) {
      setFeedback({text: t.duplicateUrl(d(bookId)), isError: true});
      return;
    }
    const startPage = extractStartPage(value);
    const known = SAMPLE_URLS.find((s) => s.id === bookId);
    const nextBook: BookItem = {
      url: value,
      book_id: bookId,
      start_page: startPage,
      slug: `book_${bookId}`,
      title: known ? known.title : '',
      status: 'idle',
      pages_ok: 0,
      pages_total: 0,
    };
    onBooksChange((prev) => [...prev, nextBook]);
    setUrlInput('');
    const msg = t.addedUrl(d(bookId), d(startPage));
    setFeedback({text: msg, isError: false});
    pushLog(msg);
  };

  const handleDelete = (bookId: number) => {
    const target = books.find((b) => b.book_id === bookId);
    if (target?.status === 'running') {
      setFeedback({text: t.stopFirst, isError: true});
      return;
    }
    onBooksChange((prev) => prev.filter((b) => b.book_id !== bookId));
    pushLog(`${t.bookWord} ${d(bookId)} — removed`);
  };

  const stopSimulation = () => {
    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    setIsRunning(false);
    onBooksChange((prev) =>
      prev.map((b) => (b.status === 'running' ? {...b, status: 'stopped'} : b)),
    );
    pushLog(`${t.stop}...`);
  };

  const startSimulation = () => {
    const current = booksRef.current;
    if (current.length === 0) {
      setFeedback({text: t.emptyQueue, isError: true});
      return;
    }
    const pending = current.filter((b) => b.status !== 'done');
    if (pending.length === 0) {
      pushLog(t.allDone);
      return;
    }
    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current);
    }
    setFeedback(null);
    setIsRunning(true);
    pushLog(`${t.start}: ${d(pending.length)} (${d(settings.max_concurrent)})`);

    onBooksChange((prev) =>
      prev.map((b) => {
        if (b.status === 'done') return b;
        const total = b.pages_total > 0 ? b.pages_total : 12 + (b.book_id % 9);
        return {...b, status: 'idle', pages_total: total};
      }),
    );

    timerRef.current = window.setInterval(() => {
      let activeCount = 0;
      const latestLogs: string[] = [];

      onBooksChange((prev) => {
        let runningSlots = prev.filter((b) => b.status === 'running').length;
        const next = prev.map((b) => {
          if (b.status === 'done') return b;
          const total = b.pages_total > 0 ? b.pages_total : 12 + (b.book_id % 9);
          let status = b.status;
          if (status !== 'running' && runningSlots < settings.max_concurrent) {
            status = 'running';
            runningSlots += 1;
          }
          if (status === 'running') {
            activeCount += 1;
            const nextPages = Math.min(total, b.pages_ok + 1);
            if (nextPages >= total) {
              latestLogs.push(
                `${t.bookWord} ${d(b.book_id)} — Word (${settings.page_size} · ${settings.font_name})`,
              );
              return {
                ...b,
                pages_ok: nextPages,
                pages_total: total,
                status: 'done' as const,
                title: b.title || `${t.bookWord} ${d(b.book_id)}`,
              };
            }
            latestLogs.push(
              `${t.bookWord} ${d(b.book_id)} — ${d(nextPages)} ${t.ofPages} ${d(total)}`,
            );
            return {...b, pages_ok: nextPages, pages_total: total, status: 'running' as const};
          }
          return {...b, pages_total: total};
        });

        const stillPending = next.some((b) => b.status !== 'done');
        if (!stillPending && timerRef.current !== null) {
          window.clearInterval(timerRef.current);
          timerRef.current = null;
          window.setTimeout(() => setIsRunning(false), 0);
        }
        return next;
      });

      if (latestLogs.length > 0) {
        const stamp = d(new Date().toLocaleTimeString('en-GB', {hour12: false}));
        setLogs((prev) =>
          [...prev, ...latestLogs.map((l) => `[${stamp}] ${l}`)].slice(-100),
        );
      }

      if (activeCount === 0 && timerRef.current === null) {
        setIsRunning(false);
      }
    }, Math.max(350, Math.min(900, Math.round(settings.delay * 320))));
  };

  const handleSaveSettings = () => {
    const delay = Number.parseFloat(draftDelay.trim());
    const maxRetries = Number.parseInt(draftRetries.trim(), 10);
    const maxConcurrent = Number.parseInt(draftConcurrency.trim(), 10);
    if (
      !Number.isFinite(delay) ||
      delay < 0 ||
      !Number.isFinite(maxRetries) ||
      maxRetries < 1 ||
      maxRetries > 20 ||
      !Number.isFinite(maxConcurrent) ||
      maxConcurrent < 1 ||
      maxConcurrent > 8
    ) {
      setSettingsFeedback({text: t.settingsInvalid, isError: true});
      return;
    }
    const nextSettings: MaxtootaSettings = {
      delay,
      font_name: draftFont.trim() || 'B Nazanin',
      page_size: draftPageSize,
      max_concurrent: maxConcurrent,
      output_dir: draftOutputDir.trim(),
      max_retries: maxRetries,
      language: draftLanguage,
    };
    onSettingsChange(nextSettings);
    setSettingsFeedback({text: I18N[draftLanguage].settingsSaved, isError: false});
    pushLog(`${I18N[draftLanguage].settingsSaved} (${draftPageSize} · ${nextSettings.font_name})`);
  };

  const totalPagesDownloaded = books.reduce((sum, b) => sum + b.pages_ok, 0);
  const completedCount = books.filter((b) => b.status === 'done').length;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1.5">
          <h1 className="text-2xl font-bold tracking-tight text-stone-900 text-balance">
            {t.previewHeading}
          </h1>
          <p className="text-sm text-stone-600 max-w-2xl leading-relaxed">
            {t.previewSub}
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs text-stone-500 whitespace-nowrap shrink-0">
          <span>maxtoota</span>
          <span aria-hidden="true">·</span>
          <span>Python / Flet</span>
          <span aria-hidden="true">·</span>
          <span>github.com/kanashi13</span>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-[#E5E2DC] bg-white">
        <div className="flex flex-wrap items-center justify-between gap-3 bg-[#7A1219] px-5 py-3.5 text-white">
          <div className="flex items-center gap-2.5 min-w-0">
            <img
              src="/maxtoota/icon.png"
              alt="مخطوطه"
              className="h-8 w-8 rounded-lg shrink-0 bg-white/10"
            />
            <span className="truncate text-[15px] font-semibold">
              {t.appTitle}
            </span>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            <select
              aria-label={t.languageLabel}
              value={lang}
              onChange={(e) => {
                const nextLang = e.target.value as AppLanguage;
                setDraftLanguage(nextLang);
                onSettingsChange({...settings, language: nextLang});
              }}
              className="h-8 rounded-md border border-white/25 bg-black/20 px-2.5 text-xs font-medium text-white focus:outline-none focus:ring-2 focus:ring-white/40"
            >
              {LANGUAGE_LIST.map((opt) => (
                <option key={opt.code} value={opt.code} className="text-stone-900 bg-white">
                  {opt.label}
                </option>
              ))}
            </select>

            <div className="flex items-center gap-1 rounded-lg bg-black/20 p-1">
              <button
                type="button"
                onClick={() => setInnerTab('main')}
                className={`flex items-center gap-1.5 rounded-md px-3 py-1 text-xs font-medium whitespace-nowrap transition-colors ${
                  innerTab === 'main'
                    ? 'bg-white text-[#7A1219]'
                    : 'text-white/85 hover:text-white'
                }`}
              >
                <Download className="h-3.5 w-3.5" />
                {t.tabMain}
              </button>
              <button
                type="button"
                onClick={() => setInnerTab('settings')}
                className={`flex items-center gap-1.5 rounded-md px-3 py-1 text-xs font-medium whitespace-nowrap transition-colors ${
                  innerTab === 'settings'
                    ? 'bg-white text-[#7A1219]'
                    : 'text-white/85 hover:text-white'
                }`}
              >
                <SettingsIcon className="h-3.5 w-3.5" />
                {t.tabSettings}
              </button>
            </div>
          </div>
        </div>

        {innerTab === 'main' ? (
          <div className="space-y-5 p-5 sm:p-6">
            <div className="space-y-2">
              <div className="flex flex-col gap-2.5 sm:flex-row">
                <input
                  type="url"
                  dir="ltr"
                  value={urlInput}
                  onChange={(e) => setUrlInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleAddBook();
                  }}
                  placeholder="https://ablibrary.net/book_content/b/17696/1?lang=ar"
                  className="h-11 flex-1 rounded-lg border border-stone-300 bg-[#FAFAF8] px-3.5 text-left font-mono-code text-sm text-stone-900 placeholder:text-stone-400 focus:border-[#7A1219] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                />
                <button
                  type="button"
                  onClick={() => handleAddBook()}
                  className="inline-flex h-11 items-center justify-center gap-1.5 rounded-lg bg-[#7A1219] px-5 text-sm font-medium text-white whitespace-nowrap shrink-0 transition-colors hover:bg-[#5E0D13]"
                >
                  <Plus className="h-4 w-4" />
                  {t.add}
                </button>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="min-h-[1.25rem]">
                  {feedback && (
                    <span className={feedback.isError ? 'text-red-700' : 'text-emerald-800'}>
                      {feedback.text}
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-3 text-stone-500">
                  <span>{t.quickSample}</span>
                  {SAMPLE_URLS.map((sample) => (
                    <button
                      key={sample.id}
                      type="button"
                      onClick={() => handleAddBook(sample.url)}
                      className="text-[#7A1219] underline-offset-4 hover:underline whitespace-nowrap tabular-nums"
                    >
                      {t.bookWord} {d(sample.id)}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 border-y border-[#E5E2DC] py-3.5">
              <button
                type="button"
                onClick={startSimulation}
                disabled={isRunning}
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#166534] px-4 py-2 text-sm font-medium text-white whitespace-nowrap transition-colors hover:bg-[#14532D] disabled:opacity-50"
              >
                <Play className="h-4 w-4" />
                {t.start}
              </button>
              <button
                type="button"
                onClick={stopSimulation}
                disabled={!isRunning}
                className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-800 whitespace-nowrap transition-colors hover:bg-stone-50 disabled:opacity-50"
              >
                <Square className="h-3.5 w-3.5" />
                {t.stop}
              </button>
              <button
                type="button"
                onClick={() => pushLog(`${t.openOutput}: ${settings.output_dir || 'docx_output/'}`)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-4 py-2 text-sm font-medium text-stone-800 whitespace-nowrap transition-colors hover:bg-stone-50"
              >
                <FolderOpen className="h-4 w-4" />
                {t.openOutput}
              </button>
              <span className="ms-auto text-xs text-stone-500">{t.savedNote}</span>
            </div>

            <div className="space-y-3">
              {books.length === 0 ? (
                <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-stone-300 bg-[#FAFAF8] px-6 py-12 text-center">
                  <Library className="mb-3 h-9 w-9 text-stone-400" />
                  <p className="text-sm font-medium text-stone-800">{t.emptyTitle}</p>
                  <p className="mt-1 text-xs text-stone-500">{t.emptyHint}</p>
                </div>
              ) : (
                <div className="divide-y divide-[#E5E2DC] rounded-lg border border-[#E5E2DC]">
                  {books.map((book) => {
                    const ratio =
                      book.pages_total > 0
                        ? Math.min(100, Math.round((book.pages_ok / book.pages_total) * 100))
                        : 0;
                    const displayTitle = book.title.trim() || `${t.bookWord} ${d(book.book_id)}`;

                    return (
                      <div key={book.book_id} className="space-y-3 p-4">
                        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                          <div className="flex items-start gap-3 min-w-0">
                            <BookOpen className="mt-0.5 h-5 w-5 shrink-0 text-[#7A1219]" />
                            <div className="min-w-0 space-y-0.5">
                              <div className="truncate text-sm font-semibold text-stone-900">
                                {displayTitle}
                              </div>
                              <div className="flex flex-wrap items-center gap-x-2 gap-y-0.5 text-xs text-stone-500 tabular-nums">
                                <span>
                                  {t.idLabel}: {d(book.book_id)}
                                </span>
                                <span aria-hidden="true">·</span>
                                <span>
                                  {d(book.pages_ok)} {t.ofPages} {d(book.pages_total)} {t.pageWord} ({d(ratio)}%)
                                </span>
                                <span aria-hidden="true">·</span>
                                <span>
                                  {t.startPageLabel} {d(book.start_page)}
                                </span>
                              </div>
                            </div>
                          </div>

                          <div className="flex items-center gap-2.5 shrink-0">
                            <span
                              className={`rounded-md px-2.5 py-1 text-xs font-medium whitespace-nowrap ${STATUS_CLASSES[book.status]}`}
                            >
                              {t.status[book.status]}
                            </span>
                            {book.status === 'done' && (
                              <button
                                type="button"
                                onClick={() => onOpenWordPreview(book)}
                                className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-800 whitespace-nowrap transition-colors hover:bg-stone-50"
                              >
                                <FileText className="h-3.5 w-3.5 text-[#7A1219]" />
                                {t.rebuildWord}
                              </button>
                            )}
                            <button
                              type="button"
                              onClick={() => handleDelete(book.book_id)}
                              aria-label={t.deleteBook}
                              className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-stone-500 transition-colors hover:bg-red-50 hover:text-red-700"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </div>
                        </div>

                        <div className="h-1.5 w-full overflow-hidden rounded-full bg-stone-100">
                          <div
                            className={`h-full transition-all duration-200 ${
                              book.status === 'done' ? 'bg-[#166534]' : 'bg-[#7A1219]'
                            }`}
                            style={{width: `${ratio}%`}}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs text-stone-600">
                <span className="font-semibold">{t.liveLog}</span>
                <span className="text-stone-400 tabular-nums">
                  {d(logs.length)} {t.recentLines}
                </span>
              </div>
              <div className="h-44 overflow-y-auto rounded-lg border border-[#E5E2DC] bg-[#FAFAF8] p-3 font-mono-code text-xs leading-6 text-stone-700">
                {logs.map((line, index) => (
                  <div key={`${index}-${line}`} className="break-words">
                    {line}
                  </div>
                ))}
                <div ref={logEndRef} />
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-[#F3F1EC] px-4 py-2.5 text-xs text-stone-700 tabular-nums">
              <div className="flex flex-wrap items-center gap-3">
                <span>
                  {t.totalBooks}: {d(books.length)}
                </span>
                <span aria-hidden="true">·</span>
                <span>
                  {t.completedBooks}: {d(completedCount)}
                </span>
                <span aria-hidden="true">·</span>
                <span>
                  {t.totalPages}: {d(totalPagesDownloaded)}
                </span>
              </div>
              <span className="text-stone-500">
                {t.outputLabel}: {settings.page_size} · {t.fontLabel}: {settings.font_name}
              </span>
            </div>
          </div>
        ) : (
          <div className="space-y-6 p-6">
            <div className="space-y-1">
              <h2 className="text-base font-bold text-stone-900">{t.settingsHeading}</h2>
              <p className="text-xs text-stone-500">{t.settingsSub}</p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <label className="space-y-1.5 text-sm sm:col-span-2">
                <span className="block font-medium text-stone-700">{t.languageLabel}</span>
                <select
                  value={draftLanguage}
                  onChange={(e) => setDraftLanguage(e.target.value as AppLanguage)}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                >
                  {LANGUAGE_LIST.map((opt) => (
                    <option key={opt.code} value={opt.code}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.delayLabel}</span>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  value={draftDelay}
                  onChange={(e) => setDraftDelay(e.target.value)}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 tabular-nums text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                />
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.fontLabel}</span>
                <input
                  type="text"
                  dir="ltr"
                  value={draftFont}
                  onChange={(e) => setDraftFont(e.target.value)}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 text-left text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                />
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.pageSizeLabel}</span>
                <select
                  value={draftPageSize}
                  onChange={(e) => setDraftPageSize(e.target.value === 'A4' ? 'A4' : 'A5')}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                >
                  <option value="A5">A5 (14.8 × 21 cm)</option>
                  <option value="A4">A4 (21 × 29.7 cm)</option>
                </select>
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.concurrencyLabel}</span>
                <select
                  value={draftConcurrency}
                  onChange={(e) => setDraftConcurrency(e.target.value)}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                >
                  {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
                    <option key={n} value={String(n)}>
                      {d(n)} {t.concurrencyUnit}
                    </option>
                  ))}
                </select>
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.retriesLabel}</span>
                <input
                  type="number"
                  min="1"
                  max="20"
                  value={draftRetries}
                  onChange={(e) => setDraftRetries(e.target.value)}
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 tabular-nums text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                />
              </label>

              <label className="space-y-1.5 text-sm">
                <span className="block font-medium text-stone-700">{t.outputDirLabel}</span>
                <input
                  type="text"
                  dir="ltr"
                  value={draftOutputDir}
                  onChange={(e) => setDraftOutputDir(e.target.value)}
                  placeholder="docx_output"
                  className="h-10 w-full rounded-lg border border-stone-300 bg-white px-3 text-left font-mono-code text-sm text-stone-900 focus:border-[#7A1219] focus:outline-none focus:ring-2 focus:ring-[#7A1219]/15"
                />
              </label>
            </div>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <button
                type="button"
                onClick={handleSaveSettings}
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#7A1219] px-5 py-2.5 text-sm font-medium text-white whitespace-nowrap transition-colors hover:bg-[#5E0D13]"
              >
                <Save className="h-4 w-4" />
                {t.saveSettings}
              </button>
              {settingsFeedback && (
                <span className={`text-xs ${settingsFeedback.isError ? 'text-red-700' : 'text-emerald-800'}`}>
                  {settingsFeedback.text}
                </span>
              )}
            </div>

            <p className="border-t border-[#E5E2DC] pt-4 text-xs text-stone-500">{t.fontNote}</p>
          </div>
        )}

        <div className="border-t border-[#E5E2DC] bg-[#FAFAF8] px-5 py-2 text-center text-xs text-stone-500">
          <a
            href="https://github.com/kanashi13"
            target="_blank"
            rel="noopener noreferrer"
            dir="ltr"
            className="hover:text-[#7A1219] underline-offset-4 hover:underline"
          >
            github.com/kanashi13
          </a>
        </div>
      </div>
    </div>
  );
}
