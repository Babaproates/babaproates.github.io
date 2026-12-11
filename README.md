# CraftyNook Home (`v1.0.0`)

Главная страница-каталог рукодельного сайта **CraftyNook Home** для GitHub Pages:
https://vika01083515559.github.io/

## Что входит в проект

- `index.html` — главная страница-каталог (RU / EN, SEO, Open Graph, Яндекс.Метрика, место `<!-- YANDEX_VERIFICATION_META -->` для подтверждения прав).
- `styles.css` — тёплая палитра в стиле `square-sheep-pillow`, крупный контрастный шрифт для комфортного чтения на смартфонах и ПК.
- `app.js` — переключение языка `RU | EN` (`?lang=` → `localStorage` → `navigator.language`), динамическое добавление `?lang=ru|en` к ссылкам выкроек, фильтрация по категориям и единая переменная `PINTEREST_PROFILE_URL`.
- `images/` — обложка для соцсетей (`og-cover.jpg`), превью активных мастер-классов и SVG-заглушки для будущих разделов.
- `robots.txt`, `sitemap.xml`, `.nojekyll` — базовые файлы для поисковых систем и GitHub Pages.

## Как обновить ссылку на Pinterest

Замените адрес профиля в константе `PINTEREST_PROFILE_URL` в начале `app.js` (и при желании в атрибутах `href` в `index.html`).

## Как добавить новую карточку выкройки

Скопируйте блок `<article class="pattern-card">` в `index.html`, укажите `data-category`, путь к картинке в `images/`, базовую ссылку в `data-base-href` и тексты в атрибутах `data-ru` / `data-en` — переключение языка и фильтр заработают автоматически.
