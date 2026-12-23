const $=s=>document.querySelector(s),q=$("#q"),hits=$("#hits");
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
$("#menu").onclick=e=>e.target.setAttribute("aria-expanded",document.body.classList.toggle("open"));
q.oninput=()=>{const w=q.value.toLowerCase().split(/\s+/).filter(Boolean);hits.hidden=!w.length;
 const r=INDEX.filter(p=>w.every(x=>(p.t+" "+p.x).toLowerCase().includes(x)))
  .sort((a,b)=>b.t.toLowerCase().includes(w[0])-a.t.toLowerCase().includes(w[0])).slice(0,8);
 hits.innerHTML=r.map(p=>{const i=Math.max(0,p.x.toLowerCase().indexOf(w[0])-40);
  return `<li><a href="${p.u}">${esc(p.t)}<span>${esc(p.x.slice(i,i+110))}</span></a></li>`}).join("")||"<li>No matches. Try a shorter word.</li>"};
onkeydown=e=>{if(e.key==="Escape")hits.hidden=true};
document.querySelectorAll("[data-s]").forEach(b=>b.onclick=()=>{const n=+b.dataset.s;
 $("#sys").textContent=["Android","Linux game system"][n];
 $("#desc").textContent=["Apps, emulators and the Yasaburō launcher.","dArkOS and others, with EmulationStation and PortMaster."][n];
 document.querySelectorAll("[data-s]").forEach(x=>x.setAttribute("aria-pressed",x===b))});
