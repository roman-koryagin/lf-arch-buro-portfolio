'use strict';
(() => {
  const html=document.documentElement;
  const hero=document.querySelector(".hero");
  const reduce=window.matchMedia("(prefers-reduced-motion: reduce)");
  if(reduce.matches){html.classList.remove("lf-intro");return;}
  const q=(s,r=document)=>r.querySelector(s),qa=(s,r=document)=>Array.from(r.querySelectorAll(s));
  // The introduction is an optional, short choreography over an already usable page.
  let introTimer=0;
  function endIntro(){
    clearTimeout(introTimer);
    html.classList.remove("lf-intro");
    if(hero)hero.dataset.entryMotion="complete";
  }
  function playIntro(reset=false){
    if(!hero||reduce.matches){endIntro();return;}
    if(reset){
      html.classList.remove("lf-intro");
      void hero.offsetWidth;
      html.classList.add("lf-intro");
    }
    if(!html.classList.contains("lf-intro"))return;
    clearTimeout(introTimer);
    hero.dataset.entryMotion="running";
    introTimer=setTimeout(endIntro,2150);
  }
  if(hero){
    if(location.hash||window.scrollY>60)endIntro();else if(html.classList.contains("lf-intro"))playIntro();
    else hero.dataset.entryMotion="complete";
    q("[data-replay-intro]",hero)?.addEventListener("click",()=>{
      window.scrollTo({top:0,behavior:"instant"});
      playIntro(true);
    });
    window.addEventListener("pagehide",endIntro);
    hero.addEventListener("lf:hero-slide",event=>{
      if(html.classList.contains("lf-intro"))endIntro();
      hero.dataset.direction=event.detail.direction;
      const frame=q(".hero-frame.is-active",hero),caption=q(".hero-caption",hero);
      qa(".hero-frame.slide-motion",hero).forEach(el=>el.classList.remove("slide-motion"));
      caption?.classList.remove("caption-motion");
      if(frame){void frame.offsetWidth;frame.classList.add("slide-motion");}
      if(caption){void caption.offsetWidth;caption.classList.add("caption-motion");}
    });
  }
  let photoSerial=0;
  document.addEventListener("lf:lightbox-photo",()=>{
    const img=q("#lightbox-img"),dialog=q("#lightbox");
    if(!img||!dialog)return;
    const serial=++photoSerial;
    img.classList.remove("photo-switch");
    const reveal=()=>{
      if(serial!==photoSerial||!dialog.open)return;
      void img.offsetWidth;
      img.classList.add("photo-switch");
    };
    if(img.decode)img.decode().catch(()=>{}).then(reveal);
    else if(img.complete)reveal();
    else img.addEventListener("load",reveal,{once:true});
  });
  // One-time entrance animations; the frame geometry never changes.
  // Scope effects to one target at a time to avoid compounded transitions.
  const selectors=[
    "[data-reveal]",".story-card",".project-card[data-photo-card]",".project-card",
    ".story-hero-copy",".story-hero-cover",".story-concept-layout>div:first-child",
    ".story-detail-rows article",".principles-grid article",".service-detail",
    ".workflow-studio",".banner-content",".story-idea-cta .container",
    ".story-next-section .container",".material-editorial",".finder-banner",
    ".bio-workflow",".studio-values",".story-figure"
  ].join(",");
  const frames=[
    ".story-card-image",".project-image",".service-photo",".story-hero-cover-image",
    ".story-figure-image",".workflow-frame-image",".material-image",".process-image",
    ".finder-banner-image",".service-summary-image",".bio-portrait",".portrait-frame",
    ".story-next-image",".video-feature-image"
  ].join(",");
  const all=qa(selectors);
  const targets=all.filter(el=>!el.parentElement?.closest(selectors));
  if(!("IntersectionObserver" in window))return;
  let focusTarget=null;
  function makeVisible(el){el.classList.add("motion-visible");observer.unobserve(el);}
  const observer=new IntersectionObserver(entries=>{
    entries.forEach(entry=>{
      if(entry.isIntersecting||entry.boundingClientRect.bottom<0)makeVisible(entry.target);
    });
  },{rootMargin:"0px 0px 9% 0px",threshold:.015});
  targets.forEach((el,i)=>{
    const rect=el.getBoundingClientRect();
    el.classList.add("motion-target");
    if(el.matches(".section-heading"))el.classList.add("motion-heading");
    const photos=[...(el.matches(frames)?[el]:[]),...qa(frames,el)];
    if(photos.length){
      // Only the outer image boundary gets a shutter; keep all picture boxes fixed.
      photos.filter(frame=>!photos.some(other=>other!==frame&&other.contains(frame))).forEach(frame=>frame.classList.add("motion-frame"));
      if(el.matches(".story-card,.project-card,.story-figure,.service-preview,.portrait-frame,.bio-portrait,.story-hero-cover"))el.classList.add("photo-motion");
      if(i%2)el.classList.add("motion-reverse");
    }
    el.style.setProperty("--motion-delay",Math.min((i%3)*42,84)+"ms");
    // Above-fold and restored-scroll elements remain immediately legible.
    if(el.getClientRects().length&&rect.top<window.innerHeight*.99)el.classList.add("motion-visible");
    else observer.observe(el);
  });
  // Keyboard navigation and anchor jumps must never leave a focused section visually masked.
  document.addEventListener("focusin",e=>{
    focusTarget=e.target.closest?.(".motion-target");
    if(focusTarget)makeVisible(focusTarget);
  });
  function revealAnchor(){
    let id;
    try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
    if(!id)return;
    const node=document.getElementById(id);
    if(!node)return;
    const parent=node.closest(".motion-target");
    if(parent)makeVisible(parent);
    qa(".motion-target",node).forEach(el=>{
      const r=el.getBoundingClientRect();
      if(r.top<window.innerHeight&&r.bottom>0)makeVisible(el);
    });
  }
  window.addEventListener("hashchange",revealAnchor);
  revealAnchor();
  reduce.addEventListener?.("change",e=>{
    if(e.matches){endIntro();targets.forEach(makeVisible);observer.disconnect();}
  });
})();
