'use strict';
(() => {
  const data=window.LF_DATA||{};
  const photos=data.photos||{}, stories=data.stories||[];
  const prefix=document.body.dataset.prefix||"";
  const reduceMotion=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const q=(s,r=document)=>r.querySelector(s),qa=(s,r=document)=>Array.from(r.querySelectorAll(s));
  const ICON_CLOSE='<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none"><path d="m6 6 12 12M18 6 6 18" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>';
  const ICON_HEART='<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M12 20s-8.2-4.8-9.5-10.3C1.6 5.6 4.7 3 7.6 4.2c1.7.6 3.1 2 4.4 3.7 1.3-1.7 2.7-3.1 4.4-3.7 2.9-1.2 6 1.4 5.1 5.5C20.2 15.2 12 20 12 20Z" stroke="currentColor" stroke-width="1.45" stroke-linejoin="round"/></svg>';
  const make=(tag,cls,text)=>{let e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
  const format=new Intl.NumberFormat("ru-RU",{maximumFractionDigits:0});
  function pluralPhoto(n,mode){
    const ten=n%10,hundred=n%100;
    if(mode==="stories")return n+" "+(ten===1&&hundred!==11?"серия":ten>=2&&ten<=4&&!(hundred>=12&&hundred<=14)?"серии":"серий");
    return n+" "+(ten===1&&hundred!==11?"кадр":ten>=2&&ten<=4&&!(hundred>=12&&hundred<=14)?"кадра":"кадров");
  }
  // Catalogue: story and photo views share a style filter and a meaningful URL.
  qa("[data-library]").forEach(lib=>{
    const viewButtons=qa("[data-library-view]",lib),filterButtons=qa("[data-library-filter]",lib);
    const panels=qa("[data-library-panel]",lib),params=new URLSearchParams(location.search);
    let view=["stories","photos"].includes(params.get("view"))?params.get("view"):"stories";
    let group=["modern","artdeco"].includes(params.get("style"))?params.get("style"):["modern","artdeco"].includes(location.hash.slice(1))?location.hash.slice(1):"all";
    const counter=q("#library-count",lib);
    function update(writeUrl=false){
      let count=0;
      panels.forEach(p=>{
        const isActive=p.dataset.libraryPanel===view;
        p.hidden=!isActive;
        qa("[data-group]",p).forEach(card=>{
          const show=group==="all"||card.dataset.group===group;
          card.hidden=!show;
          if(show&&isActive)count++;
        });
      });
      viewButtons.forEach(b=>{const on=b.dataset.libraryView===view;b.classList.toggle("is-active",on);b.setAttribute("aria-pressed",String(on));});
      filterButtons.forEach(b=>{const on=b.dataset.libraryFilter===group;b.classList.toggle("is-active",on);b.setAttribute("aria-pressed",String(on));});
      if(counter)counter.textContent=pluralPhoto(count,view);
      if(writeUrl){
        const u=new URL(location.href);
        if(view==="stories")u.searchParams.delete("view");else u.searchParams.set("view",view);
        if(group==="all")u.searchParams.delete("style");else u.searchParams.set("style",group);
        if(["modern","artdeco"].includes(u.hash.slice(1)))u.hash="";
        history.replaceState(null,"",u.pathname+u.search+u.hash);
      }
    }
    viewButtons.forEach(b=>b.addEventListener("click",()=>{view=b.dataset.libraryView;update(true);}));
    filterButtons.forEach(b=>b.addEventListener("click",()=>{group=b.dataset.libraryFilter;update(true);}));
    update();
  });

  // Local inspiration board. Only stable image identifiers are stored on this device.
  const key="lf.archburo.lookbook.v2";
  let saved=new Set(),storageAvailable=true;
  function load(){
    try{
      const values=JSON.parse(localStorage.getItem(key)||"[]");
      if(Array.isArray(values))saved=new Set(values.filter(x=>typeof x==="string"&&Object.hasOwn(photos,x)));
    }catch{storageAvailable=false;}
  }
  function persist(){try{localStorage.setItem(key,JSON.stringify([...saved]));}catch{storageAvailable=false;}}
  load();
  const book=q("#lookbook-dialog"),bookItems=q("#lookbook-items"),bookEmpty=q("#lookbook-empty"),bookActions=q("#lookbook-actions"),bookMessage=q("#lookbook-message"),toast=q("#save-toast");
  let toastTimer;
  const items=()=>[...saved].map(id=>photos[id]).filter(Boolean);
  function updateButton(button){
    const id=button?.dataset.saveId,it=photos[id];
    if(!button||!it)return;
    const pressed=saved.has(id);
    button.setAttribute("aria-pressed",String(pressed));
    button.setAttribute("aria-label",(pressed?"Убрать из подборки: ":"Добавить в подборку: ")+it.title);
    button.title=pressed?"Убрать из подборки":"Добавить в подборку";
    if(button.id==="lightbox-save"){const label=q("span",button);if(label)label.textContent=pressed?"В подборке":"В подборку";}
    if(button.classList.contains("material-save-label")){const label=q("span",button);if(label)label.textContent=pressed?"Палитра сохранена":"Сохранить палитру";}
  }
  function showToast(message){
    if(!toast||q("dialog[open]"))return;
    clearTimeout(toastTimer);toast.textContent=message;toast.hidden=false;
    toastTimer=setTimeout(()=>{toast.hidden=true;},2300);
  }
  function renderBrief(){
    qa("[data-brief-lookbook]").forEach(box=>{
      const images=q("[data-brief-thumbs]",box),inc=q("[data-brief-include]",box),empty=q("[data-brief-empty]",box);
      const selected=items();
      const signature=selected.map(it=>it.id).join("|");
      if(box.dataset.selectionSignature!==undefined&&box.dataset.selectionSignature!==signature){
        const result=q(".form-result",box.closest("form"));if(result)result.hidden=true;
      }
      box.dataset.selectionSignature=signature;
      images.replaceChildren();
      for(const it of selected.slice(0,6)){
        const img=make("img","brief-lookbook-thumb");
        img.src=prefix+it.thumb;img.alt=it.title;img.loading="lazy";img.decoding="async";images.append(img);
      }
      if(selected.length>6)images.append(make("span","brief-lookbook-extra","+"+(selected.length-6)));
      inc.hidden=selected.length===0;empty.hidden=selected.length>0;
    });
  }
  function galleryButton(it,cls){
    const b=make("button",cls);
    b.type="button";b.dataset.gallery=it.story||it.viewer;b.dataset.photoId=it.id;return b;
  }
  function renderBook(){
    if(!bookItems)return;
    const selected=items();
    bookItems.replaceChildren();
    bookItems.hidden=selected.length===0;bookEmpty.hidden=selected.length>0;bookActions.hidden=selected.length===0;
    for(const it of selected){
      const article=make("article","lookbook-item"),media=make("div","lookbook-item-media");
      const imgBtn=galleryButton(it,"");imgBtn.setAttribute("aria-label","Открыть: "+it.title);
      const img=make("img");img.src=prefix+it.thumb;img.alt=it.title;img.loading="lazy";img.decoding="async";imgBtn.append(img);
      const remove=make("button","lookbook-remove");remove.type="button";remove.dataset.removeId=it.id;remove.setAttribute("aria-label","Убрать из подборки: "+it.title);remove.title="Убрать из подборки";remove.innerHTML=ICON_CLOSE;media.append(imgBtn,remove);
      const copy=make("div","lookbook-item-copy"),cat=make("span","",it.story_title||it.category),title=galleryButton(it,"");title.textContent=it.title;copy.append(cat,title);
      article.append(media,copy);bookItems.append(article);
    }
  }
  function refresh(){
    qa("[data-lookbook-count]").forEach(el=>el.textContent=String(saved.size));
    qa("[data-open-lookbook]").forEach(el=>el.classList.toggle("has-saved",saved.size>0));
    qa("[data-save-id]").forEach(updateButton);
    renderBrief();
    if(book?.open)renderBook();
  }
  function toggle(id){
    if(!Object.hasOwn(photos,id))return;
    const was=saved.has(id);
    if(was)saved.delete(id);else saved.add(id);
    persist();refresh();
    showToast(was?"Кадр убран из вашей подборки":"Кадр сохранён в вашу подборку");
  }
  window.LF_LOOKBOOK={items,has:id=>saved.has(id),updateButton,refresh};
  document.addEventListener("click",e=>{
    const save=e.target.closest("[data-save-id]");
    if(save&&save.dataset.saveId){e.preventDefault();toggle(save.dataset.saveId);return;}
    const open=e.target.closest("[data-open-lookbook]");
    if(open&&book){
      e.preventDefault();
      const mobile=q("#mobile-nav"),toggle=q(".menu-toggle");
      if(mobile&&!mobile.hidden)toggle?.click();
      if(!book.open)book.showModal();
      if(bookMessage)bookMessage.textContent=storageAvailable?"":"Хранилище браузера недоступно. Подборка действует до закрытия страницы.";
      renderBook();q("[data-close=lookbook-dialog]")?.focus();return;
    }
    const remove=e.target.closest("[data-remove-id]");
    if(remove){
      e.preventDefault();saved.delete(remove.dataset.removeId);persist();refresh();
      if(bookMessage)bookMessage.textContent="Кадр убран из подборки.";
    }
  });
  // Close the lookbook before the existing viewer handles the click.
  book?.addEventListener("click",e=>{if(e.target.closest("[data-gallery][data-photo-id]"))book.close();},{capture:true});
  q("#lookbook-copy")?.addEventListener("click",async()=>{
    const text=items().map((it,i)=>`${i+1}. ${it.story_title?it.story_title+" / ":""}${it.title} (${it.id})`).join("\n");
    try{
      await navigator.clipboard.writeText(text);
      bookMessage.textContent="Названия сохранённых кадров скопированы.";
    }catch{
      const box=make("textarea","lookbook-copy-fallback");box.readOnly=true;box.value=text;box.rows=4;
      bookMessage.replaceChildren(document.createTextNode("Скопируйте выделенный текст: "),box);box.focus();box.select();
    }
  });
  window.addEventListener("storage",e=>{if(e.key===key){load();refresh();}});
  refresh();

  // A choice of three understandable stages or the two views side by side.
  qa("[data-workflow]").forEach(studio=>{
    const controls=qa("[data-workflow-mode]",studio),panels=qa("[data-workflow-panel]",studio);
    const status=q("#workflow-status",studio);
    const messages={
      plan:"01 / Планировка. На чертеже можно оценить зонирование, проходы и размещение мебели.",
      volume:"02 / Объёмная 3D-модель. Нейтральная визуализация помогает проверить масштаб, высоту и пропорции.",
      color:"03 / Цветовая концепция. Отделка, материалы и свет превращают пространственное решение в задуманный интерьер.",
      compare:"Сравнение двух уровней проработки. Выберите тему ниже или отдельный этап выше."
    };
    function activate(mode){
      controls.forEach(b=>{
        const on=b.dataset.workflowMode===mode;
        b.classList.toggle("is-active",on);b.setAttribute("aria-pressed",String(on));
        b.classList.toggle("is-related",mode==="compare"&&["volume","color"].includes(b.dataset.workflowMode));
      });
      panels.forEach(p=>p.hidden=p.dataset.workflowPanel!==mode);
      studio.dataset.workflowActive=mode;
      if(status)status.textContent=messages[mode];
    }
    controls.forEach((b,i)=>{
      b.addEventListener("click",()=>activate(b.dataset.workflowMode));
      b.addEventListener("keydown",e=>{
        if(e.key==="ArrowRight"||e.key==="ArrowLeft"){
          e.preventDefault();
          const next=controls[(i+(e.key==="ArrowRight"?1:-1)+controls.length)%controls.length];
          activate(next.dataset.workflowMode);next.focus({preventScroll:true});
        }
      });
    });
    activate("compare");
  });
  const materials=q(".material-editorial");
  if(materials){
    const tabs=qa("[data-material-tab]",materials),panels=qa("[data-material-panel]",materials);
    function material(id,focus=false){
      tabs.forEach(b=>{const selected=b.dataset.materialTab===id;b.classList.toggle("is-active",selected);b.setAttribute("aria-pressed",String(selected));if(selected&&focus)b.focus({preventScroll:true});});
      panels.forEach(p=>p.hidden=p.dataset.materialPanel!==id);
    }
    tabs.forEach((b,i)=>{
      b.addEventListener("click",()=>material(b.dataset.materialTab));
      b.addEventListener("keydown",e=>{
        if(e.key==="ArrowRight"||e.key==="ArrowLeft"){
          e.preventDefault();const next=(i+(e.key==="ArrowRight"?1:-1)+tabs.length)%tabs.length;material(tabs[next].dataset.materialTab,true);
        }
      });
    });
  }

  // Three-question guide: recommendations follow the actual studio service definitions.
  const finder=q("#finder-dialog"),finderForm=q("#finder-form");
  if(finder&&finderForm){
    const steps=qa("[data-finder-step]",finder),bars=qa(".finder-progress i",finder);
    const next=q("#finder-next"),back=q("#finder-back"),restart=q("#finder-restart"),label=q("#finder-step-label");
    let step=0;
    const stageFallback={start:"full",layout:"planning3d",concept:"technical",ready:"audit",building:"supervision"};
    function go(n){
      step=Math.max(0,Math.min(3,n));
      steps.forEach(el=>el.hidden=Number(el.dataset.finderStep)!==step);
      bars.forEach((b,i)=>b.classList.toggle("is-active",i<=step));
      label.textContent=step<3?"ШАГ "+String(step+1).padStart(2,"0")+" / 03":"РЕЗУЛЬТАТ / 03";
      next.hidden=step===3;back.hidden=step===0||step===3;restart.hidden=step!==3;
      q("span",next).textContent=step===2?"Показать вариант":"Продолжить";
      finder.scrollTop=0;
      if(step===3)recommend();
    }
    function readFields(){
      const f=new FormData(finderForm);
      const object=String(f.get("finder-object")||"Квартира"),stage=String(f.get("finder-stage")||"start"),need=String(f.get("finder-need")||"unsure");
      const raw=Number(f.get("finder-area")),area=raw>=1&&raw<=10000?raw:null;
      return{object,stage,need,area};
    }
    function recommend(){
      const fields=readFields();
      const serviceKey=fields.need==="unsure"?(stageFallback[fields.stage]||"consult-online"):fields.need;
      const s=data.services.find(x=>x.key===serviceKey)||data.services[0];
      q("#finder-result-image").src=prefix+s.cover;q("#finder-result-image").alt=s.name;
      q("#finder-result-name").textContent=s.name;q("#finder-result-desc").textContent=s.intro;
      let price=s.price;
      if(Array.isArray(s.rates)&&fields.area){let n=fields.area,rate=s.rates[n<=60?0:1];price=(s.rates[0]===s.rates[1]?"":"от ")+format.format(n*rate)+" ₽*";}
      q("#finder-result-price").textContent=price;q("#finder-result-time").textContent=s.time;
      const param=new URLSearchParams({service:s.key,object:fields.object,stage:fields.stage});
      if(fields.area)param.set("area",String(fields.area));
      q("#finder-details").href=prefix+"services/#"+s.key;
      const calc=q("#finder-calculator");
      calc.hidden=!Array.isArray(s.rates);
      if(!calc.hidden)calc.href=prefix+"services/?"+param.toString()+"#calculator";
      q("#finder-contact").href=prefix+"contacts/?"+param.toString()+"#contacts";
      q(".finder-recommendation-note",finder).textContent=fields.area&&Array.isArray(s.rates)
        ?"* Предварительный расчёт по базовому тарифу и указанной площади; для вторичного жилья возможна надбавка 5–15%. Окончательная стоимость согласуется индивидуально."
        :"Это ориентир по выбранной задаче, а не окончательное предложение. Состав и стоимость согласуются с Лорой индивидуально.";
    }
    qa("[data-open-finder]").forEach(b=>b.addEventListener("click",()=>{
      finderForm.reset();go(0);finder.showModal();q("[data-close=finder-dialog]")?.focus();
    }));
    next.addEventListener("click",()=>{
      if(step===0){
        const area=q('input[name="finder-area"]',finder);
        if(!area.checkValidity()){area.reportValidity();return;}
      }
      go(step+1);
    });
    back.addEventListener("click",()=>go(step-1));
    restart.addEventListener("click",()=>{finderForm.reset();go(0);});
    qa(".finder-result-links a",finder).forEach(a=>a.addEventListener("click",()=>finder.close()));
    finderForm.addEventListener("submit",e=>{e.preventDefault();if(step<3)next.click();});
  }

  // Prefill the brief when reached from a story or the service guide.
  const params=new URLSearchParams(location.search);
  qa(".brief-form").forEach(form=>{
    const key=params.get("service"),s=data.services.find(x=>x.key===key);
    if(s)form.elements.service.value=s.name;
    const area=Number(params.get("area"));if(area>=1&&area<=10000)form.elements.area.value=String(area);
    const object=params.get("object");
    if(["Квартира","Загородный дом","Другое частное пространство"].includes(object))form.elements.object.value=object;
    const stage=data.stages.find(s=>s.key===params.get("stage"));if(stage)form.elements.stage.value=stage.title;
    const story=stories.find(x=>x.id===params.get("inspiration"));
    if(story){
      const note=q("[data-inspiration-note]",form);
      note.hidden=false;q("[data-inspiration-name]",note).textContent=story.title+" · "+story.category;
      form.elements.inspiration.value=story.title+" ("+story.category+")";
      form.elements.style.value=story.category;
    }
    form.addEventListener("input",()=>{const result=q(".form-result",form);if(result&&!result.hidden)result.hidden=true;});
  });
})();
