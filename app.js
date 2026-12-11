/* ==========================================================================
   CraftyNook Home — Логика каталога, мультиязычности (RU / EN) и фильтров
   Версия: v1.0.0
   ========================================================================== */

(function () {
  'use strict';

  const APP_VERSION = 'v1.0.0';
  const STORAGE_LANG_KEY = 'craftynook_home_lang_v1';
  const SUPPORTED_LANGS = ['ru', 'en'];

  // Ссылка на профиль Pinterest. После смены ника достаточно заменить адрес здесь
  // (и при желании в атрибутах href в index.html для работы без JavaScript).
  const PINTEREST_PROFILE_URL = 'https://www.pinterest.com/kuksinaalena77/';

  const I18N = {
    ru: {
      htmlLang: 'ru',
      pageTitle: 'CraftyNook Home — Бесплатные PDF-выкройки для шитья и вязания',
      pageDescription:
        'Бесплатные проверенные PDF-выкройки A4 в масштабе 1:1: подушки-овечки, мягкие игрушки, уютный текстиль для дома и вязаный декор с пошаговыми инструкциями.',
      ogTitle: 'CraftyNook Home — Бесплатные PDF-выкройки, шитьё и вязание для уютного дома',
      ogDescription:
        'Простые и проверенные выкройки подушек, игрушек и домашнего текстиля в формате PDF A4 (1:1). Удобно распечатать дома и сшить за вечер.',

      brandSub: 'Бесплатные PDF-выкройки, шитьё и вязание для уютного дома',
      pinterestHeader: 'Pinterest',
      pinterestFooter: 'Наш Pinterest',
      pinterestAria: 'Открыть профиль CraftyNook Home в Pinterest',

      heroKicker: 'PDF A4 · Масштаб 1:1 · Бесплатно',
      heroTitle: 'Уютные выкройки для дома, которые легко сшить за вечер',
      heroLead:
        'Здесь собраны простые и проверенные выкройки игрушек, декоративных подушек и домашнего текстиля в формате PDF A4 (масштаб 1:1) с контрольным квадратом и понятными шагами. Выбирайте проект, печатайте листы на обычном домашнем принтере и творите в удовольствие — без регистрации и сложных расчётов.',
      heroImgAlt:
        'Уютный рабочий стол для рукоделия: кремовое букле, бежевый вельвет, деревянный крючок с пряжей, винтажные ножницы, бумажная выкройка и чашка чая',

      catalogTitle: 'Каталог выкроек и мастер-классов',
      catalogDesc:
        'Выберите категорию, чтобы быстро найти подходящий проект для шитья или вязания.',
      tabAll: 'Все',
      tabPillowsToys: 'Подушки и игрушки',
      tabHomeTextiles: 'Текстиль для дома',
      tabCrochet: 'Вязание',
      emptyCatalog: 'В этой категории пока нет выкроек — новые мастер-классы появятся совсем скоро.',
      cardMetaAria: 'Особенности выкройки',

      benefitsTitle: 'Почему наши выкройки удобны',
      benefitsDesc:
        'Каждая выкройка продумана так, чтобы её было комфортно распечатать, склеить и сшить дома с первого раза.',
      benefit1Title: 'Точный масштаб 1:1',
      benefit1Text:
        'На каждом листе есть проверочный квадрат 5×5 см (2×2"), чтобы вы сразу убедились в правильности печати.',
      benefit2Title: 'Печать на домашнем принтере',
      benefit2Text:
        'Все лекала разбиты под стандартные листы A4 — не нужен плоттер или поход в типографию.',
      benefit3Title: 'Пошаговые инструкции',
      benefit3Text:
        'Подробные этапы работы, списки материалов и советы по аккуратной обработке каждой детали.',
      benefit4Title: 'Бесплатно и без регистрации',
      benefit4Text:
        'Открывайте мастер-класс и сразу скачивайте нужный размер PDF без подписок и паролей.',

      footerNote:
        'Все выкройки и мастер-классы предоставляются бесплатно и предназначены исключительно для личного творчества.'
    },
    en: {
      htmlLang: 'en',
      pageTitle: 'CraftyNook Home — Free Printable PDF Sewing & Crochet Patterns',
      pageDescription:
        'Free tested 1:1 scale A4 PDF patterns for cozy pillows, soft toys, home textiles, and crochet decor with clear step-by-step instructions.',
      ogTitle: 'CraftyNook Home — Free Printable PDF Patterns for Cozy Sewing & Crochet',
      ogDescription:
        'Simple, tested A4 PDF patterns (1:1 scale) for handmade pillows, plush toys, and cozy home textiles you can easily make in an evening.',

      brandSub: 'Free Printable PDF Patterns — Cozy Sewing & Crochet for Home',
      pinterestHeader: 'Pinterest',
      pinterestFooter: 'Follow on Pinterest',
      pinterestAria: 'Open CraftyNook Home profile on Pinterest',

      heroKicker: 'PDF A4 · 1:1 Scale · Free Access',
      heroTitle: 'Cozy Handmade Patterns You Can Easily Make in an Evening',
      heroLead:
        'Welcome to a curated collection of simple, tested patterns for pillows, plush toys, and home textiles in printable PDF A4 format (true 1:1 scale). Print the sheets on any home printer, check the test square, and enjoy stress-free sewing or crochet with clear step-by-step instructions.',
      heroImgAlt:
        'Cozy sunlit sewing and crochet craft table with cream bouclé fabric, beige corduroy, wooden crochet hook, cotton yarn, brass scissors, kraft paper pattern, and a cup of tea',

      catalogTitle: 'Pattern & Tutorial Catalog',
      catalogDesc:
        'Pick a category below to browse ready-to-print patterns and upcoming cozy projects.',
      tabAll: 'All',
      tabPillowsToys: 'Pillows & Toys',
      tabHomeTextiles: 'Home Textiles',
      tabCrochet: 'Crochet & Knitting',
      emptyCatalog: 'No patterns in this category yet — new tutorials are coming very soon.',
      cardMetaAria: 'Pattern highlights',

      benefitsTitle: 'Why Our Patterns Are Easy to Use',
      benefitsDesc:
        'Every pattern is designed for comfortable home printing and smooth, enjoyable crafting from start to finish.',
      benefit1Title: 'True 1:1 Scale',
      benefit1Text:
        'Each pattern includes a 5×5 cm (2×2") test square so you can verify exact print size in seconds.',
      benefit2Title: 'Home Printer Friendly',
      benefit2Text:
        'All templates are formatted for standard A4 sheets — no copy shop or wide-format plotter required.',
      benefit3Title: 'Step-by-Step Guides',
      benefit3Text:
        'Clear instructions, material checklists, and helpful tips so every stitch turns out neat.',
      benefit4Title: 'Free, No Sign-Up',
      benefit4Text:
        'Open any tutorial and download your PDF pattern right away with zero accounts or forms.',

      footerNote:
        'All patterns and tutorials are free and intended for personal, non-commercial crafting only.'
    }
  };

  let currentLang = 'ru';
  let currentCategory = 'all';

  function readStoredLang() {
    try {
      const saved = window.localStorage.getItem(STORAGE_LANG_KEY);
      return SUPPORTED_LANGS.includes(saved) ? saved : null;
    } catch (err) {
      console.warn('localStorage недоступен для чтения языка:', err);
      return null;
    }
  }

  function saveStoredLang(lang) {
    try {
      window.localStorage.setItem(STORAGE_LANG_KEY, lang);
    } catch (err) {
      console.warn('localStorage недоступен для сохранения языка:', err);
    }
  }

  // Приоритет определения языка:
  // 1) URL-параметр ?lang=ru или ?lang=en
  // 2) Сохранённый выбор в localStorage
  // 3) Язык браузера (navigator.language: ru -> русский, иначе -> английский)
  function detectInitialLang() {
    try {
      const params = new URLSearchParams(window.location.search);
      const urlLang = (params.get('lang') || '').toLowerCase().trim();
      if (SUPPORTED_LANGS.includes(urlLang)) {
        return urlLang;
      }
    } catch (err) {
      console.warn('Не удалось прочитать параметр lang из URL:', err);
    }

    const stored = readStoredLang();
    if (stored) {
      return stored;
    }

    const navLang = String(navigator.language || navigator.userLanguage || '').toLowerCase();
    return navLang.startsWith('ru') ? 'ru' : 'en';
  }

  function formatCount(count, lang) {
    if (lang === 'en') {
      return count === 1 ? 'Showing 1 pattern' : `Showing ${count} patterns`;
    }
    const mod10 = count % 10;
    const mod100 = count % 100;
    let word = 'выкроек';
    if (mod10 === 1 && mod100 !== 11) {
      word = 'выкройка';
    } else if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
      word = 'выкройки';
    }
    return `Показано: ${count} ${word}`;
  }

  function buildLocalizedHref(baseHref, lang) {
    try {
      const url = new URL(baseHref, window.location.href);
      url.searchParams.set('lang', lang);
      return url.toString();
    } catch (err) {
      console.warn('Некорректная ссылка карточки:', baseHref, err);
      const separator = baseHref.includes('?') ? '&' : '?';
      return `${baseHref}${separator}lang=${encodeURIComponent(lang)}`;
    }
  }

  function updateMetaTag(selector, value) {
    const el = document.querySelector(selector);
    if (el && typeof value === 'string') {
      el.setAttribute('content', value);
    }
  }

  function applyPinterestLinks() {
    document.querySelectorAll('[data-pinterest-link]').forEach((link) => {
      link.setAttribute('href', PINTEREST_PROFILE_URL);
    });
  }

  function updatePatternLinks(lang) {
    document.querySelectorAll('a[data-base-href]').forEach((link) => {
      const baseHref = link.getAttribute('data-base-href');
      if (baseHref) {
        link.setAttribute('href', buildLocalizedHref(baseHref, lang));
      }
    });
  }

  function applyFilter(category) {
    currentCategory = category || 'all';

    document.querySelectorAll('.filter-tab[data-filter]').forEach((btn) => {
      const isActive = btn.dataset.filter === currentCategory;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });

    const cards = document.querySelectorAll('.pattern-card');
    let visibleCount = 0;

    cards.forEach((card) => {
      const cardCat = card.dataset.category || '';
      const shouldShow = currentCategory === 'all' || cardCat === currentCategory;
      card.classList.toggle('is-hidden', !shouldShow);
      if (shouldShow) {
        visibleCount += 1;
      }
    });

    const emptyEl = document.getElementById('catalog-empty');
    if (emptyEl) {
      emptyEl.hidden = visibleCount > 0;
    }

    const countEl = document.getElementById('catalog-count');
    if (countEl) {
      countEl.textContent = formatCount(visibleCount, currentLang);
    }
  }

  function applyLanguage(lang, persistChoice) {
    const normalized = SUPPORTED_LANGS.includes(lang) ? lang : 'en';
    currentLang = normalized;
    const t = I18N[normalized];

    if (persistChoice) {
      saveStoredLang(normalized);
      try {
        const url = new URL(window.location.href);
        url.searchParams.set('lang', normalized);
        window.history.replaceState({}, '', url.toString());
      } catch (err) {
        console.warn('Не удалось обновить URL-параметр lang:', err);
      }
    }

    // Обновление <html lang>, <title>, <meta name="description"> и Open Graph
    document.documentElement.lang = t.htmlLang;
    document.title = t.pageTitle;
    updateMetaTag('meta[name="description"]', t.pageDescription);
    updateMetaTag('meta[property="og:title"]', t.ogTitle);
    updateMetaTag('meta[property="og:description"]', t.ogDescription);

    // Статичные тексты по словарю data-i18n
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.dataset.i18n;
      if (key && Object.prototype.hasOwnProperty.call(t, key)) {
        el.textContent = t[key];
      }
    });

    // Локализуемые aria-label и alt у статичных элементов
    document.querySelectorAll('[data-i18n-aria]').forEach((el) => {
      const key = el.dataset.i18nAria;
      if (key && Object.prototype.hasOwnProperty.call(t, key)) {
        el.setAttribute('aria-label', t[key]);
      }
    });

    document.querySelectorAll('[data-i18n-alt]').forEach((el) => {
      const key = el.dataset.i18nAlt;
      if (key && Object.prototype.hasOwnProperty.call(t, key)) {
        el.setAttribute('alt', t[key]);
      }
    });

    // Локализуемые карточки каталога через data-ru / data-en
    // (чтобы новые карточки можно было добавлять прямо в HTML без правки JS)
    const textAttr = normalized === 'ru' ? 'data-ru' : 'data-en';
    document.querySelectorAll('[data-ru][data-en]').forEach((el) => {
      const val = el.getAttribute(textAttr);
      if (val !== null) {
        el.textContent = val;
      }
    });

    const altAttr = normalized === 'ru' ? 'data-alt-ru' : 'data-alt-en';
    document.querySelectorAll('[data-alt-ru][data-alt-en]').forEach((el) => {
      const val = el.getAttribute(altAttr);
      if (val !== null) {
        el.setAttribute('alt', val);
      }
    });

    // Состояние кнопок переключателя языка
    document.querySelectorAll('.lang-btn[data-lang]').forEach((btn) => {
      const isActive = btn.dataset.lang === normalized;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });

    // Динамическая подстановка ?lang=ru или ?lang=en ко всем ссылкам на выкройки
    updatePatternLinks(normalized);

    // Обновление счётчика карточек в текущей категории
    applyFilter(currentCategory);
  }

  function init() {
    applyPinterestLinks();

    const versionEl = document.getElementById('app-version');
    if (versionEl) {
      versionEl.textContent = APP_VERSION;
    }

    document.querySelectorAll('.lang-btn[data-lang]').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyLanguage(btn.dataset.lang, true);
      });
    });

    document.querySelectorAll('.filter-tab[data-filter]').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyFilter(btn.dataset.filter);
      });
    });

    const initialLang = detectInitialLang();
    applyLanguage(initialLang, false);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
