const $=s=>document.querySelector(s),q=$("#q"),hits=$("#hits");
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
$("#menu").onclick=e=>e.target.setAttribute("aria-expanded",document.body.classList.toggle("open"));
q.oninput=()=>{const w=q.value.toLowerCase().split(/\s+/).filter(Boolean);hits.hidden=!w.length;
 const r=INDEX.filter(p=>w.every(x=>(p.t+" "+p.x).toLowerCase().includes(x)))
  .sort((a,b)=>b.t.toLowerCase().includes(w[0])-a.t.toLowerCase().includes(w[0])).slice(0,8);
 hits.innerHTML=r.map(p=>{const i=Math.max(0,p.x.toLowerCase().indexOf(w[0])-40);
  return `<li><a href="${p.u}">${esc(p.t)}<span>${esc(p.x.slice(i,i+110))}</span></a></li>`}).join("")||"<li>No matches. Try a shorter word.</li>"};
onkeydown=e=>{if(e.key==="Escape")hits.hidden=true};
const screen=$(".screen");
if(screen){let at=0;
 const mark=()=>screen.querySelectorAll(".view").forEach(v=>[...v.children].forEach((li,i)=>li.classList.toggle("sel",i===at)));
 const show=os=>{screen.dataset.os=os;at=0;mark();
  $("#os").textContent=os==="linux"?"Linux game system":"Android";
  $("#desc").textContent=os==="linux"?"Hold Fn + Start to go back to Android.":"Apps and emulators, built for buttons.";
  document.querySelectorAll(".seg button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.os===os))};
 document.querySelectorAll(".seg button").forEach(b=>b.onclick=()=>show(b.dataset.os));
 $("#start").onclick=()=>show(screen.dataset.os==="linux"?"android":"linux");
 document.querySelectorAll("[data-move]").forEach(b=>b.onclick=()=>{let m=+b.dataset.move;
  if(screen.dataset.os==="linux")m=Math.sign(m);at=(at+m+6)%6;mark()});
 mark()}
