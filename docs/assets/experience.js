'use strict';
(() => {
  const q=(s,r=document)=>r.querySelector(s),qa=(s,r=document)=>Array.from(r.querySelectorAll(s));
  const media=window.matchMedia("(prefers-reduced-motion: reduce)");
  const reduce=()=>media.matches;
  const data=window.LF_DATA||{};
  const hero=q(".hero");
  const stagger=(el,cls,ms=800)=>{
    if(!el||reduce())return;
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
    clearTimeout(el._lf4MotionTimer);
    el._lf4MotionTimer=setTimeout(()=>el.classList.remove(cls),ms);
  };
  if(hero){
    const frames=qa(".hero-frame",hero),copy=q(".hero-scene-copy",hero),slices=q(".hero-reveal-slices",hero);
    let transitionTimer=0;
    hero.addEventListener("lf:hero-slide",e=>{
      clearTimeout(transitionTimer);
      frames.forEach(frame=>frame.classList.remove("is-outgoing"));
      if(reduce())return;
      const old=frames[e.detail.previous];
      if(old&&!old.classList.contains("is-active"))old.classList.add("is-outgoing");
      hero.dataset.direction=e.detail.direction;
      stagger(copy,"scene-copy-reveal",780);
      stagger(slices,"scene-slices-moving",1150);
      stagger(q(".hero-caption",hero),"scene-caption-reveal",820);
      transitionTimer=setTimeout(()=>{
        frames.forEach(frame=>frame.classList.remove("is-outgoing","slide-motion"));
      },1450);
    });
    media.addEventListener?.("change",()=>{if(reduce())frames.forEach(f=>f.classList.remove("is-outgoing","slide-motion"));});
  }

  // The paired annotations are a guided comparison of two independent client images.
  const studio=q("[data-workflow]"),topics=data.inspect_topics||[];
  if(studio&&topics.length){
    const inspector=q(".studio-inspector",studio),topicControls=qa("[data-inspect-topic]",inspector),topTabs=qa(".inspect-tab",inspector);
    let current=0;
    function selectTopic(id,animate=true){
      const index=topics.findIndex(t=>t.id===id);
      if(index<0)return;
      current=index;
      const t=topics[index];
      studio.dataset.inspect=t.id;
      topicControls.forEach(b=>{
        const on=b.dataset.inspectTopic===t.id;
        b.classList.toggle("is-active",on);
        b.setAttribute("aria-pressed",String(on));
      });
      for(const side of ["volume","color"]){
        q('[data-inspect-heading="'+side+'"]',inspector).textContent=t[side][2];
        q('[data-inspect-copy="'+side+'"]',inspector).textContent=t[side][3];
      }
      qa("[data-inspect-index]",inspector).forEach(el=>el.textContent=t.n);
      q("[data-inspect-title]",inspector).textContent=t.title;
      q("[data-inspect-benefit]",inspector).textContent=t.benefit;
      if(animate){
        qa(".inspect-caption,.inspect-insight>div",inspector).forEach(el=>stagger(el,"inspect-text-reveal",570));
        qa(".inspect-marker.is-active",inspector).forEach(el=>stagger(el,"marker-pulse",790));
      }
    }
    topicControls.forEach(b=>b.addEventListener("click",()=>selectTopic(b.dataset.inspectTopic)));
    topTabs.forEach((b,i)=>b.addEventListener("keydown",e=>{
      if(!["ArrowLeft","ArrowRight","Home","End"].includes(e.key))return;
      e.preventDefault();
      const n=e.key==="Home"?0:e.key==="End"?topTabs.length-1:(i+(e.key==="ArrowRight"?1:-1)+topTabs.length)%topTabs.length;
      selectTopic(topTabs[n].dataset.inspectTopic);
      topTabs[n].focus({preventScroll:true});
    }));
    q("[data-inspect-next]",inspector)?.addEventListener("click",()=>selectTopic(topics[(current+1)%topics.length].id));
    selectTopic("space",false);
    // Stage assets begin loading just before this chapter enters view, so a
    // selection reveals the actual image immediately instead of a blank frame.
    function prepareExamples(){
      qa(".stage-example img,.stage-thumb img",studio).forEach(img=>{img.loading="eager";});
    }
    if("IntersectionObserver" in window){
      const preloadObserver=new IntersectionObserver(entries=>{
        if(entries[0]?.isIntersecting){prepareExamples();preloadObserver.disconnect();}
      },{rootMargin:"400px 0px",threshold:0});
      preloadObserver.observe(studio);
    }
    qa("[data-workflow-mode]",studio).forEach(b=>b.addEventListener("click",prepareExamples,{once:true}));

    qa("[data-workflow-jump]",studio).forEach(b=>b.addEventListener("click",()=>{
      const target=qa("[data-workflow-mode]",studio).find(t=>t.dataset.workflowMode===b.dataset.workflowJump);
      if(!target)return;
      target.click();
      target.focus({preventScroll:true});
      const rect=target.getBoundingClientRect();
      if(rect.top<100||rect.bottom>window.innerHeight)target.scrollIntoView({block:"center",behavior:reduce()?"auto":"smooth"});
    }));
  }

  // Nine curated examples. Each is separately captioned and opens intact in the existing viewer.
  qa("[data-stage-gallery]").forEach(gallery=>{
    const buttons=qa("[data-stage-example]",gallery),pictures=qa("[data-stage-picture]",gallery),count=q("[data-stage-count]",gallery);
    function choose(n){
      const index=(n+buttons.length)%buttons.length;
      buttons.forEach((b,i)=>{
        b.classList.toggle("is-active",i===index);
        b.setAttribute("aria-pressed",String(i===index));
      });
      pictures.forEach((p,i)=>p.hidden=i!==index);
      if(count)count.textContent=String(index+1).padStart(2,"0")+" / "+String(pictures.length).padStart(2,"0");
      stagger(pictures[index],"stage-picture-reveal",700);
    }
    buttons.forEach((b,i)=>{
      b.addEventListener("click",()=>choose(i));
      b.addEventListener("keydown",e=>{
        if(!["ArrowLeft","ArrowRight"].includes(e.key))return;
        e.preventDefault();
        const next=(i+(e.key==="ArrowRight"?1:-1)+buttons.length)%buttons.length;
        choose(next);buttons[next].focus({preventScroll:true});
      });
    });
    const lens=qa("[data-color-lens]",gallery);
    lens.forEach(b=>b.addEventListener("click",()=>{
      const mono=b.dataset.colorLens==="mono";
      gallery.classList.toggle("is-mono",mono);
      lens.forEach(control=>{
        const on=control===b;control.classList.toggle("is-active",on);
        control.setAttribute("aria-pressed",String(on));
      });
      q("[data-lens-status]",gallery).textContent=mono?"Показана та же иллюстрация без цвета, чтобы оценить геометрию.":"Показана оригинальная цветовая иллюстрация.";
    }));
  });

  qa("[data-material-panel]").forEach(panel=>{
    const swatches=qa("[data-palette-swatch]",panel),focus=q(".palette-focus",panel);
    if(!focus)return;
    function choose(i){
      const button=swatches[i];
      if(!button)return;
      swatches.forEach((b,j)=>{
        b.classList.toggle("is-active",j===i);b.setAttribute("aria-pressed",String(i===j));
      });
      const color=button.dataset.color;
      if(/^#[0-9a-f]{3,8}$/i.test(color))focus.style.setProperty("--focus-swatch",color);
      q("[data-palette-name]",focus).textContent=button.dataset.colorName;
      q("[data-palette-role]",focus).textContent=button.dataset.colorRole;
      q("[data-palette-code]",focus).textContent=color.toUpperCase();
      stagger(focus,"palette-reveal",640);
    }
    swatches.forEach((b,i)=>{
      b.addEventListener("click",()=>choose(i));
      b.addEventListener("keydown",e=>{
        if(!["ArrowRight","ArrowLeft"].includes(e.key))return;
        e.preventDefault();const next=(i+(e.key==="ArrowRight"?1:-1)+swatches.length)%swatches.length;
        choose(next);swatches[next].focus({preventScroll:true});
      });
    });
  });

  // A real, local studio video is silent in the page, loaded and played only in view.
  const cinema=q("[data-cinema]");
  if(cinema){
    const video=q(".cinema-preview",cinema),toggle=q("[data-cinema-toggle]",cinema),label=q("[data-cinema-label]",cinema);
    let inView=false,userPaused=false,failed=false,playToken=0;
    const allowAuto=()=>!reduce()&&!navigator.connection?.saveData;
    const render=()=>{
      if(!toggle)return;
      toggle.hidden=!allowAuto()||failed;
      const paused=userPaused||video.paused;
      toggle.setAttribute("aria-pressed",String(userPaused));
      toggle.setAttribute("aria-label",paused?"Включить фоновое видео":"Приостановить фоновое видео");
      q(".cinema-pause-icon",toggle).textContent=paused?"▷":"Ⅱ";
      label.textContent=paused?"Движение фона":"Пауза фона";
    };
    async function sync(){
      const token=++playToken;
      const canPlay=inView&&!document.hidden&&!q("dialog[open]")&&!userPaused&&!failed&&allowAuto();
      if(!canPlay){video.pause();render();return;}
      if(!video.getAttribute("src")){video.src=video.dataset.previewSrc;video.muted=true;video.load();}
      try{
        await video.play();
        if(token!==playToken){if(!inView||userPaused||document.hidden||q("dialog[open]")||reduce())video.pause();return;}
        cinema.classList.add("cinema-playing");
      }catch(e){
        if(token===playToken&&e.name!=="AbortError"){userPaused=true;cinema.classList.remove("cinema-playing");}
      }
      render();
    }
    toggle?.addEventListener("click",()=>{userPaused=!video.paused&&!userPaused;sync();});
    video.addEventListener("playing",()=>{cinema.classList.add("cinema-playing");render();});
    video.addEventListener("error",()=>{failed=true;cinema.classList.remove("cinema-playing");render();});
    if("IntersectionObserver" in window){
      new IntersectionObserver(entries=>{inView=(entries[0]?.intersectionRatio||0)>=.28;sync();},{threshold:[0,.28,.65]}).observe(cinema);
    }
    document.addEventListener("visibilitychange",sync);
    media.addEventListener?.("change",sync);
    q("[data-open-video]",cinema)?.addEventListener("click",()=>{video.pause();sync();});
    q("#video-dialog")?.addEventListener("close",sync);
    render();
  }

  // The desktop chapter index follows natural scrolling, without hijacking it.
  const nav=q(".chapter-nav");
  if(nav){
    const links=qa("[data-chapter-link]",nav),chapters=links.map(a=>document.getElementById(a.dataset.chapterLink));
    let pending=false;
    function update(){
      const header=q(".site-header"),top=header?.getBoundingClientRect().height||76;
      const probe=top+Math.min(220,window.innerHeight*.29);
      let current=-1;
      chapters.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<probe)current=i;});
      nav.hidden=current<0||window.innerWidth<1230;
      links.forEach((a,i)=>{
        a.classList.toggle("is-current",i===current);
        a.classList.toggle("is-passed",i<current);
        if(i===current)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");
      });
      pending=false;
    }
    function schedule(){if(!pending){pending=true;requestAnimationFrame(update);}}
    addEventListener("scroll",schedule,{passive:true});
    addEventListener("resize",schedule,{passive:true});
    update();
  }
})();
