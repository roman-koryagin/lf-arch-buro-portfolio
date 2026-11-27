from pathlib import Path
import json
from html import escape
from urllib.parse import quote
from content import CONTACT as C, SERVICES, STEPS, FULL_STEPS, FAQ, MODERN_TITLES, ARTDECO_TITLES
from editorial import STORIES, PHOTO_CAPTIONS, SERVICE_PHOTOS, MATERIAL_PALETTES, FIND_STAGES, FIND_NEEDS
from experience import HERO_CHAPTERS, STUDIO_PHASES, INSPECT_TOPICS, MATERIAL_ROLES, SERVICE_RESULTS, PROCESS_RESULTS

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "docs"
ASSETS = json.loads((ROOT/"assets.json").read_text(encoding="utf-8"))
IMAGE_DIMENSIONS = json.loads((ROOT/"image-dimensions.json").read_text(encoding="utf-8"))
CATS = {"modern": "Современный стиль", "artdeco": "Ар-деко"}
GALLERY = {}
for key, titles in [("modern", MODERN_TITLES), ("artdeco", ARTDECO_TITLES)]:
    GALLERY[key] = []
    for item in ASSETS["portfolio"][key]:
        n=item["number"]
        story=next(st for st in STORIES if st["group"]==key and n in st["numbers"])
        GALLERY[key].append({**item, "title":titles[n-1], "category":CATS[key], "group":key, "caption":PHOTO_CAPTIONS[key][n-1], "story":story["id"], "story_title":story["title"], "viewer":key})
for story in STORIES:
    GALLERY[story["id"]]=[GALLERY[story["group"]][n-1] for n in [story["cover"]]+[n for n in story["numbers"] if n!=story["cover"]]]
for service in SERVICES:
    key=service["key"]
    a=ASSETS["services"][key]
    caps=SERVICE_PHOTOS[key]
    cover={"id":key+"-cover","src":a["cover"],"thumb":a["cover"],"title":caps[0][0],"caption":caps[0][1],"category":service["name"],"group":"service","viewer":key}
    GALLERY[key] = [cover] + [{**p,"id":key+f'-{p["number"]}',"title":caps[p["number"]][0],"caption":caps[p["number"]][1],"category":service["name"],"group":"service","viewer":key} for p in a["examples"]]
GALLERY["all"]=GALLERY["modern"]+GALLERY["artdeco"]
PHOTO_BY_ID={p["id"]:p for p in GALLERY["all"]}
for service in SERVICES:
    PHOTO_BY_ID.update({p["id"]:p for p in GALLERY[service["key"]]})
SERVICE_MAP={s["key"]:s for s in SERVICES}
NAV=[("about","О бюро"),("projects","Проекты"),("services","Услуги"),("process","Этапы"),("contacts","Контакты")]
ORIGIN="https://roman-koryagin.github.io/lf-arch-buro-portfolio"
ICON_ARROW='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M4 12h15m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_UP='<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M6 18 18 6M6 6h12v12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_LEFT='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M20 12H5m6-6-6 6 6 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_PLUS='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M5 12h14M12 5v14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
ICON_DOWN='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M12 4v15m-6-6 6 6 6-6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_PLAY='<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="m9 5 11 7-11 7V5Z" fill="currentColor"/></svg>'
ICON_CLOSE='<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
ICON_TELEGRAM='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M3 11.4 21 4l-3.4 16-5.3-4.2-2.8 2.7.4-4.6L18 7.5 7.5 13.9 3 12.4v-1Z" fill="currentColor"/></svg>'
ICON_PHONE='<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none"><path d="m7 3 3 5-2.4 2.4c1.3 2.8 3.2 4.6 6 6L16 14l5 3c-.1 2.5-1.6 4-4 4C9.6 20.6 3.4 14.4 3 7c0-2.4 1.5-3.9 4-4Z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>'
ICON_HEART='<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M12 20s-8.2-4.8-9.5-10.3C1.6 5.6 4.7 3 7.6 4.2c1.7.6 3.1 2 4.4 3.7 1.3-1.7 2.7-3.1 4.4-3.7 2.9-1.2 6 1.4 5.1 5.5C20.2 15.2 12 20 12 20Z" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round"/></svg>'
def E(x):return escape(str(x),quote=True)
def frame_count(n):
    word="кадр" if n%10==1 and n%100!=11 else "кадра" if n%10 in (2,3,4) and n%100 not in (12,13,14) else "кадров"
    return f"{n} {word}"
def a(src,prefix):return prefix+src
def telegram(service=None):
    message = "Здравствуйте! Хочу обсудить дизайн-проект." if service is None else f"Здравствуйте! Хочу уточнить детали услуги: {service}"
    return C["telegram"]+"?text="+quote(message)
def btn(href,text,kind="outline",ext=False,icon=ICON_UP,cls=""):
    ex=' target="_blank" rel="noopener noreferrer"' if ext else ''
    return f'<a class="btn btn--{kind} {cls}" href="{E(href)}"{ex}><span>{E(text)}</span>{icon}</a>'
def section_head(index,topic,title,desc="",align=""):
    return f'<div class="section-heading {align}" data-reveal><div><p class="eyebrow"><span class="section-no">{index} /</span> {E(topic)}</p><h2>{title}</h2></div>{f"<p class=heading-description>{E(desc)}</p>" if desc else ""}</div>'
def photo(src,prefix,alt,cls="",lazy=True):
    dims=IMAGE_DIMENSIONS.get(src)
    size=f' width="{dims[0]}" height="{dims[1]}"' if dims else ""
    return f'<img class="{E(cls)}" src="{E(a(src,prefix))}" alt="{E(alt)}"{size} decoding="async" {"loading=lazy" if lazy else ""}>'
def logo(prefix,full=False):
    return photo("assets/brand/logo-full.png" if full else "assets/brand/logo.png",prefix,"LF.Arch.Buro","wordmark",False)
def header(prefix,page):
    nav=[]
    active_page="projects" if page=="project-story" else page
    for key,label in NAV:
        href=(prefix+"#process" if key=="process" else prefix+key+"/")
        nav.append(f'<a href="{href}" {"aria-current=page" if key==active_page else ""}>{label}</a>')
    return f'''<a class="skip-link" href="#main">Перейти к содержимому</a>
<header class="site-header">
  <div class="scroll-progress" aria-hidden="true"></div>
  <div class="header-inner">
    <a class="brand" href="{prefix or './'}" aria-label="LF.Arch.Buro — главная">{logo(prefix)}<span>АРХИТЕКТУРНОЕ ДИЗАЙН-БЮРО</span></a>
    <nav class="desktop-nav" aria-label="Главное меню">{''.join(nav)}</nav>
    <div class="header-actions">
      <a class="header-phone" href="tel:{C['telephone']}">{C['phone']}</a>
      <button type="button" class="header-lookbook" data-open-lookbook aria-label="Моя подборка интерьерных кадров">{ICON_HEART}<span data-lookbook-count>0</span><span class="lookbook-header-label">Подборка</span></button>
      {btn(prefix+'contacts/','Обсудить проект','outline',icon=ICON_UP,cls="header-cta")}
    </div>
    <button type="button" class="menu-toggle" aria-label="Открыть меню" aria-expanded="false" aria-controls="mobile-nav"><span></span><span></span></button>
  </div>
  <nav id="mobile-nav" class="mobile-nav" hidden aria-label="Мобильное меню">
    <a href="{prefix or './'}">Главная</a>{''.join(nav)}
    <button class="mobile-lookbook" type="button" data-open-lookbook>Моя подборка <span data-lookbook-count>0</span> {ICON_HEART}</button>
    <a class="mobile-contact" href="tel:{C['telephone']}">{C['phone']}</a>
    {btn(telegram(),'Написать в Telegram','gold',True,ICON_TELEGRAM)}
  </nav>
</header>'''
def social_links(big=True,include_phone=False):
    entries=[("Telegram",C["telegram"]),("WhatsApp",C["whatsapp"]),("MAX",C["max"]),("ВКонтакте",C["vk"]),("Instagram",C["instagram"])]
    return '<div class="social-links '+('social-links--large' if big else '')+'">'+''.join(f'<a href="{E(url)}" target="_blank" rel="noopener noreferrer">{name}{ICON_UP}</a>' for name,url in entries)+'</div>'
def footer(prefix):
    return f'''<footer class="footer">
<div class="container footer-main">
  <div class="footer-brand"><a href="{prefix or './'}">{logo(prefix,True)}</a><p>Премиальные частные интерьеры.<br>Москва · От концепции до реализации.</p></div>
  <div class="footer-nav"><p class="eyebrow">Разделы</p><a href="{prefix}about/">О бюро</a><a href="{prefix}projects/">Портфолио</a><a href="{prefix}services/">Услуги и цены</a><a href="{prefix}contacts/">Контакты</a></div>
  <div class="footer-contacts"><p class="eyebrow">Свяжитесь с нами</p><a class="footer-phone" href="tel:{C['telephone']}">{C['phone']}</a><a href="mailto:{C['email']}">{C['email']}</a><div class="footer-social"><a href="{C['telegram']}" target="_blank" rel="noopener noreferrer">Telegram {ICON_UP}</a><a href="{C['whatsapp']}" target="_blank" rel="noopener noreferrer">WhatsApp {ICON_UP}</a></div></div>
</div>
<div class="container footer-bottom">
  <div class="legal-links"><a href="{prefix}privacy/">Политика в отношении обработки персональных данных</a><a href="{prefix}consent/">Согласие на обработку персональных данных</a><a href="{prefix}marketing/">Согласие на получение рассылки и рекламных материалов</a></div>
  <div class="requisites">ИП Фирсова Лора Сергеевна · ИНН {C['inn']} · ОГРНИП {C['ogrnip']}<br>© 2026 LF.Arch.Buro</div>
  <a class="back-top" href="#top" aria-label="Наверх">↑</a>
</div></footer>'''
def dialogs(prefix):
    return f'''<dialog class="media-dialog" id="lightbox" aria-label="Просмотр фотографии">
  <div class="lightbox-shell"><header class="lightbox-top"><div><p id="lightbox-category" class="eyebrow"></p><h2 id="lightbox-title"></h2></div><div class="lightbox-utilities"><span id="lightbox-counter"></span><button class="icon-btn dialog-close" type="button" data-close="lightbox" aria-label="Закрыть">{ICON_CLOSE}</button></div></header>
  <div class="lightbox-photo-area"><button class="icon-btn lightbox-prev" type="button" aria-label="Предыдущая фотография">{ICON_LEFT}</button><img id="lightbox-img" alt=""><button class="icon-btn lightbox-next" type="button" aria-label="Следующая фотография">{ICON_ARROW}</button></div>
  <div class="lightbox-editorial"><p id="lightbox-description"></p><div><a id="lightbox-story-link" class="text-link" hidden>Вся серия {ICON_UP}</a><button type="button" class="lightbox-save" id="lightbox-save" data-save-id="" aria-pressed="false">{ICON_HEART}<span>В подборку</span></button></div></div>
  <div class="lightbox-thumbs" id="lightbox-thumbs" aria-label="Миниатюры фотографий"></div></div>
</dialog>
<dialog class="media-dialog video-dialog" id="video-dialog" aria-label="Видео проекта"><div class="video-dialog-body"><div class="lightbox-top"><div><p class="eyebrow">LF.Arch.Buro</p><h2>Видео проекта</h2></div><button class="icon-btn dialog-close" type="button" data-close="video-dialog" aria-label="Закрыть видео">{ICON_CLOSE}</button></div><video id="project-video" controls playsinline preload="none" poster="{prefix}assets/video/poster.webp" data-src="{prefix}assets/video/interiors.mp4"></video></div></dialog>
<dialog class="media-dialog lookbook-dialog" id="lookbook-dialog" aria-label="Моя подборка"><div class="lookbook-shell">
  <div class="lightbox-top"><div><p class="eyebrow">ВАШЕ ВДОХНОВЕНИЕ</p><h2>Моя подборка <span class="accent" data-lookbook-count>0</span></h2></div><button class="icon-btn dialog-close" type="button" data-close="lookbook-dialog" aria-label="Закрыть подборку">{ICON_CLOSE}</button></div>
  <p class="lookbook-intro">Сохраняйте интерьерные кадры и материалы, которые вас вдохновляют. Их названия можно добавить в бриф для Лоры, чтобы проще объяснить свои предпочтения.</p>
  <div id="lookbook-empty" class="lookbook-empty"><span>{ICON_HEART}</span><h3>Пока нет сохранённых кадров.</h3><p>Откройте портфолио и нажмите на сердечко рядом с понравившимся изображением.</p>{btn(prefix+"projects/","Перейти в портфолио","outline")}</div>
  <div id="lookbook-items" class="lookbook-grid" hidden></div><div class="lookbook-actions" id="lookbook-actions" hidden><a class="btn btn--gold" href="{prefix}contacts/?selection=1">Добавить подборку в бриф {ICON_ARROW}</a><button type="button" class="text-link" id="lookbook-copy">Скопировать названия {ICON_UP}</button></div><p class="small-note">Подборка сохраняется только в этом браузере. Вы можете удалить отдельные кадры.</p><p id="lookbook-message" class="lookbook-message" role="status"></p>
</div></dialog>
{finder_dialog(prefix)}
<div id="save-toast" class="save-toast" role="status" aria-live="polite" hidden></div>'''
def head(title,description,prefix,page):
    preloads= '<link rel="preload" as="image" href="assets/hero/hero-01.webp" media="(min-width: 761px)"><link rel="preload" as="image" href="assets/hero/hero-01-small.webp" media="(max-width: 760px)">' if page=="home" else ''
    intro_flag='<script>try{if(!location.hash&&!matchMedia("(prefers-reduced-motion: reduce)").matches&&performance.getEntriesByType("navigation")[0]?.type!=="back_forward"){document.documentElement.classList.add("lf-intro");}}catch(e){}</script>' if page=="home" else ""
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(description)}"><meta name="theme-color" content="#222120">
<meta name="robots" content="noindex,nofollow">{intro_flag}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}"><meta property="og:image" content="{ORIGIN}/assets/hero/hero-01.webp">
<link rel="icon" type="image/svg+xml" href="{prefix}assets/brand/favicon.svg"><link rel="stylesheet" href="{prefix}assets/styles.css"><link rel="stylesheet" href="{prefix}assets/editorial.css"><link rel="stylesheet" href="{prefix}assets/motion.css"><link rel="stylesheet" href="{prefix}assets/experience.css">
<link rel="preload" href="{prefix}assets/fonts/open-sans-400.woff" as="font" type="font/woff" crossorigin><link rel="preload" href="{prefix}assets/fonts/open-sans-300.woff" as="font" type="font/woff" crossorigin>{preloads}
<script defer src="{prefix}assets/data.js"></script><script defer src="{prefix}assets/app.js"></script><script defer src="{prefix}assets/editorial.js"></script><script defer src="{prefix}assets/motion.js"></script><script defer src="{prefix}assets/experience.js"></script>
</head><body data-page="{page}" data-prefix="{prefix}" id="top">{header(prefix,page)}'''
def end(prefix):
    return f'</main>{footer(prefix)}{dialogs(prefix)}</body></html>'
def layout(page,title,desc,body,prefix="../"):
    return head(title,desc,prefix,page)+f'<main id="main" tabindex="-1">{body}'+end(prefix)
def hero():
    slide_specs=[(c["n"],c["group"],c["number"]) for c in HERO_CHAPTERS]
    frames=[];dots=[]
    for i,(n,cat,num) in enumerate(slide_specs):
        item=GALLERY[cat][num-1]
        title=item["title"]
        hero_size=IMAGE_DIMENSIONS[f"assets/hero/hero-{n}.webp"]
        frames.append(f'''<figure class="hero-frame {'is-active' if i==0 else ''}" data-slide="{i}" aria-hidden="{'false' if i==0 else 'true'}">
          <picture><source media="(max-width: 760px)" srcset="assets/hero/hero-{n}-small.webp"><img src="assets/hero/hero-{n}.webp" width="{hero_size[0]}" height="{hero_size[1]}" alt="{E(title)}, LF.Arch.Buro" {"fetchpriority=high" if i==0 else "loading=lazy"}></picture>
        </figure>''')
        dots.append(f'''<button type="button" data-slide-to="{i}" class="hero-thumb {"is-active" if i==0 else ""}" aria-pressed="{"true" if i==0 else "false"}" aria-label="Слайд {n}: {E(item['story_title'])}">{photo(item["thumb"],"",title,lazy=True)}<b>{n}</b><small>{E(HERO_CHAPTERS[i]["short"])}</small><span class="hero-thumb-progress"></span></button>''')
    first=GALLERY["modern"][18];chapter=HERO_CHAPTERS[0]
    return f'''<section class="hero" data-scene="0" aria-label="Премиальные интерьеры Лоры Фирсовой">
      <div class="hero-media">{''.join(frames)}<div class="hero-shade"></div><div class="hero-grid" aria-hidden="true"></div><div class="hero-reveal-slices" aria-hidden="true"><i></i><i></i><i></i></div></div>
      <div class="hero-aside"><span class="hero-aside-number">01—03</span><span class="hero-aside-label">ARCHITECTURE / INTERIORS</span><span class="hero-aside-line"></span></div>
      <div class="hero-content">
        <div class="hero-kicker"><span></span> АВТОР ПРЕМИАЛЬНЫХ ИНТЕРЬЕРОВ</div>
        <h1><span class="hero-title-line"><span class="hero-title-inner">ЛОРА</span></span><strong class="hero-title-line"><span class="hero-title-inner">ФИРСОВА</span></strong></h1>
        <div class="hero-scene-copy"><p class="hero-signature" id="hero-signature">{E(chapter["signature"])}</p><p class="hero-lead" id="hero-lead">{E(chapter["lead"])}</p></div>
        <div class="hero-actions">{btn("contacts/","Обсудить проект","gold")}<a class="text-link hero-portfolio" href="projects/">Смотреть работы {ICON_ARROW}</a></div>
      </div>
      <div class="hero-bottom">
        <div class="hero-nav-left"><span class="hero-nav-kicker">ТРИ РАКУРСА БЮРО</span>
          <div class="hero-nav-row"><div class="hero-timeline" aria-label="Выбор слайда">{''.join(dots)}</div><button class="hero-pause" id="hero-pause" aria-label="Приостановить слайд-шоу" type="button"><span>Ⅱ</span></button><button type="button" class="hero-replay" data-replay-intro aria-label="Повторить вступительную анимацию" title="Повторить вступление"><svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none"><path d="M4 10a8 8 0 1 1 2 7.5M4 3v7h7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>
        </div>
        <a class="hero-scroll" href="#about">{ICON_DOWN}<span>Листайте ниже</span></a>
        <div class="hero-caption"><div class="slide-indicator"><span id="hero-number">01</span><b>/</b> 03</div><div class="hero-caption-text"><span id="hero-category">Современный стиль</span><a class="hero-story-link" id="hero-story-link" href="projects/{first['story']}/">{E(first['story_title'])} {ICON_UP}</a><button class="hero-project-link" type="button" id="hero-project" data-gallery="modern" data-photo-id="modern-19">Панорамная гостиная {ICON_UP}</button><small class="hero-scene-note" id="hero-scene-note">{E(chapter["story_note"])}</small></div></div>
        <div class="hero-controls"><button type="button" class="icon-btn" id="hero-prev" aria-label="Предыдущий слайд">{ICON_LEFT}</button><button type="button" class="icon-btn" id="hero-next" aria-label="Следующий слайд">{ICON_ARROW}</button></div>
      </div>
      <div class="hero-opening" aria-hidden="true"><div class="opening-panel opening-panel--center"><span class="opening-center-line"></span><span class="opening-center-number">01</span></div><div class="opening-panel opening-panel--left"><svg class="opening-draft opening-draft--left" viewBox="0 0 380 430" fill="none" aria-hidden="true"><g stroke="currentColor" stroke-width="1" vector-effect="non-scaling-stroke"><path pathLength="1" d="M32 38H348V392H32ZM78 38V176H207V38M32 176H348M116 176V392M116 286H348M207 176V286"/><path pathLength="1" d="M42 28H338M22 48V382M65 58H88V108H65ZM140 64H190V117H140ZM144 194H252V246H144ZM255 302H326V371H255ZM57 199H95V368H57Z"/><path pathLength="1" d="M78 151A25 25 0 0 1 103 176M116 248A38 38 0 0 0 154 286M207 238A48 48 0 0 1 255 286"/><circle cx="116" cy="176" r="4"/><circle cx="207" cy="286" r="4"/></g></svg></div><div class="opening-panel opening-panel--right"><svg class="opening-draft opening-draft--right" viewBox="0 0 470 530" fill="none" aria-hidden="true"><g stroke="currentColor" stroke-width="1" vector-effect="non-scaling-stroke"><path pathLength="1" d="M30 98 221 16 441 98V387L221 508 30 387ZM30 98l191 91 220-91M221 189V508M221 288 441 176M30 191l191 97M30 310l191 103 220-118"/><path pathLength="1" d="M86 125v177l88 44V166m48 36 159-68v86l-159 80M289 256v137l92-53V214M101 322v68l73 41v-69"/><path pathLength="1" d="M14 104v276m3-276h22m-22 276h22M35 403l186 105 221-119M210 520h22"/></g></svg></div><div class="opening-brand"><span class="opening-rule"></span>{logo("",False)}<span class="opening-tagline">АРХИТЕКТУРА · ИНТЕРЬЕРЫ · ЛОРА ФИРСОВА</span><span class="opening-axis"><i></i></span><span class="opening-subline">ПРОСТРАНСТВО / ПРОПОРЦИИ / СВЕТ</span></div><div class="opening-coordinate opening-coordinate--left">LF / 01</div><div class="opening-coordinate opening-coordinate--right">MOSCOW / INTERIORS</div></div>
    </section><div class="hero-strip"><span>МОСКВА</span><span class="strip-dot"></span><span>ДИЗАЙН ЧАСТНЫХ ИНТЕРЬЕРОВ</span><span class="strip-dot"></span><span>ОТ КОНЦЕПЦИИ ДО РЕАЛИЗАЦИИ</span><a href="#about">ПОЗНАКОМИТЬСЯ С БЮРО {ICON_DOWN}</a></div>'''
def about_summary(prefix=""):
    return f'''<section id="about" class="section section--about grid-bg">
      <div class="container">
        {section_head("01","О БЮРО","Архитектура, которая<br>начинается <span class='accent'>с вас.</span>","LF.Arch.Buro · Архитектурное дизайн-бюро полного цикла")}
        <div class="about-layout">
          <div class="about-text" data-reveal>
            <p class="quote-line">«Интерьер — это не декорация, а живая структура, в которой складывается ритм семьи.»</p>
            <p>Я — Лора Фирсова. В работе над частными интерьерами соединяю архитектуру, эргономику, инженерию и эстетику, чтобы пространство отражало не только вкусы, но и привычный образ жизни владельцев.</p>
            <div class="approach-inline"><span class="approach-inline-no">LF / 01</span><div><h3>Слышать с первого раза.</h3><p>Сначала разбираемся в ваших сценариях, характере и ожиданиях. Затем переводим их в план, художественную концепцию и согласованные решения.</p></div></div>
            <div class="about-method"><span><i>01</i> Слышим задачу</span><span><i>02</i> Проектируем</span><span><i>03</i> Согласовываем результат</span></div><a class="text-link" href="{prefix}about/">Подробнее о Лоре и подходе бюро {ICON_ARROW}</a>
            <div class="about-stats"><div><strong>20<span>+</span></strong><small>лет в индустрии<br>дизайна</small></div><div><strong>9<span>+</span></strong><small>лет создаю частные<br>интерьеры</small></div><div><strong class="text-stat">Полный<br>цикл</strong><small>концепция и реализация</small></div></div>
          </div>
          <figure class="portrait-frame" data-reveal><div class="portrait-border" aria-hidden="true"></div>{photo("assets/about/lora-dark.webp",prefix,"Лора Фирсова — основатель и ведущий дизайнер LF.Arch.Buro",lazy=True)}<figcaption><span>ЛОРА ФИРСОВА</span><small>Основатель и ведущий дизайнер</small></figcaption></figure>
        </div>
      </div>
    </section>'''
def project_card(item,prefix,featured=False,layout=""):
    cat=item.get("group") or ("modern" if item["id"].startswith("modern") else "artdeco")
    return f'''<article class="project-card {layout}" data-group="{cat}" data-featured="{int(featured)}" data-photo-card>
      <div class="project-image"><button type="button" class="project-photo" data-gallery="{cat}" data-photo-id="{E(item["id"])}" aria-label="Открыть: {E(item["title"])}">{photo(item["thumb"],prefix,item["title"]+", "+item["category"]+" — LF.Arch.Buro",lazy=item["number"]>3)}<span class="project-open" aria-hidden="true">{ICON_UP}</span></button>{save_button(item)}</div>
      <div class="project-meta"><div><a class="project-category" href="{prefix}projects/{E(item["story"])}/">{E(item["story_title"])}</a><button class="project-title" type="button" data-gallery="{cat}" data-photo-id="{E(item["id"])}">{E(item["title"])}</button><p class="photo-card-caption">{E(item["caption"])}</p></div><span class="project-index">{item["number"]:02d}</span></div>
    </article>'''
def project_filters(all_page=False):
    return f'''<div class="portfolio-toolbar"><div class="filter-tabs" role="group" aria-label="Фильтр портфолио"><button class="is-active" type="button" data-filter="all" aria-pressed="true">Все работы</button><button type="button" data-filter="modern" aria-pressed="false">Современный стиль</button><button type="button" data-filter="artdeco" aria-pressed="false">Ар-деко</button></div><p class="collection-count" id="collection-count">{'40 фотографий' if all_page else 'Избранные кадры'}</p></div>'''
def home_projects():
    selections=["light-and-scale","artdeco-geometry","quiet-private","library-and-study"]
    by_id={s["id"]:s for s in STORIES}
    cards="".join(story_card(by_id[k],"",True) for k in selections)
    return f'''<section id="portfolio" class="section section--portfolio grid-bg editorial-home-portfolio">
      <div class="container">
        {section_head("02","ПОРТФОЛИО","Не просто интерьер.<br><span class='accent'>История пространства.</span>","40 оригинальных кадров из портфолио LF.Arch.Buro, собранных в тематические серии: свет, фактуры, геометрия, характер.")}
        <div class="portfolio-story-strip" data-reveal><div><strong>02</strong><span>эстетики</span></div><div><strong>08</strong><span>интерьерных серий</span></div><div><strong>40</strong><span>кадров и деталей</span></div><button class="text-link" type="button" data-open-lookbook>{ICON_HEART} Моя подборка</button></div>
        <div class="story-grid story-grid--home">{cards}</div>
        <div class="section-action dual-action">{btn("projects/","Все интерьерные серии","gold")}{btn("projects/?view=photos","Открыть все 40 кадров","outline")}</div>
        <div class="portfolio-save-note"><span>{ICON_HEART}</span><p><strong>Соберите свой визуальный бриф.</strong> Сохраняйте любимые кадры в галерее, а затем добавьте их в обращение к Лоре.</p></div>
      </div>
    </section>'''
def video_feature(prefix=""):
    return f'''<section class="video-feature cinema-feature" data-reveal data-cinema>
      <div class="video-feature-image">{photo("assets/video/poster.webp",prefix,"Кадр из видео LF.Arch.Buro")}<video class="cinema-preview" muted playsinline loop preload="none" poster="{prefix}assets/video/poster.webp" data-preview-src="{prefix}assets/video/interiors.mp4" aria-hidden="true"></video></div><div class="video-feature-shade"></div>
      <div class="container video-feature-content"><div><p class="eyebrow"><span class="cinema-live-dot" aria-hidden="true"></span> ИНТЕРЬЕР В ДВИЖЕНИИ</p><h2>Почувствуйте<br>пространство.</h2><p>Свет, фактуры и объём — в коротком видео из материалов бюро.</p><span class="cinema-credit">LF.ARCH.BURO / VIDEO 01</span></div><div class="cinema-controls"><button type="button" class="video-trigger" data-open-video><span class="play-circle">{ICON_PLAY}</span><span>Смотреть видео<br><small>15 секунд · полный экран</small></span></button><button type="button" class="cinema-pause" data-cinema-toggle hidden aria-pressed="false" aria-label="Приостановить фоновое видео"><span class="cinema-pause-icon">Ⅱ</span><span data-cinema-label>Пауза фона</span></button></div></div>
    </section>'''

def home_services():
    snippets=[]
    for n,s in enumerate(SERVICES[:6],1):
        snippets.append(f'''<a class="service-preview" href="services/#{s['key']}" data-reveal><div class="service-photo">{photo(ASSETS["services"][s["key"]]["cover"],"",s["name"]+" — LF.Arch.Buro")}</div><div class="service-preview-body"><div class="service-no">{n:02d} / ОСНОВНЫЕ УСЛУГИ</div><h3>{E(s["name"])}</h3><p>{E(s["intro"])}</p><div class="service-result"><span>РЕЗУЛЬТАТ</span><strong>{E(SERVICE_RESULTS[s["key"]])}</strong></div><div class="service-time">{E(s["time"])}</div><div><span>{E(s["price"])}</span><span class="small-arrow">{ICON_UP}</span></div></div></a>''')
    return f'''<section id="services" class="section section--services grid-bg"><div class="container">
    {section_head("04","УСЛУГИ","От задачи —<br><span class='accent'>к решению.</span>","Полный дизайн-проект или отдельная услуга: выбираем формат в зависимости от стадии ремонта, документации и ваших ожиданий.")}
    {finder_banner("",True)}
    <div class="services-preview-grid">{''.join(snippets)}</div>
    <div class="section-action dual-action">{btn("services/","Все 12 услуг и цены","outline")}{btn("services/#calculator","Рассчитать стоимость","gold")}</div>
    <p class="small-note">Стоимость для вторичного жилья выше на 5–15%. Итоговая стоимость определяется индивидуально.</p>
    </div></section>'''
def process_section(prefix=""):
    tabs = ''.join(f'<button class="process-tab {"is-active" if i==0 else ""}" type="button" role="tab" id="step-tab-{i}" aria-selected="{"true" if i==0 else "false"}" aria-controls="step-panel-{i}" tabindex="{0 if i==0 else -1}"><span>{i+1:02d}</span><strong>{E(s["title"])}</strong>{ICON_ARROW}</button>' for i,s in enumerate(STEPS))
    panels=[]
    for i,s in enumerate(STEPS):
        panels.append(f'''<div class="process-panel {"is-active" if i==0 else ""}" id="step-panel-{i}" role="tabpanel" aria-labelledby="step-tab-{i}" {"hidden" if i!=0 else ""}>
        <div class="process-image"><div class="process-image-label"><span>ИЛЛЮСТРАЦИЯ ЭТАПА</span><span>LF / {i+1:02d}</span></div><div class="process-picture">{photo(s["image"],prefix,s["alt"],"step-image",lazy=True)}</div><div class="process-image-caption"><span>{E(s["alt"])}</span><strong>{i+1:02d} / 05</strong></div></div><div class="process-copy"><p class="eyebrow">{E(s["tag"])}</p><h3>{E(s["heading"])}</h3><p>{E(s["text"])}</p><div class="process-result"><span>РЕЗУЛЬТАТ ЭТАПА / {i+1:02d}</span><strong>{E(PROCESS_RESULTS[i][0])}</strong><p>{E(PROCESS_RESULTS[i][1])}</p></div><div class="process-links"><button type="button" class="icon-btn process-previous" aria-label="Предыдущий этап" data-next-step="{(i-1)%len(STEPS)}" {'disabled' if i==0 else ''}>{ICON_LEFT}</button><button type="button" class="text-link step-next" data-next-step="{(i+1)%len(STEPS)}">{'Следующий этап' if i<4 else 'К началу этапов'} {ICON_ARROW}</button></div></div></div>''')
    list_=''.join(f'<li><span>{i:02d}</span><p>{E(s)}</p></li>' for i,s in enumerate(FULL_STEPS,1))
    return f'''<section id="process" class="section section--process grid-bg"><div class="container">
      {section_head("05","ЭТАПЫ РАБОТЫ","Всё на своём месте<br><span class='accent'>с первого этапа.</span>","Прозрачная последовательность: от разговора о вашей будущей жизни до согласованных документов и реализации.")}
      <div class="process-layout" data-process-index="0" style="--process-progress:20%" data-reveal><div class="process-tabs" role="tablist" aria-label="Этапы работы" aria-orientation="vertical">{tabs}</div><div class="process-panels">{''.join(panels)}</div></div>
      <details class="full-process"><summary>Все 13 шагов работы над проектом <span>{ICON_PLUS}</span></summary><ol>{list_}</ol></details>
    </div></section>'''
def faq_section(prefix=""):
    questions=list(FAQ)+[
      ("Можно ли показать дизайнеру понравившиеся идеи?", "Да. Сохраните кадры из портфолио или примеры палитр в свою подборку. При заполнении брифа можно включить названия сохранённых кадров и указать, что именно вам близко."),
      ("Какие материалы я получу после полного проекта?", "Состав включает планировочные решения, фотореалистичные 3D-визуализации, рабочие чертежи с развёртками и узлами, а также подбор чистовых материалов и мебели с ведомостями. Конкретный комплект согласуется при заключении договора.")
    ]
    return f'''<section id="faq" class="section section--faq grid-bg"><div class="container faq-layout">
      <div data-reveal><p class="eyebrow"><span class="section-no">06 /</span> ВОПРОСЫ</p><h2>Что важно<br>знать <span class="accent">заранее.</span></h2><p>Не нашли свой вопрос? Напишите Лоре напрямую — обсудим вашу задачу.</p>{btn(telegram(),"Задать вопрос","outline",True,ICON_TELEGRAM)}</div>
      <div class="faq-list" data-reveal>{''.join(f'<details><summary><span>{E(q)}</span><span class="faq-icon">{ICON_PLUS}</span></summary><p>{E(ans)}</p></details>' for q,ans in questions)}</div>
    </div></section>'''
def contact_form(prefix):
    options=''.join(f'<option value="{E(s["name"])}" data-service-key="{s["key"]}">{E(s["name"])}</option>' for s in SERVICES)
    stage_options=''.join(f'<option value="{E(title)}" data-stage-key="{key}">{E(title)}</option>' for key,title,_ in FIND_STAGES)
    return f'''<form class="brief-form" novalidate>
      <div class="form-head"><p class="eyebrow">ВИЗУАЛЬНЫЙ БРИФ</p><h3>Обсудим ваш проект</h3><p>Укажите основные параметры и, если хотите, приложите понравившиеся серии или кадры. Мы подготовим текст обращения.</p></div>
      <div class="inspiration-note" data-inspiration-note hidden><p class="eyebrow">ВАШЕ ВДОХНОВЕНИЕ</p><strong data-inspiration-name></strong><p>Добавим эту серию в сообщение о проекте.</p><input type="hidden" name="inspiration"></div>
      <div class="form-grid"><label><span class="field-label">Ваше имя <i>*</i></span><input name="name" autocomplete="name" required placeholder="Как к вам обращаться?"></label><label>Площадь, м²<input name="area" type="number" min="1" max="10000" inputmode="decimal" placeholder="Например, 120"></label></div>
      <div class="form-grid"><label>Тип объекта<select name="object"><option value="">Выберите тип</option><option>Квартира</option><option>Загородный дом</option><option>Другое частное пространство</option></select></label><label>Этап проекта<select name="stage"><option value="">Выберите этап</option>{stage_options}</select></label></div>
      <label><span class="field-label">Что вас интересует? <i>*</i></span><select name="service" required><option value="" disabled selected>Выберите услугу</option>{options}<option value="Пока хочу обсудить проект">Пока хочу обсудить проект</option></select></label>
      <label>Близкая вам эстетика<select name="style"><option value="">Пока определяюсь</option><option value="Современный стиль">Современный стиль</option><option value="Ар-деко">Ар-деко</option><option value="Индивидуальный стиль">Индивидуальный стиль</option></select></label>
      <label>О вашем проекте<textarea name="message" rows="3" placeholder="Пожелания, особые задачи, сроки…" maxlength="1200"></textarea></label>
      <div class="brief-lookbook" data-brief-lookbook><div class="brief-lookbook-top"><span>{ICON_HEART} <strong>Моя подборка</strong></span><button type="button" class="text-link" data-open-lookbook>Открыть <span data-lookbook-count>0</span> {ICON_UP}</button></div><div class="brief-lookbook-thumbs" data-brief-thumbs></div><label class="consent-check" data-brief-include hidden><input type="checkbox" name="includeFavorites" checked><span>Добавить названия выбранных кадров в обращение</span></label><p class="brief-lookbook-empty" data-brief-empty>Сохраните понравившиеся изображения в портфолио, чтобы дополнить обращение.</p></div>
      <label class="consent-check"><input type="checkbox" name="consent" required><span>Я ознакомился(-ась) с <a href="{prefix}privacy/" target="_blank" rel="noopener">политикой</a> и <a href="{prefix}consent/" target="_blank" rel="noopener">согласием на обработку данных</a>.</span></label>
      <button class="btn btn--gold" type="submit"><span>Подготовить обращение в Telegram</span>{ICON_TELEGRAM}</button>
      <p class="form-note">Ничего не отправляется автоматически. Сначала проверьте подготовленный текст, затем при желании отправьте его в Telegram.</p><div class="form-result" role="region" aria-label="Подготовленное обращение" hidden></div>
    </form>'''
def contact_content(prefix="",full=False):
    return f'''<section id="contacts" class="section section--contact grid-bg {"contact-full" if full else ""}"><div class="container contact-layout">
       <div class="contact-info" data-reveal><p class="eyebrow"><span class="section-no">07 /</span> КОНТАКТЫ</p><h2>Начнём<br>с <span class="accent">разговора.</span></h2><p class="contact-lead">Буду рада познакомиться с вами и узнать, каким вы видите своё будущее пространство.</p><div class="contact-prep"><span>ДЛЯ ПЕРВОГО РАЗГОВОРА</span><div><i>01</i> Площадь и тип объекта</div><div><i>02</i> Стадия ремонта</div><div><i>03</i> Ваши идеи и пожелания</div></div><div class="contact-direct"><a href="tel:{C["telephone"]}">{C["phone"]}</a><a class="email" href="mailto:{C["email"]}">{C["email"]}</a><span>Москва</span></div>{social_links()}<div class="contact-mini-portrait">{photo("assets/about/lora-light.webp",prefix,"Лора Фирсова",lazy=True)}<div><strong>Лора Фирсова</strong><p>Основатель LF.Arch.Buro</p></div></div></div>
       <div data-reveal>{contact_form(prefix)}</div>
    </div></section>'''
def page_banner(prefix,index,topic,title,desc,src=None,alt="",extra=""):
    return f'''<section class="page-banner {'page-banner--image' if src else ''}"><div class="page-banner-image">{photo(src,prefix,alt,lazy=False) if src else ''}</div><div class="page-banner-overlay"></div><div class="container banner-content"><a class="breadcrumb" href="{prefix}">Главная</a><span class="breadcrumb-divider">/</span><span class="breadcrumb">{E(topic)}</span><p class="eyebrow"><span class="section-no">{E(index)} /</span> LF.ARCH.BURO</p><h1>{title}</h1><p class="page-intro">{E(desc)}</p>{extra}</div></section>'''
def project_page():
    p="../"
    stories="".join(story_card(s,p) for s in STORIES)
    cards="".join(project_card(it,p,featured=True) for cat in ["modern","artdeco"] for it in GALLERY[cat])
    return page_banner(p,"02","Портфолио","Пространства<br><span class='accent'>с характером.</span>","Восемь тематических интерьерных серий и 40 фотографий: от общей идеи до деталей, которые формируют настроение.","assets/portfolio/modern-17.webp","Гостиная с выразительной каменной фактурой")+f'''
    <section class="section section--portfolio grid-bg portfolio-full"><div class="container" data-library>
      <div class="library-lead"><p>Серии объединяют исходные кадры по визуальным особенностям. Выберите историю, чтобы рассмотреть её подробнее, или откройте все фотографии.</p><button type="button" class="text-link" data-open-lookbook>{ICON_HEART} Моя подборка <span class="accent" data-lookbook-count>0</span></button></div>
      <div class="library-toolbar"><div class="view-tabs" role="group" aria-label="Режим портфолио"><button type="button" data-library-view="stories" class="is-active" aria-pressed="true">Интерьерные серии <span>08</span></button><button type="button" data-library-view="photos" aria-pressed="false">Все кадры <span>40</span></button></div>
      <div class="filter-tabs" role="group" aria-label="Стиль интерьера"><button class="is-active" type="button" data-library-filter="all" aria-pressed="true">Все стили</button><button type="button" data-library-filter="modern" aria-pressed="false">Современный</button><button type="button" data-library-filter="artdeco" aria-pressed="false">Ар-деко</button></div><p id="library-count" class="collection-count">8 серий</p></div>
      <div class="story-grid library-panel" data-library-panel="stories">{stories}</div><div class="project-grid full-grid library-panel" data-library-panel="photos" hidden>{cards}</div>
      <div class="portfolio-save-note"><span>{ICON_HEART}</span><p>В подборку можно добавить любое фото. Кадры сохранятся в вашем браузере и помогут рассказать дизайнеру о ваших предпочтениях.</p></div></div></section>
      '''+video_feature(p)+f'''<section class="compact-cta"><div class="container"><div><p class="eyebrow">ВАШ БУДУЩИЙ ИНТЕРЬЕР</p><h2>Создадим пространство<br>для вашей жизни.</h2></div>{btn(p+"contacts/","Обсудить проект","gold")}</div></section>'''
def about_page():
    p="../"
    return page_banner(p,"01","О бюро","Лора <span class='accent'>Фирсова.</span>","Основатель и ведущий дизайнер архитектурного дизайн-бюро полного цикла LF.Arch.Buro.")+f'''
    <section class="section grid-bg biography"><div class="container biography-layout"><figure class="bio-portrait" data-reveal>{photo("assets/about/lora-studio.webp",p,"Лора Фирсова — основатель LF.Arch.Buro",lazy=False)}<figcaption>ЛОРА ФИРСОВА · LF.ARCH.BURO</figcaption></figure><div class="bio-copy" data-reveal><p class="eyebrow">ПРОЕКТИРУЮ И СОЗДАЮ</p><h2>Ваше <span class="accent">место силы.</span></h2><p class="large-paragraph">Для меня точное понимание вашей задачи, ритма жизни и уважение к вашему времени — фундамент профессиональной ответственности.</p><p>Более 20 лет в индустрии дизайна. Более 9 лет создаю частные интерьеры премиального уровня — городские пространства и загородные резиденции, в которых эстетика выстраивается через логику и пропорции.</p><p>Профильное образование в области технического надзора за строительством помогает соединять художественное и инженерное мышление, продумывать узлы и говорить со строителями на одном языке.</p><p>Особое внимание уделяю благородным материалам: природному камню, дереву, свету, тактильным стыкам и фактурам.</p><div class="bio-highlights"><div><span>01</span> Член Союза дизайнеров и архитекторов</div><div><span>02</span> Проекты в издательском доме «Красивые дома»</div><div><span>03</span> Спикер конференций и профессиональных интенсивов</div></div>{btn(p+"contacts/","Познакомиться лично","outline")}</div></div></section>
    <section class="section grid-bg principles"><div class="container">{section_head("02","ПОДХОД","Слышать <span class='accent'>с первого раза.</span>","Дом должен сохранять актуальность вне времени и становиться территорией покоя.")}
    <div class="principles-grid principles-grid--visual">
    <article>{photo("assets/services/planning.webp",p,"Пространственное проектирование")}<div><span>01 / АРХИТЕКТУРА</span><h3>Продуманная основа.</h3><p>Объёмы, пропорции, маршруты и логика пространства — первоочередные решения.</p></div></article>
    <article>{photo("assets/services/technical.webp",p,"Пример рабочей документации")}<div><span>02 / ИНЖЕНЕРИЯ</span><h3>Реализуемая идея.</h3><p>Согласованные технические решения, узлы и документация делают красивый образ понятным для реализации.</p></div></article>
    <article>{photo("assets/services/procurement-05.webp",p,"Коллаж материалов и оттенков")}<div><span>03 / ЭСТЕТИКА</span><h3>Характер в деталях.</h3><p>Материалы, свет, оттенки и тактильные сочетания формируют эмоциональный образ дома.</p></div></article>
    </div></div></section>
    <section class="section bio-workflow grid-bg"><div class="container"><div>{photo("assets/about/lora-light.webp",p,"Лора Фирсова")}</div><div><p class="eyebrow">ОТ ЗАМЫСЛА ДО РЕАЛИЗАЦИИ</p><h2>Один проект.<br><span class="accent">Одна логика.</span></h2><p>Последовательность проектных этапов помогает согласовать ключевые решения до начала строительства. Для готовых проектов бюро также предлагает авторский надзор, аудит и комплектацию.</p>{btn(p+"services/","Услуги и форматы работы","outline")}</div></div></section>'''+video_feature(p)+contact_content(p,True)
def calculator(prefix):
    opts=''.join(f'<option value="{s["key"]}">{E(s["name"])}</option>' for s in SERVICES if "rates" in s)
    return f'''<section class="section estimate-section" id="calculator"><div class="container estimate-layout" data-reveal>
    <div class="estimate-intro"><p class="eyebrow"><span class="section-no">03 /</span> КАЛЬКУЛЯТОР</p><h2>Ориентир<br>по <span class="accent">стоимости.</span></h2><p>Укажите площадь, тип жилья и услугу. Калькулятор покажет предварительную стоимость по действующим тарифам бюро.</p><p class="small-note">Для вторичного жилья применяется надбавка 5–15%. Это предварительный расчёт, не окончательная смета.</p></div>
    <div class="calculator" id="cost-calculator"><label>Услуга<select id="calc-service">{opts}</select></label><div class="calculator-area"><label for="calc-area">Площадь объекта</label><div><input id="calc-area" inputmode="decimal" type="number" value="100" min="1" max="10000" step="1" aria-label="Площадь в квадратных метрах"><span>м²</span></div></div><input aria-label="Изменить площадь объекта" type="range" min="20" max="300" value="100" id="calc-range"><div class="range-labels"><span>20 м²</span><span>300 м²</span></div><div class="radio-group"><label><input type="radio" name="housing" value="new" checked><span>Новостройка / дом</span></label><label><input type="radio" name="housing" value="secondary"><span>Вторичное жильё</span></label></div><div class="calculator-result"><span id="calc-rate">От 7 000 ₽/м²</span><output id="calc-output" aria-live="polite">от 700 000 ₽</output><small id="calc-note">Предварительная стоимость</small></div><a id="calc-contact" class="btn btn--gold" href="{telegram()}" target="_blank" rel="noopener noreferrer">Обсудить расчёт {ICON_UP}</a></div>
    </div></section>'''
def service_details(s,n,prefix):
    m=ASSETS["services"][s["key"]]; gallery=GALLERY[s["key"]]
    thumbbuttons="".join(f'''<article class="service-example-card"><div class="service-example-media"><button type="button" class="service-example" data-gallery="{s["key"]}" data-photo-id="{im["id"]}" aria-label="Открыть: {E(im["title"])}">{photo(im["thumb"],prefix,im["title"])}<span>{ICON_UP}</span></button>{save_button(im)}</div><button class="service-example-title" type="button" data-gallery="{s["key"]}" data-photo-id="{im["id"]}">{E(im["title"])}</button><p>{E(im["caption"])}</p></article>''' for im in gallery)
    return f'''<details class="service-detail" id="{s["key"]}"><summary>
      <span class="service-list-no">{n:02d}</span><div class="service-summary-image">{photo(m["cover"],prefix,s["name"])}</div><div class="service-summary-title"><h3>{E(s["name"])}</h3><p>{E(s["intro"])}</p></div><div class="service-summary-price"><strong>{E(s["price"])}</strong><small>{E(s["time"])}</small></div><span class="service-expand">{ICON_PLUS}</span></summary>
      <div class="service-expanded"><div><p class="eyebrow">ЧТО ВЫ ПОЛУЧИТЕ</p><ul>{''.join(f'<li>{E(item)}</li>' for item in s["items"])}</ul></div><div class="service-expanded-right"><p class="eyebrow">СТОИМОСТЬ И СРОКИ</p><p class="service-price-detail">{E(s["price_detail"])}</p><p>{E(s["time"])}</p>{btn(telegram(s["name"]),"Обсудить услугу","gold",True,ICON_TELEGRAM)}{f'<a class="text-link service-calc-link" href="?service={s["key"]}#calculator">Рассчитать по площади {ICON_ARROW}</a>' if "rates" in s else ""}</div><div class="service-example-section"><div class="service-example-heading"><p class="eyebrow">ПРИМЕРЫ И МАТЕРИАЛЫ БЮРО</p><span>{len(gallery):02d} КАДРОВ</span></div><div class="service-examples">{thumbbuttons}</div></div></div>
    </details>'''
def services_page():
    p="../"
    main=''.join(service_details(s,n,p) for n,s in enumerate(SERVICES,1) if s["category"]=="main")
    add=''.join(service_details(s,n,p) for n,s in enumerate(SERVICES,1) if s["category"]=="additional")
    return page_banner(p,"04","Услуги","Услуги <span class='accent'>и цены.</span>","От первого планировочного решения до контроля реализации. Подберите формат, соответствующий вашему объекту.","assets/portfolio/modern-06.webp","Гостиная и библиотека",btn("#calculator","Рассчитать стоимость","gold"))+f'''
    <section class="section grid-bg service-catalog"><div class="container">
    {finder_banner(p,True)}
    {package_comparison()}
    <div class="service-catalog-top"><p class="eyebrow">12 УСЛУГ · 36 ПРИМЕРОВ</p><div class="filter-tabs" aria-label="Перейти к категории услуг"><a href="#main-services">Основные</a><a href="#additional-services">Дополнительные</a></div></div><div class="service-group" id="main-services"><h2>Основные услуги <span>01—06</span></h2>{main}</div><div class="service-group" id="additional-services"><h2>Дополнительные услуги <span>07—12</span></h2>{add}</div><p class="small-note">Стоимость основных и дополнительных услуг по созданию дизайн-проекта для вторичного жилья выше на 5–15%.</p></div></section>'''+calculator(p)+process_section(p)+faq_section(p)
def contacts_page():
    p="../"
    return page_banner(p,"07","Контакты","Свяжитесь <span class='accent'>с нами.</span>","Обсудим ваш будущий интерьер и подберём формат работы.","assets/hero/hero-01.webp","Интерьер LF.Arch.Buro")+contact_content(p,True)
def legal_page(title,paras):
    p="../"
    return page_banner(p,"LF","Правовая информация",E(title),"Информация LF.Arch.Buro.")+f'<section class="section legal-content"><div class="container"><p class="eyebrow">ИНФОРМАЦИЯ ОБ ОПЕРАТОРЕ</p><p>ИП Фирсова Лора Сергеевна · ИНН {C["inn"]} · ОГРНИП {C["ogrnip"]}<br><a href="mailto:{C["email"]}">{C["email"]}</a></p>'+''.join(f'<h2>{E(h)}</h2><p>{E(t)}</p>' for h,t in paras)+f'<a class="text-link" href="{p}contacts/">Вернуться к контактам {ICON_ARROW}</a></div></section>'

PRIVACY = [
 ("Какие данные обрабатываются","При обращении к оператору через телефон, электронную почту или мессенджер пользователь добровольно может передать имя, контакты, идентификатор в мессенджере и содержание обращения. Форма на этом сайте подготавливает текст обращения локально и не передаёт его серверу бюро. Подборка кадров хранит выбранные идентификаторы изображений в локальном хранилище браузера; её можно изменить или удалить в браузере. При посещении сайта хостинг может обрабатывать техническую информацию о соединении."),
 ("Цели обработки","Ответ на обращение, консультации, подготовка предложения, заключение и исполнение договора, оказание услуг в сфере архитектуры и дизайна, сопровождение проекта, обеспечение работы сайта."),
 ("Срок и порядок обработки","Данные используются в объёме, необходимом для заявленных целей, и хранятся до их достижения, отзыва согласия либо окончания сроков, установленных применимым законодательством. Оператор принимает организационные и технические меры для защиты данных."),
 ("Сторонние сервисы","При переходе в Telegram, WhatsApp, MAX, ВКонтакте, Instagram или почтовый сервис сведения могут обрабатываться соответствующими сервисами согласно их собственным правилам. Пользователь сам подтверждает отправку сообщения."),
 ("Права пользователя","Пользователь вправе запросить сведения о своих данных, уточнение, удаление, блокирование и отзыв согласия. Обращение направляется на simoronlt@yandex.ru с описанием требования."),
 ("Актуальная информация","Документы оператора также доступны на действующем сайте lorafirsova.ru.")
]
CONSENT = [
 ("Предоставление согласия","Пользователь добровольно предоставляет ИП Фирсовой Лоре Сергеевне сведения, которые он сам сообщает оператору через телефон, электронную почту или выбранный мессенджер."),
 ("Сведения и цели","Имя, контактные данные, идентификатор в мессенджере и содержание обращения могут использоваться для ответа на запрос, консультации, подготовки предложения, заключения или исполнения договора и оказания услуг."),
 ("Действия и срок","Согласие распространяется на необходимые для указанных целей действия с данными, включая сбор, запись, хранение, уточнение, использование и удаление. Оно действует до достижения целей обработки либо его отзыва, с учётом установленных законом обязательных сроков."),
 ("Отзыв","Согласие можно отозвать письмом на simoronlt@yandex.ru с темой «Отзыв согласия на обработку персональных данных».")
]
MARKETING = [
 ("Добровольность согласия","Пользователь отдельно и добровольно может предоставить оператору согласие на получение информационных и рекламных сообщений об услугах, проектах и новостях LF.Arch.Buro. Оно не является обязательным условием консультации или заключения договора."),
 ("Каналы рассылки","Сообщения могут направляться только по контактным данным, добровольно предоставленным пользователем, и при наличии отдельного согласия: по электронной почте, телефону или через выбранный мессенджер."),
 ("Отказ от рассылки","В любое время пользователь может отказаться от рекламных сообщений, направив слово «Отписаться» в соответствующем канале или письмо на simoronlt@yandex.ru. Сообщения, необходимые для исполнения договора или ответа на обращение, могут направляться отдельно."),
 ("Важно","Этот сайт не включает пользователя в рассылку автоматически.")
]
def finder_dialog(prefix):
    stage_buttons=''.join(f'<label class="finder-choice"><input type="radio" name="finder-stage" value="{key}" {"checked" if i==0 else ""}><span><strong>{E(title)}</strong><small>{E(desc)}</small></span><i></i></label>' for i,(key,title,desc) in enumerate(FIND_STAGES))
    need_buttons=''.join(f'<label class="finder-choice"><input type="radio" name="finder-need" value="{key}" {"checked" if i==0 else ""}><span><strong>{E(title)}</strong><small>{E(desc)}</small></span><i></i></label>' for i,(key,title,desc) in enumerate(FIND_NEEDS))
    return f'''<dialog class="media-dialog finder-dialog" id="finder-dialog" aria-label="Подбор услуги">
    <div class="finder-inner">
      <div class="lightbox-top"><div><p class="eyebrow">LF.ARCH.BURO · ПОДБОР УСЛУГИ</p><h2>Найдём ваш формат работы.</h2></div><button class="icon-btn dialog-close" type="button" data-close="finder-dialog" aria-label="Закрыть подбор услуги">{ICON_CLOSE}</button></div>
      <div class="finder-progress"><span id="finder-step-label">ШАГ 01 / 03</span><div><i class="is-active"></i><i></i><i></i></div></div>
      <form id="finder-form" novalidate>
        <div class="finder-step" data-finder-step="0"><h3>Какое пространство?</h3><p>Выберите тип объекта и, если знаете, укажите его площадь.</p>
          <div class="finder-object"><label class="finder-object-option"><input type="radio" name="finder-object" value="Квартира" checked>{photo("assets/portfolio/modern-19-thumb.webp",prefix,"Современная гостиная",lazy=False)}<span>Квартира</span></label><label class="finder-object-option"><input type="radio" name="finder-object" value="Загородный дом">{photo("assets/portfolio/modern-08-thumb.webp",prefix,"Архитектурное пространство с лестницей",lazy=False)}<span>Загородный дом</span></label></div>
          <label class="finder-area">Площадь, м² <small>необязательно</small><input name="finder-area" type="number" min="1" max="10000" placeholder="Например, 120" inputmode="decimal"></label>
        </div>
        <div class="finder-step" data-finder-step="1" hidden><h3>На каком этапе вы сейчас?</h3><p>Это поможет понять, что уже сделано и где бюро может включиться.</p><div class="finder-options">{stage_buttons}</div></div>
        <div class="finder-step" data-finder-step="2" hidden><h3>Какой результат нужен?</h3><p>Выберите основную задачу. Остальные вопросы можно обсудить с дизайнером.</p><div class="finder-options finder-need-options">{need_buttons}</div></div>
        <div class="finder-step finder-result" data-finder-step="3" hidden><p class="eyebrow">ВАШ ПРЕДВАРИТЕЛЬНЫЙ ВАРИАНТ</p><div class="finder-recommendation"><img id="finder-result-image" alt=""><div><h3 id="finder-result-name"></h3><p id="finder-result-desc"></p><div class="finder-result-meta"><strong id="finder-result-price"></strong><span id="finder-result-time"></span></div></div></div><p class="finder-recommendation-note">Это ориентир по выбранной задаче, а не окончательное предложение. Состав и стоимость согласуются с Лорой индивидуально.</p><div class="finder-result-links"><a id="finder-details" class="btn btn--outline" href="{prefix}services/">Состав услуги {ICON_UP}</a><a id="finder-calculator" class="btn btn--outline" href="{prefix}services/#calculator">Рассчитать стоимость {ICON_UP}</a><a id="finder-contact" class="btn btn--gold" href="{prefix}contacts/">Обсудить задачу {ICON_ARROW}</a></div></div>
        <div class="finder-controls"><button type="button" class="text-link" id="finder-back" hidden>{ICON_LEFT} Назад</button><button type="button" class="btn btn--gold" id="finder-next"><span>Продолжить</span>{ICON_ARROW}</button><button type="button" class="text-link" id="finder-restart" hidden>Начать заново {ICON_ARROW}</button></div>
      </form>
    </div></dialog>'''

def save_button(item,cls="save-photo"):
    return f'<button type="button" class="{cls}" data-save-id="{E(item["id"])}" aria-label="Добавить в подборку: {E(item["title"])}" aria-pressed="false">{ICON_HEART}</button>'

def story_card(story,prefix="",featured=False):
    group=story["group"]
    cover=GALLERY[group][story["cover"]-1];alt=GALLERY[group][story["alternate"]-1]
    index=STORIES.index(story)+1
    return f'''<article class="story-card" data-group="{E(group)}" data-story-card>
      <a href="{prefix}projects/{E(story["id"])}/" class="story-card-link">
        <div class="story-card-image">{photo(cover["thumb"],prefix,story["title"]+" — "+cover["title"],"story-card-cover")}
          {photo(alt["thumb"],prefix,"","story-card-alt")}
          <div class="story-image-meta"><span>{index:02d} / 08</span><span>{frame_count(len(story["numbers"]))}</span></div><span class="story-alternate-tag" aria-hidden="true">ДРУГОЙ РАКУРС</span><span class="image-corner image-corner--tl" aria-hidden="true"></span><span class="image-corner image-corner--br" aria-hidden="true"></span>
          <span class="story-card-cta">{ICON_UP}</span>
        </div>
        <div class="story-card-info"><div class="story-card-top"><span>{E(CATS[group])}</span><span>{E(story["subtitle"])}</span></div><h3>{E(story["title"])}</h3><p>{E(story["lead"])}</p><span class="story-link-label">Смотреть серию {ICON_ARROW}</span></div>
      </a>
    </article>'''

def story_page(story):
    p="../../"
    group=story["group"];idx=STORIES.index(story)+1
    cover=GALLERY[group][story["cover"]-1]
    photos=GALLERY[story["id"]]
    detail_rows="".join(f'<article><span>{i:02d}</span><div><h3>{E(title)}</h3><p>{E(desc)}</p></div></article>' for i,(title,desc) in enumerate(story["details"],1))
    tags="".join(f'<span>{E(t)}</span>' for t in story["tags"])
    figures=[]
    for n,it in enumerate(photos,1):
        if it["id"]==cover["id"]:continue
        figures.append(f'''<figure class="story-figure" id="photo-{it["id"]}" data-reveal>
          <div class="story-figure-image"><button type="button" data-gallery="{story["id"]}" data-photo-id="{it["id"]}" aria-label="Увеличить: {E(it["title"])}">{photo(it["src"],p,it["title"]+", "+CATS[group])}<span class="project-open">{ICON_UP}</span></button>{save_button(it)}</div>
          <figcaption><span class="story-figure-no">{n:02d} / {len(photos):02d}</span><div><h3>{E(it["title"])}</h3><p>{E(it["caption"])}</p></div></figcaption>
        </figure>''')
    next_story=STORIES[idx%len(STORIES)]
    cover_next=GALLERY[next_story["group"]][next_story["cover"]-1]
    return f'''<section class="story-hero grid-bg"><div class="container">
      <div class="story-breadcrumb"><a href="{p}">Главная</a><span>/</span><a href="{p}projects/">Портфолио</a><span>/</span><span>{E(story["title"])}</span></div>
      <div class="story-hero-layout">
        <div class="story-hero-copy"><p class="eyebrow"><span class="section-no">{idx:02d} / 08</span> {E(CATS[group])}</p><h1>{E(story["title"])}<span class="accent">.</span></h1><p class="story-subtitle">{E(story["subtitle"])}</p><p>{E(story["lead"])}</p><div class="story-tags">{tags}</div><a class="text-link" href="#story-gallery">Все {frame_count(len(photos))} {ICON_DOWN}</a></div>
        <figure class="story-hero-cover" id="photo-{E(cover["id"])}"><div class="story-hero-cover-image"><button type="button" data-gallery="{E(story["id"])}" data-photo-id="{E(cover["id"])}" aria-label="Увеличить: {E(cover["title"])}">{photo(cover["src"],p,cover["title"]+" — LF.Arch.Buro",lazy=False)}<span class="project-open">{ICON_UP}</span></button>{save_button(cover)}</div><figcaption><div class="story-cover-meta"><span class="story-figure-no">01 / {len(photos):02d} · ГЛАВНЫЙ КАДР</span><strong>{E(cover["title"])}</strong></div><p>{E(cover["caption"])}</p></figcaption></figure>
      </div></div></section>
    <section class="section story-concept grid-bg"><div class="container story-concept-layout"><div><p class="eyebrow">ЧИТАЕМ ПРОСТРАНСТВО</p><h2>Что формирует <span class="accent">характер.</span></h2><p>{E(story["concept"])}</p><p class="small-note">Визуальный разбор исходных кадров портфолио LF.Arch.Buro.</p></div><div class="story-detail-rows">{detail_rows}</div></div></section>
    <section class="section story-gallery-section grid-bg" id="story-gallery"><div class="container">
      {section_head(f"{idx:02d}","В ДЕТАЛЯХ","Рассмотрите <span class='accent'>ближе.</span>","Нажмите на кадр, чтобы открыть его в полном размере. Сохраняйте понравившиеся решения в свою подборку.")}
      <div class="story-photo-grid">{''.join(figures)}</div><div class="story-gallery-total"><span>{len(photos):02d} / {len(photos):02d} · ВСЕ КАДРЫ СЕРИИ</span><button type="button" class="text-link" data-open-lookbook>{ICON_HEART} Открыть подборку</button></div>
    </div></section>
    <section class="story-idea-cta"><div class="container"><div><p class="eyebrow">ВАМ БЛИЗКА ЭТА ЭСТЕТИКА?</p><h2>Поговорим о вашем <span class="accent">интерьере.</span></h2><p>Добавьте эту серию в обращение, чтобы Лора лучше понимала ваши предпочтения.</p></div>{btn(p+"contacts/?inspiration="+story["id"]+"#contacts","Хочу похожее настроение","gold")}</div></section>
    <section class="section story-next-section grid-bg"><div class="container"><div><p class="eyebrow">СЛЕДУЮЩАЯ ИСТОРИЯ / {((idx)%len(STORIES))+1:02d}</p><h2>{E(next_story["title"])}<span class="accent">.</span></h2><p>{E(next_story["lead"])}</p>{btn(p+"projects/"+next_story["id"]+"/","Смотреть серию","outline")}<p><a class="text-link" href="{p}projects/">Все серии {ICON_ARROW}</a></p></div><a class="story-next-image" href="{p}projects/{next_story["id"]}/">{photo(cover_next["thumb"],p,cover_next["title"]+", серия "+next_story["title"])}<span class="project-open">{ICON_UP}</span></a></div></section>'''

def design_lab(prefix="",compact=False):
    phases=STUDIO_PHASES
    inspectors={key:phase for key,phase in [(p["id"],p) for p in phases]}
    def example_photo(ph,i):
        pid,short,title,caption=ph["examples"][i]
        photo_data=PHOTO_BY_ID[pid]
        viewer=photo_data["viewer"]
        return f'''<figure class="stage-example" id="stage-{ph["id"]}-{i+1}" data-stage-picture="{i}" {"hidden" if i else ""}>
          <div class="stage-image workflow-frame-image"><button type="button" class="stage-image-open" data-gallery="{E(viewer)}" data-photo-id="{E(pid)}" aria-label="Увеличить: {E(title)}">{photo(photo_data["src"],prefix,title,lazy=True)}<span class="project-open">{ICON_UP}</span></button>
            <span class="stage-image-index" aria-hidden="true">{ph["n"]} / {i+1:02d}</span>
          </div>
          <figcaption><span>{E(title)}</span><p>{E(caption)}</p></figcaption>
        </figure>'''
    rail=[]
    for ph in phases:
        itm=PHOTO_BY_ID[ph["examples"][0][0]]
        rail.append(f'''<button type="button" class="workflow-step" data-workflow-mode="{ph["id"]}" aria-pressed="false" aria-controls="workflow-{ph["id"]}">
         <span class="workflow-step-thumb">{photo(itm["thumb"],prefix,"",lazy=False)}</span><span class="workflow-step-text"><span class="workflow-step-number">{ph["n"]} / ЭТАП</span><strong>{E(ph["rail"])}</strong><small>{E(ph["short"])}</small></span><span class="workflow-step-arrow">{ICON_ARROW}</span>
        </button>''')
    # The comparison keeps the distinct supplied pictures separately framed.
    def comparison_frame(side):
        ph=inspectors[side]
        it=PHOTO_BY_ID[ph["examples"][0][0]]
        coord_key=side
        markers=[]
        for topic in INSPECT_TOPICS:
            x,y,_,_=topic[coord_key]
            markers.append(f'''<button type="button" class="inspect-marker {"is-active" if topic["id"]=="space" else ""}" style="--ix:{x};--iy:{y}" data-inspect-topic="{topic["id"]}" aria-pressed="{"true" if topic["id"]=="space" else "false"}" aria-label="{E(topic["label"])} — {E(ph["title"])}"><span>{topic["n"]}</span></button>''')
        first=INSPECT_TOPICS[0][side]
        source_label="Монохромный пример" if side=="volume" else "Цветовой пример"
        return f'''<figure class="workflow-frame inspect-frame inspect-frame--{side}">
          <div class="workflow-frame-label"><span class="workflow-frame-index">{ph["n"]}</span><div><span>{E(source_label)}</span><strong>{E(ph["title"])}</strong></div><span class="frame-corner" aria-hidden="true">LF / {ph["n"]}</span></div>
          <div class="workflow-frame-image inspect-image">
            <button type="button" class="inspect-photo" data-gallery="{E(it["viewer"])}" data-photo-id="{E(it["id"])}" aria-label="Увеличить: {E(ph["title"])}">{photo(it["src"],prefix,ph["title"]+" — иллюстрация LF.Arch.Buro")}<span class="project-open">{ICON_UP}</span></button>
            <div class="inspect-markers" aria-label="Ключевые элементы изображения">{''.join(markers)}</div>
          </div>
          <figcaption class="inspect-caption"><span class="inspect-detail-index" data-inspect-index>01</span><div><strong data-inspect-heading="{side}">{E(first[2])}</strong><p data-inspect-copy="{side}">{E(first[3])}</p></div></figcaption>
          <a class="inspect-service text-link" href="{prefix}services/#{ph["service"]}">{E(ph["link"])} {ICON_ARROW}</a>
        </figure>'''
    compare_controls="".join(f'''<button type="button" class="inspect-tab {"is-active" if i==0 else ""}" data-inspect-topic="{t["id"]}" aria-pressed="{"true" if i==0 else "false"}"><span>{t["n"]}</span><strong>{E(t["label"])}</strong><i aria-hidden="true"></i></button>''' for i,t in enumerate(INSPECT_TOPICS))
    phase_panels=[]
    for ph in phases:
        points="".join(f'<div><span>{E(label)}</span><p>{E(desc)}</p></div>' for label,desc in ph["points"])
        gallery="".join(example_photo(ph,i) for i in range(len(ph["examples"])))
        tabs="".join(f'''<button type="button" class="stage-thumb {"is-active" if i==0 else ""}" data-stage-example="{i}" aria-pressed="{"true" if i==0 else "false"}" aria-controls="stage-{ph["id"]}-{i+1}">{photo(PHOTO_BY_ID[pid]["thumb"],prefix,"",lazy=True)}<span><small>{i+1:02d}</small>{E(short)}</span></button>''' for i,(pid,short,_,_) in enumerate(ph["examples"]))
        lens='''<div class="color-lens"><div><strong>Эксперимент с цветом</strong><p>Одна и та же иллюстрация: в цвете и без него.</p></div><div class="lens-switch" role="group" aria-label="Цветовой эксперимент"><button type="button" data-color-lens="color" aria-pressed="true" class="is-active">Исходный цвет</button><button type="button" data-color-lens="mono" aria-pressed="false">Монохром</button></div><p class="lens-note" data-lens-status>Показана оригинальная цветовая иллюстрация.</p></div>''' if ph["id"]=="color" else ""
        phase_panels.append(f'''<div class="workflow-panel workflow-panel--single studio-phase studio-phase--{ph["id"]}" id="workflow-{ph["id"]}" data-workflow-panel="{ph["id"]}" hidden>
          <div class="studio-phase-visual" data-stage-gallery>
            <div class="stage-gallery-top"><span>{ph["n"]} / {E(ph["title"])}</span><span data-stage-count aria-live="polite">01 / 03</span></div>
            <div class="stage-thumbs" role="group" aria-label="Выберите иллюстрацию этапа">{tabs}</div>{lens}
            <div class="stage-gallery-figures">{gallery}</div>
          </div>
          <div class="workflow-detail"><p class="eyebrow">ЭТАП {ph["n"]} / 03</p><h3>{E(ph["heading"])}</h3><p>{E(ph["description"])}</p>
            <div class="workflow-points">{points}</div><a class="text-link" href="{prefix}services/#{ph["service"]}">{E(ph["link"])} {ICON_UP}</a>
            <button class="btn btn--outline workflow-next" type="button" data-workflow-jump="{ph["next"]}"><span>{E(ph["next_label"])}</span>{ICON_ARROW}</button>
            <p class="stage-source-note">Иллюстрации из материалов бюро. Примеры могут относиться к разным объектам.</p>
          </div>
        </div>''')
    palette_data={
      "warm": {"names":["Светлая база","Песочный","Тёплый серый","Древесный","Тёмный тон"],"base":"Тёплая нейтральная гамма", "texture":"Дерево, каменные фактуры, ткань","accent":"Глубокий древесный оттенок"},
      "green":{"names":["Молочный","Бежевый","Серо-зелёный","Оливковый","Древесный"],"base":"Светлые природные оттенки","texture":"Матовые поверхности и дерево","accent":"Приглушённый зелёный"},
      "wine":{"names":["Светлая база","Нейтральный","Тёплое дерево","Винный","Глубокий тон"],"base":"Тёплая светлая основа","texture":"Выразительный текстиль и дерево","accent":"Насыщенный винный цвет"}
    }
    palette_items=[];tabs=[]
    for i,palette in enumerate(MATERIAL_PALETTES):
        pal=PHOTO_BY_ID[palette["photo"]];pid=palette["id"];pd=palette_data[pid]
        colors="".join(f'''<button type="button" class="palette-swatch {"is-active" if j==0 else ""}" data-palette-swatch="{j}" data-color="{E(c)}" data-color-name="{E(n)}" data-color-role="{E(MATERIAL_ROLES[pid][j])}" style="--swatch:{E(c)}" aria-pressed="{"true" if j==0 else "false"}" aria-label="{E(n)} — {E(MATERIAL_ROLES[pid][j])}"><i aria-hidden="true"></i><span>{E(n)}</span></button>''' for j,(c,n) in enumerate(zip(palette["colors"],pd["names"])))
        mini="".join(f'<i style="--swatch:{E(c)}" aria-hidden="true"></i>' for c in palette["colors"])
        tabs.append(f'''<button type="button" data-material-tab="{pid}" class="{"is-active" if i==0 else ""}" aria-pressed="{"true" if i==0 else "false"}"><span class="material-tab-number">{i+1:02d}</span><strong>{E(palette["title"])}</strong><span class="material-tab-swatches">{mini}</span></button>''')
        palette_items.append(f'''<div class="material-panel" data-material-panel="{pid}" {"hidden" if i else ""}>
          <figure class="material-figure"><div class="material-image"><button type="button" data-gallery="procurement" data-photo-id="{palette["photo"]}" aria-label="Увеличить: {E(palette["title"])}">{photo(pal["src"],prefix,palette["title"]+" — пример комплектации LF.Arch.Buro")}<span class="project-open">{ICON_UP}</span></button>{save_button(pal)}<span class="material-plate" aria-hidden="true">LF / МАТЕРИАЛЫ {i+1:02d}</span></div><figcaption><span>ПАЛИТРА {i+1:02d} / 03</span><span>Пример подбора материалов LF.Arch.Buro</span></figcaption></figure>
          <div class="material-copy"><p class="eyebrow">{E(palette["tag"])}</p><h3>{E(palette["title"])}</h3><p>{E(palette["text"])}</p>
            <dl class="material-details"><div><dt>Основа</dt><dd>{E(pd["base"])}</dd></div><div><dt>Фактуры</dt><dd>{E(pd["texture"])}</dd></div><div><dt>Акцент</dt><dd>{E(pd["accent"])}</dd></div></dl>
            <p class="palette-label">ВЫБЕРИТЕ ОТТЕНОК</p><div class="palette-swatches" role="group" aria-label="Ориентиры оттенков палитры">{colors}</div>
            <div class="palette-focus" aria-live="polite" style="--focus-swatch:{E(palette["colors"][0])}"><i aria-hidden="true"></i><div><strong data-palette-name>{E(pd["names"][0])}</strong><p data-palette-role>{E(MATERIAL_ROLES[pid][0])}</p></div><span data-palette-code>{E(palette["colors"][0].upper())}</span></div>
            <p class="palette-disclaimer">Цветовые ориентиры иллюстративны. Конкретные материалы и оттенки согласуются для вашего объекта.</p>
            <div class="material-actions"><button class="btn btn--outline material-save-label" type="button" data-save-id="{palette["photo"]}" aria-pressed="false">{ICON_HEART}<span>Сохранить палитру</span></button><a class="text-link" href="{prefix}services/#procurement">О комплектации {ICON_ARROW}</a></div>
          </div>
        </div>''')
    return f'''<section class="section design-lab design-studio grid-bg" id="philosophy"><div class="container">
        {section_head("03","ДИЗАЙН-ПРОЦЕСС","От планировки —<br><span class='accent'>к визуальному образу.</span>","Посмотрите, как идея превращается в решения. На каждом этапе — свои задачи, иллюстрации и понятный результат.")}
        <div class="workflow-studio" data-workflow data-inspect="space">
          <div class="workflow-guide"><span class="workflow-guide-kicker">ТРИ ЭТАПА · ИНТЕРАКТИВНЫЙ РАЗБОР</span><button type="button" class="workflow-compare-toggle is-active" data-workflow-mode="compare" aria-pressed="true" aria-controls="workflow-compare"><span class="workflow-compare-icon"><i></i><i></i></span>Сравнить 3D и цвет</button></div>
          <div class="workflow-rail" role="group" aria-label="Посмотреть этап проектирования">{''.join(rail)}</div>
          <p class="workflow-current" id="workflow-status" aria-live="polite">Сравнение двух уровней проработки. Выберите этап, чтобы увидеть его отдельно.</p>
          <div class="workflow-panel workflow-panel--compare studio-inspector" id="workflow-compare" data-workflow-panel="compare">
            <div class="workflow-panel-heading"><div><p class="eyebrow">РАЗБОР 02 → 03</p><h3>Что именно видит дизайнер?</h3></div><span>Нажмите на номер на фото или выберите тему ниже</span></div>
            <div class="inspect-toolbar" role="group" aria-label="Выбрать предмет сравнения">{compare_controls}</div>
            <div class="workflow-compare-grid inspect-grid">{comparison_frame("volume")}{comparison_frame("color")}</div>
            <div class="inspect-insight" aria-live="polite"><span class="inspect-insight-icon" aria-hidden="true">{ICON_ARROW}</span><div><p class="eyebrow">ЧТО ЭТО ДАЁТ ВАМ / <span data-inspect-index>01</span></p><h4 data-inspect-title>{E(INSPECT_TOPICS[0]["title"])}</h4><p data-inspect-benefit>{E(INSPECT_TOPICS[0]["benefit"])}</p></div><button type="button" class="icon-btn inspect-next" data-inspect-next aria-label="Следующая тема сравнения">{ICON_ARROW}</button></div>
            <div class="workflow-disclaimer"><span class="studio-info-mark" aria-hidden="true">i</span><p>Два самостоятельных примера из материалов бюро. Метки показывают схожие задачи проектирования, а не точное соответствие объектов или состояние «до и после» ремонта.</p></div>
          </div>
          {''.join(phase_panels)}
        </div>
        <div class="material-editorial" data-reveal><div class="material-header"><div><p class="eyebrow">АТЕЛЬЕ МАТЕРИАЛОВ</p><h2>Характер <span class="accent">в деталях.</span></h2></div><p>Три настроения на основе материалов бюро. Выберите палитру, рассмотрите роль каждого оттенка и сохраните понравившееся сочетание.</p></div>
          <div class="material-tabs" role="group" aria-label="Варианты палитры">{''.join(tabs)}</div><div class="material-panels">{''.join(palette_items)}</div>
        </div>
    </div></section>'''

def finder_banner(prefix="",wide=False):
    return f'''<div class="finder-banner {"finder-banner--wide" if wide else ""}" data-reveal><div class="finder-banner-image">{photo("assets/services/planning.webp",prefix,"Пример пространственного планирования")}</div><div class="finder-banner-copy"><p class="eyebrow">ПОДОБРАТЬ ФОРМАТ РАБОТЫ</p><h3>Не знаете, с чего начать?</h3><p>Ответьте на три коротких вопроса об объекте и задаче. Подскажем, какую услугу стоит обсудить в первую очередь.</p></div><button class="btn btn--gold" type="button" data-open-finder><span>Подобрать услугу</span>{ICON_ARROW}</button></div>'''

def package_comparison():
    heads=["Полный дизайн-проект","Технический","3D-визуализация","Срочный","Планировка","Планировка в 3D"]
    rows=[
      ("Обмер и техническое задание",["Входит"]*6),
      ("Планировка",["Входит","Входит","Эскизная","Входит","Входит","Входит"]),
      ("Визуальный образ",["Фотореалистичный","—","Фотореалистичный","По согласованию","—","Монохромный 3D"]),
      ("Рабочие чертежи",["Полный комплект","Полный комплект","—","Для старта и далее","Планы по составу","Планы по составу"]),
      ("Подбор отделки и мебели",["Ведомости","—","—","По согласованным эскизам","—","—"]),
      ("Авторский надзор и комплектация",["Отдельные услуги"]*6),
      ("Стартовая стоимость", [s["price"] for s in SERVICES[:6]]),
      ("Срок", [s["time"] for s in SERVICES[:6]])
    ]
    return f'''<details class="package-comparison"><summary><div><p class="eyebrow">ПОЛЕЗНОЕ СРАВНЕНИЕ</p><h3>Чем отличаются основные услуги?</h3><p>Посмотрите, какие результаты входят в каждый формат.</p></div><span class="faq-icon">{ICON_PLUS}</span></summary><div class="package-comparison-body"><div class="comparison-table-scroll"><table><thead><tr><th scope="col">Что входит</th>{''.join(f'<th scope="col">{E(h)}</th>' for h in heads)}</tr></thead><tbody>{''.join(f'<tr><th scope="row">{E(label)}</th>'+''.join(f'<td class="{"has-item" if cell=="Входит" else "no-item" if cell=="—" else ""}">{E(cell)}</td>' for cell in cells)+"</tr>" for label,cells in rows)}</tbody></table></div><p class="small-note">Сравнение составлено по текущему описанию услуг. Прочерк означает, что позиция не указана в составе; дополнительные работы согласуются отдельно.</p></div></details>'''

def chapter_nav():
    chapters=[("about","01","О бюро"),("portfolio","02","Портфолио"),("philosophy","03","Дизайн-процесс"),("services","04","Услуги"),("process","05","Этапы работы"),("faq","06","Вопросы"),("contacts","07","Контакты")]
    links="".join(f'<a href="#{slug}" data-chapter-link="{slug}" aria-label="{no}. {E(title)}"><span>{no}</span><i aria-hidden="true"></i><strong>{E(title)}</strong></a>' for slug,no,title in chapters)
    return f'<nav class="chapter-nav" aria-label="Разделы главной страницы" hidden><span class="chapter-label">LF / 07</span>{links}</nav>'
def write_page(path,page,title,desc,body,prefix="../"):
    f=DIST/path; f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(layout(page,title,desc,body,prefix),encoding="utf-8")

home=hero()+about_summary()+home_projects()+video_feature()+design_lab()+home_services()+process_section()+faq_section()+contact_content()+chapter_nav()
write_page("index.html","home","Лора Фирсова — премиальные интерьеры | LF.Arch.Buro","Дизайн-бюро полного цикла в Москве. Авторские дизайн-проекты частных интерьеров, портфолио, услуги и цены Лоры Фирсовой.",home,"")
write_page("projects/index.html","projects","Портфолио — Лора Фирсова | LF.Arch.Buro","Современный стиль и ар-деко: 40 фотографий интерьеров LF.Arch.Buro, видео проекта.",project_page())
for story in STORIES:
    write_page(f"projects/{story['id']}/index.html","project-story",story["title"]+" — портфолио LF.Arch.Buro",story["lead"],story_page(story),"../../")
write_page("about/index.html","about","О бюро и Лоре Фирсовой | LF.Arch.Buro","Лора Фирсова — основатель и ведущий дизайнер, архитектурное дизайн-бюро полного цикла.",about_page())
write_page("services/index.html","services","Услуги и цены — LF.Arch.Buro","Дизайн-проект, технический проект, визуализация, планировка, авторский надзор, комплектация и другие услуги. Калькулятор стоимости.",services_page())
write_page("contacts/index.html","contacts","Контакты — LF.Arch.Buro","Связаться с Лорой Фирсовой: Telegram, WhatsApp, телефон, электронная почта.",contacts_page())
for slug,title,paras in [("privacy","Политика в отношении обработки персональных данных",PRIVACY),("consent","Согласие на обработку персональных данных",CONSENT),("marketing","Согласие на получение рассылки и рекламных материалов",MARKETING)]:
    write_page(f"{slug}/index.html",slug,title+" | LF.Arch.Buro",title,legal_page(title,paras))
data={"gallery":GALLERY,"photos":PHOTO_BY_ID,"stories":[{"id":s["id"],"group":s["group"],"title":s["title"],"category":CATS[s["group"]],"lead":s["lead"],"count":len(s["numbers"])} for s in STORIES],
      "services":[{**{k:s[k] for k in ("key","name","price","rates","intro","time") if k in s},"cover":ASSETS["services"][s["key"]]["cover"]} for s in SERVICES],
      "hero":[{**{k:item[k] for k in ("category","title","id","story","story_title")},"gallery":key} for key,num in [("modern",19),("modern",1),("artdeco",3)] for item in [GALLERY[key][num-1]]],
      "stages":[{"key":k,"title":t} for k,t,_ in FIND_STAGES], "telegram":C["telegram"], "hero_chapters":HERO_CHAPTERS, "inspect_topics":INSPECT_TOPICS}
(DIST/"assets/data.js").write_text("window.LF_DATA = "+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
(DIST/"assets/brand/favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#21201f"/><path d="M14 16v32h17M37 48V16h16M37 31h12" fill="none" stroke="#b19777" stroke-width="3.4" stroke-linecap="square"/></svg>',encoding="utf-8")
print("Built",len(list(DIST.rglob("index.html"))),"pages")
