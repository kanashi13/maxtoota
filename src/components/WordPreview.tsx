import {useState} from 'react';
import {
  type BookItem,
  I18N,
  type MaxtootaSettings,
  formatDigits,
  formatDocDate,
} from '../lib/maxtoota';

interface WordPreviewProps {
  book: BookItem | null;
  settings: MaxtootaSettings;
}

type DocPage = 'cover' | 'toc' | 'body' | 'colophon';

export function WordPreview({book, settings}: WordPreviewProps) {
  const [activePage, setActivePage] = useState<DocPage>('body');
  const lang = settings.language;
  const t = I18N[lang];
  const d = (v: string | number) => formatDigits(v, lang);

  const bookId = book?.book_id ?? 17696;
  const title = book?.title?.trim() || 'نهج‌البلاغة — نسخة نمونه';
  const pagesTotal = book && book.pages_total > 0 ? book.pages_total : 124;
  const docDate = formatDocDate(lang);
  const isA4 = settings.page_size === 'A4';

  const pages: {id: DocPage; label: string}[] = [
    {id: 'cover', label: t.wordPages.cover},
    {id: 'toc', label: t.wordPages.toc},
    {id: 'body', label: t.wordPages.body},
    {id: 'colophon', label: t.wordPages.colophon},
  ];

  const mergedLines = [
    'بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ. الْحَمْدُ لِلَّهِ الَّذِي جَعَلَ الْحَمْدَ مِفْتَاحاً لِذِكْرِهِ وَسَبَباً لِلْمَزِيدِ مِنْ فَضْلِهِ.',
    'وَأَشْهَدُ أَنَّ مُحَمَّداً عَبْدُهُ وَرَسُولُهُ، بَعَثَهُ بِالْهُدَى وَدِينِ الْحَقِّ لِيُظْهِرَهُ عَلَى الدِّينِ كُلِّهِ.',
    'در این خروجی تمام صفحات متنی به‌صورت مستقیم و بدون فاصلهٔ اضافی، خط خالی یا تیتر جداکننده پشت سر هم ادغام شده‌اند.',
    'ادامهٔ متن صفحهٔ دوم بدون شکستگی یا فاصلهٔ میان پاراگراف‌ها دقیقاً پس از سطر قبلی قرار می‌گیرد تا متن کاملاً پیوسته باشد.',
    'ادامهٔ متن صفحهٔ سوم نیز با همان نظم و با space_before=0 و space_after=0 در ادامهٔ همان جریان پیوسته ذخیره می‌شود.',
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1.5">
          <h1 className="text-2xl font-bold tracking-tight text-stone-900">
            {t.wordHeading}
          </h1>
          <p className="text-sm text-stone-600 max-w-2xl leading-relaxed">
            {t.wordSub}
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-lg bg-[#ECEAE4] p-1 self-start sm:self-auto">
          {pages.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => setActivePage(p.id)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium whitespace-nowrap transition-colors ${
                activePage === p.id
                  ? 'bg-white text-stone-900 shadow-xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      <div className="flex justify-center rounded-xl border border-[#E5E2DC] bg-[#EEEDE9] px-4 py-8 sm:px-8 sm:py-10">
        <article
          className={`flex w-full flex-col justify-between bg-white border border-stone-200 shadow-sm transition-all duration-200 font-book ${
            isA4 ? 'max-w-[660px] min-h-[820px]' : 'max-w-[520px] min-h-[710px]'
          } px-10 py-10 sm:px-14 sm:py-12`}
          style={{fontFamily: `"${settings.font_name}", "B Nazanin", "Amiri", serif`}}
        >
          {activePage !== 'cover' ? (
            <header className="border-b border-[#CCCCCC] pb-2 text-right text-xs italic text-[#666666]">
              {title}
            </header>
          ) : (
            <div />
          )}

          {activePage === 'cover' && (
            <div className="my-auto flex flex-col items-center text-center">
              <h2 className="text-[32px] font-bold leading-snug text-[#8B0000]">
                {title}
              </h2>
              <div className="mt-6 mb-12 text-2xl text-[#8B0000]" aria-hidden="true">
                ❖
              </div>
              <div className="space-y-2 text-[14px] text-[#666666] tabular-nums">
                <p>
                  {t.wordBookId}: {d(bookId)}
                </p>
                <p>
                  {t.wordPagesTotal}: {d(pagesTotal)}
                </p>
                <p>{t.wordSource}</p>
                <p>
                  {t.wordDate}: {docDate}
                </p>
              </div>
            </div>
          )}

          {activePage === 'toc' && (
            <div className="my-8 flex-1 space-y-6 text-start">
              <h2 className="border-b-2 border-[#8B0000] pb-2 text-xl font-bold text-[#8B0000]">
                {t.wordTocTitle}
              </h2>
              <p className="rounded-md bg-stone-50 px-4 py-3 text-sm leading-7 text-[#666666]">
                {t.wordTocHint}
              </p>
            </div>
          )}

          {activePage === 'body' && (
            <div className="my-8 flex-1" dir="rtl">
              <p className="mb-4 text-center text-[11px] font-sans text-stone-500">
                {t.wordMergedBadge}
              </p>
              <div className="text-justify text-[17px] leading-[1.35] text-[#1A1A1A]">
                {mergedLines.map((line, idx) => (
                  <p key={idx} className="m-0 p-0">
                    {line}
                  </p>
                ))}
              </div>
            </div>
          )}

          {activePage === 'colophon' && (
            <div className="my-auto space-y-6 text-center">
              <h2 className="border-b-2 border-[#8B0000] pb-2 text-xl font-bold text-[#8B0000]">
                {t.wordColophon}
              </h2>
              <div className="space-y-2 text-[14px] text-[#666666] tabular-nums">
                <p>
                  {t.wordTitleLabel}: {title}
                </p>
                <p>
                  {t.wordBookId}: {d(bookId)}
                </p>
                <p>
                  {t.wordPagesTotal}: {d(pagesTotal)}
                </p>
                <p>
                  {t.wordPageSize}: {settings.page_size}
                </p>
                <p>
                  {t.wordFont}: {settings.font_name}
                </p>
                <p>
                  {t.wordDate}: {docDate}
                </p>
                <p>{t.wordGeneratedBy}</p>
              </div>
              <p className="pt-6 text-[13px] italic leading-7 text-[#666666]">
                {t.wordCopyright}
              </p>
            </div>
          )}

          {activePage !== 'cover' ? (
            <footer className="pt-4 text-center text-xs text-[#666666] tabular-nums">
              {t.wordPageLabel}{' '}
              {d(activePage === 'toc' ? 2 : activePage === 'body' ? 3 : 125)}
            </footer>
          ) : (
            <div className="text-center text-[11px] text-stone-400 tabular-nums">
              {t.wordSizeNote(isA4 ? '21 × 29.7' : '14.8 × 21')}
            </div>
          )}
        </article>
      </div>
    </div>
  );
}
