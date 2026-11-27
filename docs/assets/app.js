'use strict';
(() => {
  const data = window.LF_DATA || {};
  const prefix = document.body.dataset.prefix || "";
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const q = (sel, root=document) => root.querySelector(sel);
  const qa = (sel, root=document) => Array.from(root.querySelectorAll(sel));
  document.documentElement.classList.add("js");

  // Header: compact mobile navigation and a subtle reading progress line.
  const menuToggle=q(".menu-toggle"), menu=q("#mobile-nav");
  function closeMenu(){
    if(!menu || !menuToggle)return;
    menu.hidden=true;
    menuToggle.setAttribute("aria-expanded","false");
    menuToggle.setAttribute("aria-label","Открыть меню");
  }
  if(menuToggle && menu){
    menuToggle.addEventListener("click",()=>{
      if(!menu.hidden){closeMenu();return;}
      menu.hidden=false;
      menuToggle.setAttribute("aria-expanded","true");
      menuToggle.setAttribute("aria-label","Закрыть меню");
    });
    qa("a",menu).forEach(a=>a.addEventListener("click",closeMenu));
    document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!menu.hidden){closeMenu();menuToggle.focus();}});
    document.addEventListener("pointerdown",e=>{if(!menu.hidden && !menu.contains(e.target) && !menuToggle.contains(e.target)) closeMenu();});
    window.addEventListener("resize",()=>{if(window.innerWidth>860)closeMenu();});
  }
  const progress=q(".scroll-progress");
  let scrollFrame=false;
  function updateProgress(){
    if(progress){
      const max=document.documentElement.scrollHeight-window.innerHeight;
      progress.style.width=(max>0?Math.max(0,Math.min(100,window.scrollY/max*100)):0)+"%";
    }
    scrollFrame=false;
  }
  window.addEventListener("scroll",()=>{if(!scrollFrame){scrollFrame=true;requestAnimationFrame(updateProgress);}}, {passive:true});
  updateProgress();

  // Hero slider: restrained transitions, buttons, progress and a pause control.
  const hero=q(".hero");
  if(hero && data.hero && data.hero.length){
    const frames=qa(".hero-frame",hero), dots=qa("[data-slide-to]",hero);
    const currentNumber=q("#hero-number"), category=q("#hero-category"), link=q("#hero-project"), pauseButton=q("#hero-pause"), storyLink=q("#hero-story-link");
    let index=0, elapsed=0, last=performance.now(), paused=reduceMotion, hover=false, inView=true;
    const duration=11500;
    const chapters=data.hero_chapters||[];
    const signature=q("#hero-signature",hero),lead=q("#hero-lead",hero),sceneNote=q("#hero-scene-note",hero);
    const icon=link?.querySelector("svg")?.cloneNode(true);
    const storyIcon=storyLink?.querySelector("svg")?.cloneNode(true);
    const progressBars=dots.map(d=>q(".hero-thumb-progress",d));
    function renderProgress(all=false){
      const current=Math.min(1,elapsed/duration);
      if(all)progressBars.forEach((bar,i)=>{if(bar)bar.style.transform="scaleX("+(i<index?1:i===index?current:0)+")";});
      else if(progressBars[index])progressBars[index].style.transform="scaleX("+current+")";
    }
    function setSlide(n){
      const previous=index, direction=n>=index?"forward":"back";
      index=(n+frames.length)%frames.length; elapsed=0;
      frames.forEach((f,i)=>{f.classList.toggle("is-active",i===index);f.setAttribute("aria-hidden",String(i!==index));});
      dots.forEach((d,i)=>{d.classList.toggle("is-active",i===index);d.setAttribute("aria-pressed",String(i===index));});
      const item=data.hero[index],chapter=chapters[index];
      hero.dataset.scene=String(index);
      if(chapter){
        if(signature)signature.textContent=chapter.signature;
        if(lead)lead.textContent=chapter.lead;
        if(sceneNote)sceneNote.textContent=chapter.story_note;
        hero.style.setProperty("--scene-accent",chapter.tone);
      }
      currentNumber.textContent=String(index+1).padStart(2,"0");
      category.textContent=item.category;
      link.replaceChildren(document.createTextNode(item.title+" "));
      if(icon)link.append(icon.cloneNode(true));
      link.dataset.gallery=item.gallery;link.dataset.photoId=item.id;
      if(storyLink&&item.story){
        storyLink.href=prefix+"projects/"+item.story+"/";
        storyLink.replaceChildren(document.createTextNode(item.story_title+" "));
        if(storyIcon)storyLink.append(storyIcon.cloneNode(true));
      }
      renderProgress(true);
      if(previous!==index)hero.dispatchEvent(new CustomEvent("lf:hero-slide",{detail:{index,previous,direction}}));
    }
    function renderPause(){
      pauseButton.setAttribute("aria-label",paused?"Возобновить слайд-шоу":"Приостановить слайд-шоу");
      pauseButton.title=paused?"Возобновить":"Пауза";
      pauseButton.innerHTML=paused?'<svg aria-hidden="true" viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="m9 5 11 7-11 7V5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>':'<svg aria-hidden="true" viewBox="0 0 24 24" width="15" height="15" fill="none"><path d="M9 5v14m6-14v14" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>';
    }
    q("#hero-prev")?.addEventListener("click",()=>setSlide(index-1));
    q("#hero-next")?.addEventListener("click",()=>setSlide(index+1));
    dots.forEach(d=>d.addEventListener("click",()=>setSlide(Number(d.dataset.slideTo))));
    pauseButton?.addEventListener("click",()=>{paused=!paused;renderPause();});
    hero.addEventListener("keydown",e=>{
      if(!e.target.closest(".hero-timeline,.hero-controls"))return;
      if(["ArrowLeft","ArrowRight"].includes(e.key)){
        e.preventDefault();setSlide(index+(e.key==="ArrowRight"?1:-1));
      }
    });
    let touch=null;
    hero.addEventListener("touchstart",e=>{
      if(e.touches.length!==1||e.target.closest("a,button,input")){touch=null;return;}
      touch={x:e.touches[0].clientX,y:e.touches[0].clientY};
    },{passive:true});
    hero.addEventListener("touchend",e=>{
      if(!touch||!e.changedTouches.length)return;
      const dx=e.changedTouches[0].clientX-touch.x,dy=e.changedTouches[0].clientY-touch.y;
      if(Math.abs(dx)>55&&Math.abs(dx)>Math.abs(dy)*1.8)setSlide(index+(dx<0?1:-1));
      touch=null;
    },{passive:true});
    hero.addEventListener("touchcancel",()=>touch=null,{passive:true});
    if(window.matchMedia("(hover: hover)").matches){
      hero.addEventListener("pointerenter",()=>hover=true);hero.addEventListener("pointerleave",()=>hover=false);
    }
    if("IntersectionObserver" in window){new IntersectionObserver(entries=>{inView=entries[0]?.isIntersecting??true;},{threshold:0.15}).observe(hero);}
    function tick(now){
      const dt=Math.min(now-last,100);
      last=now;
      if(!paused && !hover && inView && !document.hidden && !hero.contains(document.activeElement) && !q("dialog[open]") && !document.documentElement.classList.contains("lf-intro")){
        elapsed+=dt;
        if(elapsed>=duration)setSlide(index+1);else renderProgress();
      }
      requestAnimationFrame(tick);
    }
    setSlide(0);renderPause();requestAnimationFrame(tick);
  }

  // Gallery filters, with independent treatment of featured and full catalogs.
  qa("[data-portfolio]").forEach(portfolio=>{
    const cards=qa(".project-card",portfolio), controls=qa("[data-filter]",portfolio);
    const count=q(".collection-count",portfolio), full=portfolio.dataset.portfolio==="all";
    function filter(group,{updateHash=false}={}){
      portfolio.classList.toggle("is-filtered",group!=="all");
      let visible=0;
      for(const card of cards){
        const show=group==="all"?(full||card.dataset.featured==="1"):card.dataset.group===group;
        card.hidden=!show;
        if(show)visible++;
      }
      controls.forEach(b=>{const active=b.dataset.filter===group;b.classList.toggle("is-active",active);b.setAttribute("aria-pressed",String(active));});
      if(count)count.textContent=full?`${visible} фотографий`:group==="all"?"Избранные кадры":`${visible} из 20 кадров`;
      const empty=q(".empty-gallery",portfolio);if(empty)empty.hidden=visible>0;
      if(updateHash && full){
        const hash=group==="all"?"":"#"+group;
        history.replaceState(null,"",location.pathname+location.search+hash);
      }
    }
    controls.forEach(b=>b.addEventListener("click",()=>filter(b.dataset.filter,{updateHash:true})));
    let requested=location.hash.slice(1);
    filter(full&&["modern","artdeco"].includes(requested)?requested:"all");
    if(full)window.addEventListener("hashchange",()=>{
      const key=location.hash.slice(1);
      if(["modern","artdeco","all",""].includes(key))filter(key||"all");
    });
  });

  // Full-screen photo viewer: real original client assets, thumbnails, keyboard and swipe.
  const lightbox=q("#lightbox"), lightImage=q("#lightbox-img"), thumbStrip=q("#lightbox-thumbs");
  let collection=[], photoIndex=0, previousFocus=null, pointerStart=null;
  function updatePhoto(focusThumb=false){
    if(!collection.length)return;
    const photo=collection[photoIndex];
    lightImage.src=prefix+photo.src;
    lightImage.alt=photo.title+" — LF.Arch.Buro";
    q("#lightbox-category").textContent=photo.category||"LF.Arch.Buro";
    q("#lightbox-title").textContent=photo.title;
    const desc=q("#lightbox-description");if(desc)desc.textContent=photo.caption||"";
    const storyLink=q("#lightbox-story-link");
    if(storyLink){
      storyLink.hidden=!photo.story;
      if(photo.story)storyLink.href=document.body.dataset.page==="project-story"&&location.pathname.endsWith("/"+photo.story+"/")?"#story-gallery":prefix+"projects/"+photo.story+"/";
      else storyLink.removeAttribute("href");
    }
    const save=q("#lightbox-save");
    if(save){save.dataset.saveId=photo.id;window.LF_LOOKBOOK?.updateButton(save);}

    q("#lightbox-counter").textContent=`${String(photoIndex+1).padStart(2,"0")} / ${String(collection.length).padStart(2,"0")}`;
    const buttons=qa("button",thumbStrip);
    buttons.forEach((b,i)=>{b.classList.toggle("is-active",i===photoIndex);b.setAttribute("aria-pressed",String(i===photoIndex));});
    const current=buttons[photoIndex];
    if(current && lightbox.open){
      const left=current.offsetLeft-thumbStrip.offsetLeft;
      if(left<thumbStrip.scrollLeft || left+current.offsetWidth>thumbStrip.scrollLeft+thumbStrip.clientWidth){
        thumbStrip.scrollTo({left:Math.max(0,left-thumbStrip.clientWidth/2+current.offsetWidth/2),behavior:reduceMotion?"auto":"smooth"});
      }
      if(focusThumb)current.focus({preventScroll:true});
    }
    q(".lightbox-prev").hidden=collection.length<2;
    q(".lightbox-next").hidden=collection.length<2;
    if(collection.length>1){
      const next=new Image();next.src=prefix+collection[(photoIndex+1)%collection.length].src;
    }
    document.dispatchEvent(new CustomEvent("lf:lightbox-photo",{detail:{id:photo.id}}));
  }
  function changePhoto(n){if(collection.length){photoIndex=(n+collection.length)%collection.length;updatePhoto();}}
  function openGallery(group,id,trigger){
    const items=data.gallery?.[group];
    if(!lightbox||!Array.isArray(items)||!items.length)return;
    collection=items;photoIndex=Math.max(0,items.findIndex(it=>it.id===id));previousFocus=trigger;
    thumbStrip.replaceChildren();
    items.forEach((it,i)=>{
      const b=document.createElement("button"), img=document.createElement("img");
      b.type="button";b.setAttribute("aria-label",`Фото ${i+1}: ${it.title}`);
      img.src=prefix+it.thumb;img.alt="";img.loading="lazy";img.decoding="async";
      b.append(img);b.addEventListener("click",()=>changePhoto(i));thumbStrip.append(b);
    });
    if(!lightbox.open){lightbox.showModal();}
    updatePhoto();q("[data-close=lightbox]")?.focus();
  }
  document.addEventListener("click",e=>{
    const trigger=e.target.closest("[data-gallery][data-photo-id]");
    if(trigger){e.preventDefault();openGallery(trigger.dataset.gallery,trigger.dataset.photoId,trigger);}
  });
  if(lightbox){
    q("#lightbox-story-link",lightbox)?.addEventListener("click",()=>lightbox.close());
    q(".lightbox-prev",lightbox).addEventListener("click",()=>changePhoto(photoIndex-1));
    q(".lightbox-next",lightbox).addEventListener("click",()=>changePhoto(photoIndex+1));
    lightbox.addEventListener("keydown",e=>{
      if(e.key==="ArrowLeft"){e.preventDefault();changePhoto(photoIndex-1);}
      if(e.key==="ArrowRight"){e.preventDefault();changePhoto(photoIndex+1);}
      if(e.key==="Home"){e.preventDefault();changePhoto(0);}
      if(e.key==="End"){e.preventDefault();changePhoto(collection.length-1);}
    });
    lightImage.style.touchAction="pan-y";
    lightImage.addEventListener("pointerdown",e=>{if(e.pointerType!=="mouse")pointerStart={x:e.clientX,y:e.clientY};});
    lightImage.addEventListener("pointerup",e=>{
      if(!pointerStart)return;
      const dx=e.clientX-pointerStart.x,dy=e.clientY-pointerStart.y;
      if(Math.abs(dx)>50 && Math.abs(dx)>Math.abs(dy)*1.7)changePhoto(photoIndex+(dx<0?1:-1));
      pointerStart=null;
    });
    lightImage.addEventListener("pointercancel",()=>pointerStart=null);
    lightbox.addEventListener("close",()=>{if(previousFocus?.isConnected&&previousFocus.getClientRects().length)previousFocus.focus({preventScroll:true});else q(".header-lookbook")?.focus({preventScroll:true});});
  }
  qa("[data-close]").forEach(btn=>btn.addEventListener("click",()=>document.getElementById(btn.dataset.close)?.close()));
  qa("dialog").forEach(d=>d.addEventListener("click",e=>{
    if(e.target===d){
      const rect=d.getBoundingClientRect();
      if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)d.close();
    }
  }));
  const videoDialog=q("#video-dialog"), video=q("#project-video");
  let videoTrigger=null;
  qa("[data-open-video]").forEach(b=>b.addEventListener("click",()=>{
    if(!videoDialog||!video)return;
    videoTrigger=b;
    if(!video.getAttribute("src"))video.src=video.dataset.src;
    videoDialog.showModal();
    video.play().catch(()=>{});
  }));
  videoDialog?.addEventListener("close",()=>{video?.pause();videoTrigger?.focus({preventScroll:true});});

  // Project stages as a keyboard-accessible tabbed presentation.
  qa(".process-layout").forEach(process=>{
    const tabs=qa(".process-tab",process), panels=qa(".process-panel",process);
    function activate(i,focus=false){
      i=(i+tabs.length)%tabs.length;
      process.dataset.processIndex=String(i);
      process.style.setProperty("--process-progress",((i+1)/tabs.length*100)+"%");
      tabs.forEach((t,k)=>{t.classList.toggle("is-active",k===i);t.setAttribute("aria-selected",String(k===i));t.tabIndex=k===i?0:-1;});
      panels.forEach((p,k)=>{p.hidden=k!==i;p.classList.toggle("is-active",k===i);});
      if(focus)tabs[i].focus();
      if(window.innerWidth<=760){
        const bar=tabs[i].parentElement;
        const target=tabs[i].offsetLeft-bar.offsetLeft+tabs[i].offsetWidth/2-bar.clientWidth/2;
        bar.scrollTo({left:Math.max(0,target),behavior:reduceMotion?"auto":"smooth"});
      }
    }
    tabs.forEach((tab,i)=>{
      tab.addEventListener("click",()=>activate(i));
      tab.addEventListener("keydown",e=>{
        const next={ArrowRight:i+1,ArrowDown:i+1,ArrowLeft:i-1,ArrowUp:i-1,Home:0,End:tabs.length-1}[e.key];
        if(next!==undefined){e.preventDefault();activate(next,true);}
      });
    });
    qa("[data-next-step]",process).forEach(b=>b.addEventListener("click",()=>activate(Number(b.dataset.nextStep))));
  });

  // Service and FAQ disclosures. Anchor links take visitors directly to the requested service.
  qa(".service-group,.faq-list").forEach(group=>{
    const details=qa(":scope > details",group);
    details.forEach(d=>d.addEventListener("toggle",()=>{
      if(d.open)details.forEach(other=>{if(other!==d&&other.open)other.open=false;});
    }));
  });
  function openServiceFromHash(){
    if(document.body.dataset.page!=="services"||!location.hash)return;
    const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if(target?.matches(".service-detail")){
      target.open=true;
      requestAnimationFrame(()=>target.scrollIntoView({block:"start",behavior:"instant"}));
    }
  }
  openServiceFromHash();
  window.addEventListener("hashchange",openServiceFromHash);

  // Transparent calculation using the bureau's published tariff brackets.
  const calc=q("#cost-calculator");
  if(calc){
    const service=q("#calc-service"), area=q("#calc-area"), range=q("#calc-range"), out=q("#calc-output"), rateText=q("#calc-rate"), note=q("#calc-note"), contact=q("#calc-contact");
    const format=new Intl.NumberFormat("ru-RU",{maximumFractionDigits:0});
    function recalc(){
      const s=data.services.find(x=>x.key===service.value && Array.isArray(x.rates));
      const n=Number(area.value);
      const secondary=q('input[name="housing"]:checked',calc)?.value==="secondary";
      if(!s || !Number.isFinite(n)||n<1||n>10000){
        rateText.textContent="Укажите площадь от 1 до 10 000 м²";
        out.textContent="—";
        note.textContent="Введите корректное значение площади.";
        contact.removeAttribute("href");contact.setAttribute("aria-disabled","true");contact.style.opacity=".5";return;
      }
      const rate=s.rates[n<=60?0:1], base=n*rate;
      range.value=String(Math.max(Number(range.min),Math.min(Number(range.max),n)));
      const fixed=s.rates[0]===s.rates[1];
      rateText.textContent=(fixed?"":"От ")+format.format(rate)+" ₽/м²"+(secondary?" + 5–15%":"");
      out.textContent=secondary?format.format(Math.ceil(base*1.05))+" – "+format.format(Math.ceil(base*1.15))+" ₽":(fixed?"":"от ")+format.format(base)+" ₽";
      note.textContent=secondary?"Ориентир по базовому тарифу с надбавкой 5–15%. Итоговая стоимость согласовывается индивидуально.":"Предварительный расчёт стоимости по выбранной площади. Итоговая стоимость согласовывается индивидуально.";
      const text=`Здравствуйте! Хочу обсудить услугу: ${s.name}. Площадь: ${format.format(n)} м². Тип жилья: ${secondary?"вторичное жильё":"новостройка / дом"}. Предварительный расчёт: ${out.textContent}.`;
      contact.href=data.telegram+"?text="+encodeURIComponent(text);
      contact.removeAttribute("aria-disabled");contact.style.opacity="";
    }
    range.addEventListener("input",()=>{area.value=range.value;recalc();});
    area.addEventListener("input",recalc);
    service.addEventListener("change",recalc);
    qa('input[name="housing"]',calc).forEach(r=>r.addEventListener("change",recalc));
    const params=new URLSearchParams(location.search);
    if(data.services.some(s=>s.key===params.get("service")&&Array.isArray(s.rates)))service.value=params.get("service");
    const initialArea=Number(params.get("area"));
    if(initialArea>=1&&initialArea<=10000)area.value=String(initialArea);
    recalc();
  }

  // A brief is drafted locally. No lead is transmitted without the visitor sending it.
  qa(".brief-form").forEach(form=>{
    const result=q(".form-result",form);
    form.addEventListener("submit",e=>{
      e.preventDefault();
      if(!form.checkValidity()){form.reportValidity();return;}
      const fields=new FormData(form);
      const name=String(fields.get("name")||"").trim();
      if(!name){form.elements.name.setCustomValidity("Пожалуйста, укажите имя.");form.elements.name.reportValidity();return;}
      const area=String(fields.get("area")||"").trim(), message=String(fields.get("message")||"").trim(), service=String(fields.get("service")||"");
      const object=String(fields.get("object")||""), stage=String(fields.get("stage")||""), style=String(fields.get("style")||""), inspiration=String(fields.get("inspiration")||"");
      const saved=fields.get("includeFavorites")&&window.LF_LOOKBOOK?window.LF_LOOKBOOK.items():[];
      const references=saved.map((item,i)=>`${i+1}. ${item.story_title?item.story_title+" / ":""}${item.title} (${item.id})`).join("\n");
      const text=[
        "Здравствуйте, Лора! Хочу обсудить проект.", 
        "Меня зовут "+name+".",
        object?"Тип объекта: "+object+".":"",
        area?"Площадь: "+area+" м².":"",
        stage?"Этап: "+stage+".":"",
        "Интересует: "+service+".",
        style?"Близкий стиль: "+style+".":"",
        inspiration?"Понравилась интерьерная серия: "+inspiration+".":"",
        message?"О проекте: "+message:"",
        references?"\nМоя подборка кадров и материалов:\n"+references:""
      ].filter(Boolean).join("\n");
      const url=data.telegram+"?text="+encodeURIComponent(text);
      result.hidden=false;result.replaceChildren();
      const info=document.createElement("p");info.className="form-result-info";info.setAttribute("role","status");info.textContent="Обращение подготовлено. Проверьте текст, затем откройте Telegram.";result.append(info);
      const preview=document.createElement("textarea");
      preview.className="message-preview";preview.readOnly=true;preview.value=text;preview.rows=Math.min(10,Math.max(5,text.split("\n").length+1));preview.setAttribute("aria-label","Подготовленный текст обращения");result.append(preview);
      const actions=document.createElement("div");actions.className="message-actions";
      const open=document.createElement("a");open.href=url.length<7500?url:data.telegram;open.target="_blank";open.rel="noopener noreferrer";open.className="btn btn--gold";open.textContent="Открыть Telegram ↗";actions.append(open);
      const copy=document.createElement("button");copy.type="button";copy.className="btn btn--outline";copy.textContent="Скопировать текст";
      copy.addEventListener("click",async()=>{
         try{await navigator.clipboard.writeText(text);copy.textContent="Скопировано";}catch{preview.focus();preview.select();copy.textContent="Текст выделен — скопируйте";}
      });
      actions.append(copy);result.append(actions);
      if(url.length>=7500){const n=document.createElement("p");n.textContent="В подборке много кадров. Скопируйте текст целиком и вставьте его в чат с Лорой.";result.append(n);}
      result.scrollIntoView({block:"nearest",behavior:reduceMotion?"auto":"smooth"});
    });
    form.elements.name.addEventListener("input",()=>form.elements.name.setCustomValidity(""));
  });

})();
