import appPy from '../../maxtoota/app.py?raw';
import corePy from '../../maxtoota/core.py?raw';
import statePy from '../../maxtoota/state.py?raw';
import requirementsTxt from '../../maxtoota/requirements.txt?raw';
import pyprojectToml from '../../maxtoota/pyproject.toml?raw';
import readmeMd from '../../maxtoota/README.md?raw';
import buildWindowsYml from '../../maxtoota/.github/workflows/build-windows.yml?raw';
import buildAndroidYml from '../../maxtoota/.github/workflows/build-android.yml?raw';
import gitignoreTxt from '../../maxtoota/.gitignore?raw';

export type AppLanguage = 'fa' | 'ar' | 'en' | 'he';
export type BookStatus = 'idle' | 'running' | 'done' | 'error' | 'stopped';

export interface BookItem {
  url: string;
  book_id: number;
  start_page: number;
  slug: string;
  title: string;
  status: BookStatus;
  pages_ok: number;
  pages_total: number;
}

export interface MaxtootaSettings {
  delay: number;
  font_name: string;
  page_size: 'A5' | 'A4';
  max_concurrent: number;
  output_dir: string;
  max_retries: number;
  language: AppLanguage;
}

export interface ProjectFile {
  path: string;
  label: string;
  category: 'python' | 'config' | 'workflow' | 'docs' | 'asset';
  language: 'python' | 'toml' | 'text' | 'yaml' | 'markdown' | 'image';
  content?: string;
  imageUrl?: string;
}

export const LANGUAGE_LIST: {code: AppLanguage; label: string; dir: 'rtl' | 'ltr'}[] = [
  {code: 'fa', label: 'فارسی', dir: 'rtl'},
  {code: 'ar', label: 'العربية', dir: 'rtl'},
  {code: 'en', label: 'English', dir: 'ltr'},
  {code: 'he', label: 'עברית', dir: 'rtl'},
];

export const DEFAULT_SETTINGS: MaxtootaSettings = {
  delay: 1.5,
  font_name: 'B Nazanin',
  page_size: 'A5',
  max_concurrent: 4,
  output_dir: '',
  max_retries: 6,
  language: 'fa',
};

export interface LocaleBundle {
  dir: 'rtl' | 'ltr';
  brand: string;
  navPreview: string;
  navFiles: string;
  navWord: string;
  downloadZip: string;
  appTitle: string;
  previewHeading: string;
  previewSub: string;
  tabMain: string;
  tabSettings: string;
  add: string;
  quickSample: string;
  bookWord: string;
  start: string;
  stop: string;
  openOutput: string;
  savedNote: string;
  emptyTitle: string;
  emptyHint: string;
  idLabel: string;
  ofPages: string;
  pageWord: string;
  startPageLabel: string;
  rebuildWord: string;
  deleteBook: string;
  liveLog: string;
  recentLines: string;
  totalBooks: string;
  completedBooks: string;
  totalPages: string;
  outputLabel: string;
  fontLabel: string;
  settingsHeading: string;
  settingsSub: string;
  languageLabel: string;
  delayLabel: string;
  pageSizeLabel: string;
  concurrencyLabel: string;
  concurrencyUnit: string;
  retriesLabel: string;
  outputDirLabel: string;
  saveSettings: string;
  settingsSaved: string;
  settingsInvalid: string;
  fontNote: string;
  invalidUrl: string;
  duplicateUrl: (id: string) => string;
  addedUrl: (id: string, page: string) => string;
  stopFirst: string;
  emptyQueue: string;
  allDone: string;
  readyLog: string;
  status: Record<BookStatus, string>;
  filesHeading: string;
  filesSub: string;
  downloadAll: string;
  copyCode: string;
  copied: string;
  downloadFile: string;
  linesWord: string;
  winCardTitle: string;
  winCardDesc: string;
  apkCardTitle: string;
  apkCardDesc: string;
  iconTitle: string;
  iconSub: string;
  wordHeading: string;
  wordSub: string;
  wordPages: {cover: string; toc: string; body: string; colophon: string};
  wordBookId: string;
  wordPagesTotal: string;
  wordSource: string;
  wordDate: string;
  wordTocTitle: string;
  wordTocHint: string;
  wordColophon: string;
  wordTitleLabel: string;
  wordPageSize: string;
  wordFont: string;
  wordGeneratedBy: string;
  wordCopyright: string;
  wordMergedBadge: string;
  wordPageLabel: string;
  wordSizeNote: (dims: string) => string;
  footerText: string;
}

export const I18N: Record<AppLanguage, LocaleBundle> = {
  fa: {
    dir: 'rtl',
    brand: 'مخطوطه',
    navPreview: 'پیش‌نمایش',
    navFiles: 'فایل‌های پروژه',
    navWord: 'خروجی Word',
    downloadZip: 'دانلود ZIP',
    appTitle: 'مخطوطه — دانلودر کتاب‌های ablibrary',
    previewHeading: 'پیش‌نمایش تعاملی برنامهٔ مخطوطه',
    previewSub:
      'رابط چندزبانهٔ پایتون/Flet با آیکون اختصاصی، اعتبارسنجی نشانی‌های ablibrary.net، مدیریت صف همزمان و ادغام پیوستهٔ متن در Word بدون فاصله.',
    tabMain: 'صفحهٔ اصلی',
    tabSettings: 'تنظیمات',
    add: 'افزودن',
    quickSample: 'نمونهٔ سریع:',
    bookWord: 'کتاب',
    start: 'شروع دانلود',
    stop: 'توقف',
    openOutput: 'باز کردن پوشهٔ خروجی',
    savedNote: 'پیشرفت در مرورگر ذخیره می‌شود (مشابه state.json)',
    emptyTitle: 'هنوز کتابی به فهرست اضافه نشده است.',
    emptyHint: 'نشانی یک کتاب از سایت ablibrary.net را وارد کنید یا از نمونه‌های سریع بالا استفاده نمایید.',
    idLabel: 'شناسه',
    ofPages: 'از',
    pageWord: 'صفحه',
    startPageLabel: 'شروع: ص',
    rebuildWord: 'ساخت مجدد Word',
    deleteBook: 'حذف کتاب',
    liveLog: 'گزارش زنده',
    recentLines: 'از ۱۰۰ خط اخیر',
    totalBooks: 'کل کتاب‌ها',
    completedBooks: 'تکمیل‌شده',
    totalPages: 'مجموع صفحات دانلودشده',
    outputLabel: 'اندازهٔ خروجی',
    fontLabel: 'فونت',
    settingsHeading: 'تنظیمات دانلود و تولید فایل Word',
    settingsSub: 'تغییرات زبان، اندازهٔ صفحه و فونت فوراً در کل برنامه و پیش‌نمایش Word اعمال می‌شود.',
    languageLabel: 'زبان برنامه',
    delayLabel: 'فاصلهٔ بین صفحات (ثانیه)',
    pageSizeLabel: 'اندازهٔ صفحه',
    concurrencyLabel: 'سقف دانلود همزمان',
    concurrencyUnit: 'کتاب همزمان',
    retriesLabel: 'تعداد تلاش مجدد',
    outputDirLabel: 'پوشهٔ خروجی (خالی = کنار برنامه)',
    saveSettings: 'ذخیرهٔ تنظیمات',
    settingsSaved: 'تنظیمات با موفقیت ذخیره شد.',
    settingsInvalid: 'مقادیر عددی را به‌درستی وارد کنید (تلاش مجدد ۱ تا ۲۰، همزمانی ۱ تا ۸).',
    fontNote: 'برای نمایش صحیح فونت در فایل خروجی Word، لطفاً فونت B Nazanin را روی سیستم خود نصب کنید.',
    invalidUrl: 'نشانی واردشده معتبر نیست. مثال: https://ablibrary.net/book_content/b/17696/1?lang=ar',
    duplicateUrl: (id) => `کتاب ${id} قبلاً در فهرست افزوده شده است.`,
    addedUrl: (id, p) => `کتاب ${id} با موفقیت افزوده شد (شروع از صفحهٔ ${p}).`,
    stopFirst: 'ابتدا دانلود را متوقف کنید، سپس کتاب را حذف نمایید.',
    emptyQueue: 'فهرست کتاب‌ها خالی است.',
    allDone: 'همهٔ کتاب‌های فهرست قبلاً تکمیل شده‌اند.',
    readyLog: 'برنامهٔ مخطوطه آماده است.',
    status: {
      idle: 'آماده',
      running: 'در حال دانلود',
      done: 'تکمیل شده',
      error: 'خطا',
      stopped: 'متوقف‌شده',
    },
    filesHeading: 'فایل‌های پروژهٔ maxtoota',
    filesSub:
      'تمام فایل‌های پایتون بدون کامنت، آیکون‌های PNG و ICO، تنظیمات Flet و ورک‌فلوهای GitHub Actions برای ساخت خودکار ویندوز و اندروید.',
    downloadAll: 'دانلود همه (ZIP)',
    copyCode: 'کپی کد',
    copied: 'کپی شد',
    downloadFile: 'دانلود فایل',
    linesWord: 'خط',
    winCardTitle: 'ساخت خروجی ویندوز (EXE)',
    winCardDesc: 'فایل .github/workflows/build-windows.yml خروجی maxtoota-windows را در Artifacts منتشر می‌کند.',
    apkCardTitle: 'ساخت خروجی اندروید (APK)',
    apkCardDesc: 'فایل .github/workflows/build-android.yml خروجی maxtoota-android را تولید می‌کند.',
    iconTitle: 'آیکون‌های رسمی مخطوطه (PNG و ICO)',
    iconSub: 'assets/icon.png (۵۱۲×۵۱۲) و assets/icon.ico (چنداندازه) برای ویندوز، اندروید و پنجرهٔ برنامه.',
    wordHeading: 'پیش‌نمایش قالب فایل Word (ادغام پیوسته)',
    wordSub:
      'در نسخهٔ جدید، تمام فایل‌های متنی صفحات به‌صورت پیوسته و بدون هیچ فاصلهٔ اضافی، خط خالی یا تیتر جداکننده در فایل Word ادغام می‌شوند.',
    wordPages: {cover: 'صفحهٔ عنوان', toc: 'فهرست مطالب', body: 'متن ادغام‌شده', colophon: 'شناسنامه'},
    wordBookId: 'شناسهٔ کتاب',
    wordPagesTotal: 'کل صفحات',
    wordSource: 'منبع: ablibrary.net',
    wordDate: 'تاریخ تهیه',
    wordTocTitle: 'فهرست مطالب',
    wordTocHint: 'برای به‌روزرسانی فهرست مطالب، در Word روی این متن کلیک راست کرده و Update Field را بزنید.',
    wordColophon: 'شناسنامهٔ نسخه',
    wordTitleLabel: 'عنوان کتاب',
    wordPageSize: 'اندازهٔ صفحه',
    wordFont: 'قلم مورد استفاده',
    wordGeneratedBy: 'تهیه‌شده با نرم‌افزار مخطوطه · github.com/kanashi13',
    wordCopyright: 'کلیهٔ حقوق معنوی اثر متعلق به صاحب اثر و ناشر اصلی می‌باشد. این نسخه صرفاً برای مطالعه و پژوهش شخصی تهیه شده است.',
    wordMergedBadge: 'تمام صفحات متنی بدون فاصله و بدون خط خالی ادغام شده‌اند',
    wordPageLabel: 'صفحهٔ',
    wordSizeNote: (dims) => `اندازهٔ واقعی در Word: ${dims} سانتی‌متر · ادغام متن بدون فاصله`,
    footerText: 'مخطوطه (maxtoota)',
  },
  ar: {
    dir: 'rtl',
    brand: 'مخطوطه',
    navPreview: 'المعاينة',
    navFiles: 'ملفات المشروع',
    navWord: 'مخرجات Word',
    downloadZip: 'تنزيل ZIP',
    appTitle: 'مخطوطه — محمّل كتب ablibrary',
    previewHeading: 'المعاينة التفاعلية لتطبيق مخطوطه',
    previewSub:
      'واجهة متعددة اللغات بـ Python/Flet مع أيقونة مخصصة، تحقق من روابط ablibrary.net، تحميل متزامن، ودمج متصل للنصوص في Word بلا فواصل.',
    tabMain: 'الصفحة الرئيسية',
    tabSettings: 'الإعدادات',
    add: 'إضافة',
    quickSample: 'نموذج سريع:',
    bookWord: 'كتاب',
    start: 'بدء التحميل',
    stop: 'إيقاف',
    openOutput: 'فتح مجلد الإخراج',
    savedNote: 'يُحفظ التقدم في المتصفح (مشابه لـ state.json)',
    emptyTitle: 'لم يُضف أي كتاب إلى القائمة بعد.',
    emptyHint: 'أدخل رابط كتاب من ablibrary.net أو اختر أحد النماذج السريعة أعلاه.',
    idLabel: 'المعرّف',
    ofPages: 'من',
    pageWord: 'صفحة',
    startPageLabel: 'البدء: ص',
    rebuildWord: 'إعادة إنشاء Word',
    deleteBook: 'حذف الكتاب',
    liveLog: 'السجل المباشر',
    recentLines: 'من آخر ١٠٠ سطر',
    totalBooks: 'إجمالي الكتب',
    completedBooks: 'المكتملة',
    totalPages: 'مجموع الصفحات المحمّلة',
    outputLabel: 'حجم الإخراج',
    fontLabel: 'الخط',
    settingsHeading: 'إعدادات التحميل وإنشاء ملف Word',
    settingsSub: 'تُطبّق تغييرات اللغة وحجم الصفحة والخط فوراً على التطبيق ومعاينة Word.',
    languageLabel: 'لغة التطبيق',
    delayLabel: 'الفاصل بين الصفحات (ثانية)',
    pageSizeLabel: 'حجم الصفحة',
    concurrencyLabel: 'الحد الأقصى للتحميل المتزامن',
    concurrencyUnit: 'كتب متزامنة',
    retriesLabel: 'عدد المحاولات',
    outputDirLabel: 'مجلد الإخراج (فارغ = بجانب التطبيق)',
    saveSettings: 'حفظ الإعدادات',
    settingsSaved: 'تم حفظ الإعدادات بنجاح.',
    settingsInvalid: 'يرجى إدخال قيم رقمية صحيحة (المحاولات ١–٢٠، التزامن ١–٨).',
    fontNote: 'لعرض الخط بشكل صحيح في Word، يرجى تثبيت خط B Nazanin على نظامك.',
    invalidUrl: 'الرابط غير صالح. مثال: https://ablibrary.net/book_content/b/17696/1?lang=ar',
    duplicateUrl: (id) => `الكتاب ${id} مضاف مسبقاً إلى القائمة.`,
    addedUrl: (id, p) => `تمت إضافة الكتاب ${id} بنجاح (يبدأ من الصفحة ${p}).`,
    stopFirst: 'أوقف التحميل أولاً قبل حذف الكتاب.',
    emptyQueue: 'قائمة الكتب فارغة.',
    allDone: 'جميع الكتب مكتملة مسبقاً.',
    readyLog: 'تطبيق مخطوطه جاهز.',
    status: {
      idle: 'جاهز',
      running: 'جارٍ التحميل',
      done: 'مكتمل',
      error: 'خطأ',
      stopped: 'متوقف',
    },
    filesHeading: 'ملفات مشروع maxtoota',
    filesSub:
      'جميع ملفات Python بلا تعليقات، وأيقونات PNG و ICO، وإعدادات Flet، ومسارات GitHub Actions لبناء Windows و Android.',
    downloadAll: 'تنزيل الكل (ZIP)',
    copyCode: 'نسخ الكود',
    copied: 'تم النسخ',
    downloadFile: 'تنزيل الملف',
    linesWord: 'سطر',
    winCardTitle: 'بناء نسخة ويندوز (EXE)',
    winCardDesc: 'يقوم .github/workflows/build-windows.yml بنشر حزمة maxtoota-windows في Artifacts.',
    apkCardTitle: 'بناء نسخة أندرويد (APK)',
    apkCardDesc: 'يقوم .github/workflows/build-android.yml بإنشاء حزمة maxtoota-android.',
    iconTitle: 'الأيقونات الرسمية لتطبيق مخطوطه',
    iconSub: 'assets/icon.png (٥١٢×٥١٢) و assets/icon.ico متعددة الأحجام لنظامي Windows و Android.',
    wordHeading: 'معاينة قالب Word (دمج متصل)',
    wordSub: 'تُدمج جميع الصفحات النصية بشكل متصل بدون فواصل أو أسطر فارغة أو عناوين فاصلة داخل ملف Word.',
    wordPages: {cover: 'صفحة الغلاف', toc: 'فهرس المحتويات', body: 'النص المدمج', colophon: 'بطاقة النسخة'},
    wordBookId: 'معرّف الكتاب',
    wordPagesTotal: 'إجمالي الصفحات',
    wordSource: 'المصدر: ablibrary.net',
    wordDate: 'تاريخ الإعداد',
    wordTocTitle: 'فهرس المحتويات',
    wordTocHint: 'لتحديث فهرس المحتويات في Word انقر بزر الفأرة الأيمن واختر Update Field.',
    wordColophon: 'بطاقة النسخة',
    wordTitleLabel: 'عنوان الكتاب',
    wordPageSize: 'حجم الصفحة',
    wordFont: 'الخط المستخدم',
    wordGeneratedBy: 'تم الإنشاء بواسطة مخطوطه · github.com/kanashi13',
    wordCopyright: 'جميع الحقوق الفكرية محفوظة للمؤلف والناشر الأصلي. أُعدّت هذه النسخة للمطالعة والبحث الشخصي فقط.',
    wordMergedBadge: 'تم دمج جميع النصوص بدون فواصل أو أسطر فارغة',
    wordPageLabel: 'صفحة',
    wordSizeNote: (dims) => `الحجم الفعلي في Word: ${dims} سم · دمج نصي بلا فواصل`,
    footerText: 'مخطوطه (maxtoota)',
  },
  en: {
    dir: 'ltr',
    brand: 'Maxtoota',
    navPreview: 'Preview',
    navFiles: 'Project Files',
    navWord: 'Word Output',
    downloadZip: 'Download ZIP',
    appTitle: 'Maxtoota (مخطوطه) — ablibrary Downloader',
    previewHeading: 'Interactive Maxtoota App Preview',
    previewSub:
      'Multilingual Python/Flet downloader with custom PNG/ICO icons, URL validation, concurrent queue control, and zero-gap continuous Word merging.',
    tabMain: 'Home',
    tabSettings: 'Settings',
    add: 'Add',
    quickSample: 'Quick sample:',
    bookWord: 'Book',
    start: 'Start Download',
    stop: 'Stop',
    openOutput: 'Open Output Folder',
    savedNote: 'Progress persists locally (mirrors state.json)',
    emptyTitle: 'No books added yet.',
    emptyHint: 'Paste an ablibrary.net book URL above or try one of the quick samples.',
    idLabel: 'ID',
    ofPages: 'of',
    pageWord: 'pages',
    startPageLabel: 'Start: p',
    rebuildWord: 'Rebuild Word',
    deleteBook: 'Remove book',
    liveLog: 'Live Log',
    recentLines: 'of last 100 lines',
    totalBooks: 'Total books',
    completedBooks: 'Completed',
    totalPages: 'Total pages downloaded',
    outputLabel: 'Output size',
    fontLabel: 'Font',
    settingsHeading: 'Download & Word Export Settings',
    settingsSub: 'Language, page size, and font updates apply immediately to the app and Word preview.',
    languageLabel: 'App Language',
    delayLabel: 'Delay between pages (seconds)',
    pageSizeLabel: 'Page Size',
    concurrencyLabel: 'Max Concurrent Downloads',
    concurrencyUnit: 'books',
    retriesLabel: 'Max Retries',
    outputDirLabel: 'Output Folder (empty = next to app)',
    saveSettings: 'Save Settings',
    settingsSaved: 'Settings saved successfully.',
    settingsInvalid: 'Enter valid numeric values (retries 1–20, concurrency 1–8).',
    fontNote: 'Install B Nazanin on your system for accurate Persian/Arabic rendering in Word.',
    invalidUrl: 'Invalid URL. Example: https://ablibrary.net/book_content/b/17696/1?lang=ar',
    duplicateUrl: (id) => `Book ${id} is already in the queue.`,
    addedUrl: (id, p) => `Book ${id} added (starts at page ${p}).`,
    stopFirst: 'Stop active downloads before removing this book.',
    emptyQueue: 'The book queue is empty.',
    allDone: 'All books in the list are already completed.',
    readyLog: 'Maxtoota is ready.',
    status: {
      idle: 'Idle',
      running: 'Downloading',
      done: 'Done',
      error: 'Error',
      stopped: 'Stopped',
    },
    filesHeading: 'maxtoota Project Files',
    filesSub:
      'Complete comment-free Python source files, PNG & ICO app icons, Flet config, and GitHub Actions workflows for Windows and Android.',
    downloadAll: 'Download All (ZIP)',
    copyCode: 'Copy',
    copied: 'Copied',
    downloadFile: 'Download',
    linesWord: 'lines',
    winCardTitle: 'Windows Build (EXE)',
    winCardDesc: '.github/workflows/build-windows.yml publishes maxtoota-windows to GitHub Actions Artifacts.',
    apkCardTitle: 'Android Build (APK)',
    apkCardDesc: '.github/workflows/build-android.yml builds and uploads the maxtoota-android APK.',
    iconTitle: 'Official Maxtoota Icons (PNG & ICO)',
    iconSub: 'assets/icon.png (512x512) and multi-size assets/icon.ico for Windows, Android, and desktop window icon.',
    wordHeading: 'Word Output Preview (Continuous Merge)',
    wordSub:
      'All extracted text pages are merged continuously in Word with zero spacing, no blank lines, and no separator headings.',
    wordPages: {cover: 'Cover', toc: 'Contents', body: 'Merged Text', colophon: 'Colophon'},
    wordBookId: 'Book ID',
    wordPagesTotal: 'Total Pages',
    wordSource: 'Source: ablibrary.net',
    wordDate: 'Generated On',
    wordTocTitle: 'Table of Contents',
    wordTocHint: 'Right-click this field in Word and select Update Field to refresh the table of contents.',
    wordColophon: 'Colophon',
    wordTitleLabel: 'Book Title',
    wordPageSize: 'Page Size',
    wordFont: 'Font',
    wordGeneratedBy: 'Generated with Maxtoota (مخطوطه) · github.com/kanashi13',
    wordCopyright: 'All rights remain with the original author and publisher. Prepared for personal study and research.',
    wordMergedBadge: 'All text pages merged continuously with zero gaps',
    wordPageLabel: 'Page',
    wordSizeNote: (dims) => `Actual Word size: ${dims} cm · continuous zero-gap merge`,
    footerText: 'مخطوطه (maxtoota)',
  },
  he: {
    dir: 'rtl',
    brand: 'مخطوطه',
    navPreview: 'תצוגה מקדימה',
    navFiles: 'קבצי הפרויקט',
    navWord: 'פלט Word',
    downloadZip: 'הורדת ZIP',
    appTitle: 'مخطوطه (maxtoota) — הורדת ספרים מ-ablibrary',
    previewHeading: 'תצוגה מקדימה אינטראקטיבית של مخطوطه',
    previewSub:
      'ממשק רב-לשוני ב-Python/Flet עם אייקון מותאם, אימות קישורים, תור הורדות מקבילי ומיזוג רציף של טקסט ל-Word ללא רווחים.',
    tabMain: 'ראשי',
    tabSettings: 'הגדרות',
    add: 'הוספה',
    quickSample: 'דוגמה מהירה:',
    bookWord: 'ספר',
    start: 'התחל הורדה',
    stop: 'עצור',
    openOutput: 'פתח תיקיית פלט',
    savedNote: 'ההתקדמות נשמרת בדפדפן (בדומה ל-state.json)',
    emptyTitle: 'עדיין לא נוספו ספרים לרשימה.',
    emptyHint: 'הדביקו קישור מ-ablibrary.net או בחרו דוגמה מהירה למעלה.',
    idLabel: 'מזהה',
    ofPages: 'מתוך',
    pageWord: 'עמודים',
    startPageLabel: 'התחלה: עמ׳',
    rebuildWord: 'בנייה מחדש של Word',
    deleteBook: 'מחק ספר',
    liveLog: 'יומן חי',
    recentLines: 'מתוך 100 שורות אחרונות',
    totalBooks: 'סה״כ ספרים',
    completedBooks: 'הושלמו',
    totalPages: 'סה״כ עמודים שהורדו',
    outputLabel: 'גודל פלט',
    fontLabel: 'גופן',
    settingsHeading: 'הגדרות הורדה ויצירת Word',
    settingsSub: 'שינויי שפה, גודל עמוד וגופן חלים מיידית באפליקציה ובתצוגת Word.',
    languageLabel: 'שפת הממשק',
    delayLabel: 'השהיה בין עמודים (שניות)',
    pageSizeLabel: 'גודל עמוד',
    concurrencyLabel: 'מגבלת הורדות מקבילות',
    concurrencyUnit: 'ספרים',
    retriesLabel: 'מספר ניסיונות חוזרים',
    outputDirLabel: 'תיקיית פלט (ריק = ליד התוכנה)',
    saveSettings: 'שמירת הגדרות',
    settingsSaved: 'ההגדרות נשמרו בהצלחה.',
    settingsInvalid: 'יש להזין ערכים מספריים תקינים (ניסיונות 1–20, מקביליות 1–8).',
    fontNote: 'להצגה תקינה של פרסית וערבית ב-Word, יש להתקין את הגופן B Nazanin.',
    invalidUrl: 'כתובת לא תקינה. דוגמה: https://ablibrary.net/book_content/b/17696/1?lang=ar',
    duplicateUrl: (id) => `ספר ${id} כבר נמצא ברשימה.`,
    addedUrl: (id, p) => `ספר ${id} נוסף בהצלחה (התחלה מעמוד ${p}).`,
    stopFirst: 'עצרו את ההורדה לפני מחיקת הספר.',
    emptyQueue: 'רשימת הספרים ריקה.',
    allDone: 'כל הספרים ברשימה כבר הושלמו.',
    readyLog: 'مخطوطه מוכנה לעבודה.',
    status: {
      idle: 'מוכן',
      running: 'מוריד',
      done: 'הושלם',
      error: 'שגיאה',
      stopped: 'נעצר',
    },
    filesHeading: 'קבצי הפרויקט maxtoota',
    filesSub:
      'כל קבצי ה-Python ללא הערות, אייקוני PNG ו-ICO, הגדרות Flet ותהליכי GitHub Actions לבנייה ל-Windows ו-Android.',
    downloadAll: 'הורד הכל (ZIP)',
    copyCode: 'העתקה',
    copied: 'הועתק',
    downloadFile: 'הורדה',
    linesWord: 'שורות',
    winCardTitle: 'בנייה ל-Windows (EXE)',
    winCardDesc: 'הקובץ .github/workflows/build-windows.yml מפרסם את maxtoota-windows ב-Artifacts.',
    apkCardTitle: 'בנייה ל-Android (APK)',
    apkCardDesc: 'הקובץ .github/workflows/build-android.yml יוצר ומעלה את maxtoota-android.',
    iconTitle: 'אייקונים רשמיים של مخطوطه (PNG ו-ICO)',
    iconSub: 'assets/icon.png (512x512) ו-assets/icon.ico רב-גדלי עבור Windows ו-Android.',
    wordHeading: 'תצוגה מקדימה של Word (מיזוג רציף)',
    wordSub: 'כל עמודי הטקסט ממוזגים ברצף בקובץ Word ללא רווחים, ללא שורות ריקות וללא כותרות מפרידות.',
    wordPages: {cover: 'שער', toc: 'תוכן עניינים', body: 'טקסט ממוזג', colophon: 'פרטי מהדורה'},
    wordBookId: 'מזהה ספר',
    wordPagesTotal: 'סה״כ עמודים',
    wordSource: 'מקור: ablibrary.net',
    wordDate: 'תאריך הפקה',
    wordTocTitle: 'תוכן עניינים',
    wordTocHint: 'לעדכון תוכן העניינים ב-Word לחצו לחיצה ימנית ובחרו Update Field.',
    wordColophon: 'פרטי מהדורה',
    wordTitleLabel: 'שם הספר',
    wordPageSize: 'גודל עמוד',
    wordFont: 'גופן',
    wordGeneratedBy: 'הופק באמצעות مخطوطه (maxtoota) · github.com/kanashi13',
    wordCopyright: 'כל הזכויות שמורות למחבר ולמוציא לאור המקורי. עותק זה הוכן לעיון ולמחקר אישי בלבד.',
    wordMergedBadge: 'כל עמודי הטקסט ממוזגים ברצף ללא רווחים',
    wordPageLabel: 'עמוד',
    wordSizeNote: (dims) => `גודל אמיתי ב-Word: ${dims} ס״מ · מיזוג רציף ללא רווחים`,
    footerText: 'مخطوطه (maxtoota)',
  },
};

export const STATUS_CLASSES: Record<BookStatus, string> = {
  idle: 'text-slate-600 bg-slate-100',
  running: 'text-blue-800 bg-blue-50',
  done: 'text-emerald-800 bg-emerald-50',
  error: 'text-red-800 bg-red-50',
  stopped: 'text-amber-800 bg-amber-50',
};

export const PROJECT_FILES: ProjectFile[] = [
  {path: 'app.py', label: 'app.py', category: 'python', language: 'python', content: appPy},
  {path: 'core.py', label: 'core.py', category: 'python', language: 'python', content: corePy},
  {path: 'state.py', label: 'state.py', category: 'python', language: 'python', content: statePy},
  {path: 'pyproject.toml', label: 'pyproject.toml', category: 'config', language: 'toml', content: pyprojectToml},
  {path: 'requirements.txt', label: 'requirements.txt', category: 'config', language: 'text', content: requirementsTxt},
  {path: 'assets/icon.png', label: 'assets/icon.png', category: 'asset', language: 'image', imageUrl: '/maxtoota/icon.png'},
  {path: 'assets/icon.ico', label: 'assets/icon.ico', category: 'asset', language: 'image', imageUrl: '/maxtoota/icon.ico'},
  {path: '.github/workflows/build-windows.yml', label: '.github/workflows/build-windows.yml', category: 'workflow', language: 'yaml', content: buildWindowsYml},
  {path: '.github/workflows/build-android.yml', label: '.github/workflows/build-android.yml', category: 'workflow', language: 'yaml', content: buildAndroidYml},
  {path: '.gitignore', label: '.gitignore', category: 'config', language: 'text', content: gitignoreTxt},
  {path: 'README.md', label: 'README.md', category: 'docs', language: 'markdown', content: readmeMd},
];

const PERSIAN_DIGITS = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];
const ARABIC_DIGITS = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
const JALALI_MONTHS = [
  'فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
  'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند',
];

export function formatDigits(value: string | number, lang: AppLanguage = 'fa'): string {
  const s = String(value);
  if (lang === 'fa') return s.replace(/\d/g, (d) => PERSIAN_DIGITS[Number(d)] ?? d);
  if (lang === 'ar') return s.replace(/\d/g, (d) => ARABIC_DIGITS[Number(d)] ?? d);
  return s;
}

const ALLOWED_HOSTS = new Set(['ablibrary.net', 'www.ablibrary.net']);

export function extractBookId(url: string): number | null {
  const raw = url.trim();
  if (!raw || raw.length > 2048) return null;
  let parsed: URL;
  try {
    parsed = new URL(raw);
  } catch {
    return null;
  }
  if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') return null;
  if (!ALLOWED_HOSTS.has(parsed.hostname.toLowerCase())) return null;
  const match = parsed.pathname.match(/^\/book_content\/b\/(\d+)(?:\/|$)/);
  if (!match) return null;
  const parsedId = Number.parseInt(match[1], 10);
  return Number.isFinite(parsedId) && parsedId > 0 ? parsedId : null;
}

export function extractStartPage(url: string): number {
  if (extractBookId(url) === null) return 1;
  try {
    const parsed = new URL(url.trim());
    const match = parsed.pathname.match(/^\/book_content\/b\/\d+\/(\d+)(?:\/|$)/);
    if (!match) return 1;
    const parsedPage = Number.parseInt(match[1], 10);
    return Number.isFinite(parsedPage) && parsedPage >= 1 ? parsedPage : 1;
  } catch {
    return 1;
  }
}

export function gregorianToJalali(gyInput: number, gm: number, gd: number): [number, number, number] {
  const gdm = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334];
  let gy = gyInput;
  let jy = gy > 1600 ? 979 : 0;
  gy -= gy > 1600 ? 1600 : 621;
  const gy2 = gm > 2 ? gy + 1 : gy;
  let days =
    365 * gy +
    Math.floor((gy2 + 3) / 4) -
    Math.floor((gy2 + 99) / 100) +
    Math.floor((gy2 + 399) / 400) -
    80 +
    gd +
    gdm[gm - 1];
  jy += 33 * Math.floor(days / 12053);
  days %= 12053;
  jy += 4 * Math.floor(days / 1461);
  days %= 1461;
  if (days > 365) {
    jy += Math.floor((days - 1) / 365);
    days = (days - 1) % 365;
  }
  const jm = days < 186 ? 1 + Math.floor(days / 31) : 7 + Math.floor((days - 186) / 30);
  const jd = days < 186 ? 1 + (days % 31) : 1 + ((days - 186) % 30);
  return [jy, jm, jd];
}

export function formatDocDate(lang: AppLanguage = 'fa'): string {
  const now = new Date();
  if (lang === 'fa') {
    const [jy, jm, jd] = gregorianToJalali(now.getFullYear(), now.getMonth() + 1, now.getDate());
    return `${formatDigits(jd, 'fa')} ${JALALI_MONTHS[jm - 1] ?? jm} ${formatDigits(jy, 'fa')}`;
  }
  return now.toISOString().slice(0, 10);
}

export function formatBytes(bytes: number, lang: AppLanguage): string {
  if (bytes < 1024) return `${formatDigits(bytes, lang)} B`;
  return `${formatDigits((bytes / 1024).toFixed(1), lang)} KB`;
}
