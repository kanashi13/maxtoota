import {useState} from 'react';
import {
  Check,
  Copy,
  Download,
  FileCode2,
  FileText,
  Image as ImageIcon,
} from 'lucide-react';
import {
  type AppLanguage,
  I18N,
  PROJECT_FILES,
  type ProjectFile,
  formatBytes,
  formatDigits,
} from '../lib/maxtoota';

interface ProjectFilesViewProps {
  lang: AppLanguage;
}

export function ProjectFilesView({lang}: ProjectFilesViewProps) {
  const t = I18N[lang];
  const d = (v: string | number) => formatDigits(v, lang);

  const [selectedPath, setSelectedPath] = useState<string>('app.py');
  const [copied, setCopied] = useState(false);

  const selectedFile: ProjectFile =
    PROJECT_FILES.find((f) => f.path === selectedPath) ?? PROJECT_FILES[0];

  const handleCopy = async () => {
    if (!selectedFile.content) return;
    try {
      await navigator.clipboard.writeText(selectedFile.content);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  const handleDownloadSingle = () => {
    if (selectedFile.imageUrl) {
      const a = document.createElement('a');
      a.href = selectedFile.imageUrl;
      a.download = selectedFile.path.split('/').pop() ?? 'icon.png';
      a.click();
      return;
    }
    if (!selectedFile.content) return;
    const blob = new Blob([selectedFile.content], {
      type: 'text/plain;charset=utf-8',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = selectedFile.path.split('/').pop() ?? 'file.txt';
    a.click();
    URL.revokeObjectURL(url);
  };

  const lineCount = selectedFile.content
    ? selectedFile.content.split(/\r?\n/).length
    : 0;
  const byteSize = selectedFile.content
    ? new TextEncoder().encode(selectedFile.content).length
    : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1.5">
          <h1 className="text-2xl font-bold tracking-tight text-stone-900">
            {t.filesHeading}
          </h1>
          <p className="text-sm text-stone-600 max-w-2xl leading-relaxed">
            {t.filesSub}
          </p>
        </div>
        <a
          href="/maxtoota.zip"
          download="maxtoota.zip"
          className="inline-flex h-10 items-center justify-center gap-2 rounded-lg border border-stone-300 bg-white px-4 text-sm font-medium text-stone-800 whitespace-nowrap shrink-0 transition-colors hover:bg-stone-50"
        >
          <Download className="h-4 w-4 text-[#7A1219]" />
          {t.downloadAll}
        </a>
      </div>

      <div className="grid grid-cols-1 overflow-hidden rounded-xl border border-[#E5E2DC] bg-white lg:grid-cols-[280px_1fr]">
        <aside className="border-b border-[#E5E2DC] bg-[#FAFAF8] lg:border-b-0 lg:border-e">
          <div
            dir="ltr"
            className="border-b border-[#E5E2DC] px-4 py-3 text-left font-mono-code text-xs font-semibold text-stone-700"
          >
            maxtoota/
          </div>
          <nav className="divide-y divide-[#ECE9E3]" aria-label={t.filesHeading}>
            {PROJECT_FILES.map((file) => {
              const active = file.path === selectedFile.path;
              const Icon =
                file.category === 'asset'
                  ? ImageIcon
                  : file.category === 'docs'
                    ? FileText
                    : FileCode2;

              return (
                <button
                  key={file.path}
                  type="button"
                  onClick={() => {
                    setSelectedPath(file.path);
                    setCopied(false);
                  }}
                  className={`flex w-full items-center gap-2.5 px-4 py-2.5 text-start transition-colors ${
                    active
                      ? 'bg-white text-[#7A1219] font-semibold'
                      : 'text-stone-700 hover:bg-white/70'
                  }`}
                >
                  <Icon
                    className={`h-4 w-4 shrink-0 ${
                      active ? 'text-[#7A1219]' : 'text-stone-400'
                    }`}
                  />
                  <span dir="ltr" className="truncate font-mono-code text-xs">
                    {file.label}
                  </span>
                </button>
              );
            })}
          </nav>
        </aside>

        <section className="flex min-w-0 flex-col">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E5E2DC] px-4 py-3">
            <div className="flex flex-wrap items-center gap-2 min-w-0">
              <span
                dir="ltr"
                className="truncate font-mono-code text-sm font-medium text-stone-900"
              >
                {selectedFile.path}
              </span>
              {selectedFile.content && (
                <span className="flex items-center gap-2 text-xs text-stone-500 tabular-nums">
                  <span aria-hidden="true">·</span>
                  <span>
                    {d(lineCount)} {t.linesWord}
                  </span>
                  <span aria-hidden="true">·</span>
                  <span>{formatBytes(byteSize, lang)}</span>
                </span>
              )}
            </div>

            <div className="flex items-center gap-2 shrink-0">
              {selectedFile.content && (
                <button
                  type="button"
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-800 whitespace-nowrap transition-colors hover:bg-stone-50"
                >
                  {copied ? (
                    <>
                      <Check className="h-3.5 w-3.5 text-emerald-700" />
                      {t.copied}
                    </>
                  ) : (
                    <>
                      <Copy className="h-3.5 w-3.5" />
                      {t.copyCode}
                    </>
                  )}
                </button>
              )}
              <button
                type="button"
                onClick={handleDownloadSingle}
                className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-xs font-medium text-stone-800 whitespace-nowrap transition-colors hover:bg-stone-50"
              >
                <Download className="h-3.5 w-3.5" />
                {t.downloadFile}
              </button>
            </div>
          </div>

          {selectedFile.imageUrl ? (
            <div className="flex flex-1 flex-col items-center justify-center gap-4 bg-[#FAFAF8] p-12">
              <div className="rounded-2xl border border-[#E5E2DC] bg-white p-6">
                <img
                  src="/maxtoota/icon.png"
                  alt="مخطوطه"
                  className="h-44 w-44"
                />
              </div>
              <div className="text-center space-y-1">
                <p className="text-sm font-medium text-stone-900">{t.iconTitle}</p>
                <p className="text-xs text-stone-500">{t.iconSub}</p>
              </div>
            </div>
          ) : (
            <div className="max-h-[560px] overflow-auto bg-[#171615] p-4 text-[#EFECE6]">
              <pre
                dir="ltr"
                className="font-mono-code text-[12.5px] leading-6 whitespace-pre"
              >
                <code>{selectedFile.content}</code>
              </pre>
            </div>
          )}
        </section>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-[#E5E2DC] bg-white p-5 space-y-2">
          <h2 className="text-sm font-semibold text-stone-900">{t.winCardTitle}</h2>
          <p className="text-xs leading-6 text-stone-600">{t.winCardDesc}</p>
        </div>

        <div className="rounded-xl border border-[#E5E2DC] bg-white p-5 space-y-2">
          <h2 className="text-sm font-semibold text-stone-900">{t.apkCardTitle}</h2>
          <p className="text-xs leading-6 text-stone-600">{t.apkCardDesc}</p>
        </div>
      </div>
    </div>
  );
}
