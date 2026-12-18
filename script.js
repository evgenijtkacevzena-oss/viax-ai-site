const orb=document.getElementById('dragOrb');
const target=document.getElementById('dropTarget');
const hint=document.getElementById('gameHint');
const toast=document.getElementById('toast');
let drag=null;
function notify(message){toast.textContent=message;toast.classList.add('show');clearTimeout(notify.timer);notify.timer=setTimeout(()=>toast.classList.remove('show'),2400)}
orb.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,left:orb.offsetLeft,top:orb.offsetTop};orb.setPointerCapture(e.pointerId)});
orb.addEventListener('pointermove',e=>{if(!drag)return;const board=orb.parentElement.getBoundingClientRect();const x=Math.max(0,Math.min(board.width-orb.offsetWidth,drag.left+e.clientX-drag.x));const y=Math.max(0,Math.min(board.height-orb.offsetHeight,drag.top+e.clientY-drag.y));orb.style.left=x+'px';orb.style.top=y+'px';const a=target.getBoundingClientRect();const hit=e.clientX>a.left&&e.clientX<a.right&&e.clientY>a.top&&e.clientY<a.bottom;target.classList.toggle('over',hit)});
function stopDrag(e){if(!drag)return;drag=null;const a=target.getBoundingClientRect();const hit=e.clientX>a.left&&e.clientX<a.right&&e.clientY>a.top&&e.clientY<a.bottom;target.classList.remove('over');if(hit){hint.textContent='Портал открыт! Переходим в VIAX ✦';notify('Портал открыт — добро пожаловать!');setTimeout(()=>window.open('https://t.me/ViaxSmartBot','_blank','noopener'),450)}else{hint.textContent='Почти! Попробуй попасть прямо в портал.'}}
orb.addEventListener('pointerup',stopDrag);orb.addEventListener('pointercancel',()=>{drag=null;target.classList.remove('over')});
const symbols=['✦ Твоя искра — смелость!','♛ Символ дня — корона. Действуй уверенно!','☾ Сегодня время новых идей.','✧ Пусть день будет ярким!','★ Твой символ — удача!'];
document.getElementById('luckButton').addEventListener('click',()=>{const text=symbols[Math.floor(Math.random()*symbols.length)];document.getElementById('luckText').textContent=text;notify('Твоя искра найдена ✨')});