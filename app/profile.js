(()=>{'use strict';
const tg=window.Telegram?.WebApp;
const user=tg?.initDataUnsafe?.user||{};
const OWNER_ID='8032990245';
const KEY='viax-mini-v3';
const $=s=>document.querySelector(s);
const main=$('main'),bottom=$('.bottom');
if(!main||!bottom||$('#profile'))return;
const page=document.createElement('section');
page.className='page';page.id='profile';
page.innerHTML='<div class="hero profile-hero"><div class="eyebrow">VIAX PLAYER CARD</div><div class="profile-head"><div class="profile-avatar" id="vpAvatar">V</div><div class="profile-name"><h1 id="vpName">Игрок VIAX</h1><p id="vpUsername">Профиль Telegram</p><span class="profile-status" id="vpStatus">FREE</span></div></div><p>Твой игровой профиль, достижения и статус в VIAX.</p></div><div class="section-title"><h2>Статистика</h2><span class="muted">Твой прогресс</span></div><div class="stats profile-stats"><div class="stat"><b id="vpPlayed">0</b><small>Сыграно игр</small></div><div class="stat"><b id="vpBest">0</b><small>Лучший результат</small></div><div class="stat"><b id="vpCoins">0</b><small>Монеты</small></div></div><div class="section-title"><h2>Достижения</h2><span class="muted" id="vpAchievementCount">0 открыто</span></div><div class="profile-achievements" id="vpAchievements"></div><div class="section-title"><h2>Быстрый переход</h2></div><div class="quick profile-links"><button type="button" data-profile-page="games">🎮<b>Игры</b><small>Продолжить играть</small></button><button type="button" data-profile-page="vip">♛<b>VIP-клуб</b><small>Посмотреть привилегии</small></button><button type="button" data-profile-page="community">💬<b>Общий чат</b><small>Общение с игроками</small></button></div><p class="muted profile-storage-note">Примечание: игровой прогресс и монеты пока хранятся на этом устройстве. Для переноса между устройствами потребуется серверное сохранение.</p>';
const vip=document.querySelector('#vip');main.insertBefore(page,vip||null);
const nav=document.createElement('button');nav.className='nav';nav.type='button';nav.dataset.page='profile';nav.innerHTML='<span>♙</span>Профиль';
const supportNav=$('#viaxSupportNav');bottom.insertBefore(nav,supportNav||null);
const style=document.createElement('style');
style.textContent=':root{--bg:#070b14;--line:#344967;--muted:#a9bdd3;--purple:#8e72d8;--cyan:#83dfff}body{background:radial-gradient(ellipse at 12% 8%,#183b5866,transparent 36%),radial-gradient(ellipse at 88% 26%,#49316b55,transparent 32%),linear-gradient(160deg,#050912,#0b1727 52%,#090a16)!important}body:before{background:#23658a!important;opacity:.24!important}body:after{background:#7047a8!important;opacity:.22!important}.top{background:#08111de8!important;border-bottom-color:#4a668544!important}.logo em{color:#9edfff!important}.wallet{background:linear-gradient(135deg,#142c43,#17142c)!important;border-color:#5c91b4!important}.hero{background:radial-gradient(circle at 85% 12%,#a7eaff22,transparent 28%),linear-gradient(125deg,#101d31,#1b3450 56%,#302044)!important;border-color:#5686a7!important}.hero:after{color:#a7eaff22!important}.primary{background:linear-gradient(105deg,#397eb2,#6d52b5)!important;box-shadow:0 6px 22px #4e9fce33!important}.secondary{background:#14263a!important;border-color:#41627f!important}.stat,.card,.game-card,.panel,.owner-card{background:linear-gradient(145deg,#142438,#0c1422)!important;border-color:#344d69!important}.quick button{background:linear-gradient(145deg,#172b40,#101726)!important;border-color:#385673!important}.tag{background:#203b54!important;color:#c7edff!important;border-color:#527d9d!important}.bottom{display:flex!important;justify-content:space-around!important;gap:2px!important;background:#07101def!important;border-top-color:#41607b88!important}.bottom .nav{flex:1 1 0!important;min-width:0!important;overflow:hidden!important;white-space:nowrap!important;text-overflow:ellipsis!important;font-size:7.5px!important;padding-left:1px!important;padding-right:1px!important}.bottom .nav.active{color:#bcecff!important;text-shadow:0 0 12px #74cfff77!important}.bottom .nav.active span{filter:drop-shadow(0 0 8px #74cfff)!important}.field,.chatbox textarea{border-color:#42617d!important}.bubble.bot{background:#14263b!important;border-color:#3e5b79!important}.bubble.user{background:linear-gradient(120deg,#315f89,#60458d)!important}#viaxSupport .support-card,#viaxOwnerSupport .support-card{background:linear-gradient(145deg,#142438,#0c1422)!important;border-color:#42627e!important}#viaxSupport input,#viaxSupport textarea,#viaxOwnerSupport textarea{background:#081321!important;border-color:#42627e!important}#viaxSupport button,#viaxOwnerSupport button{background:#17334b!important;border-color:#5c91b4!important}#viaxSupport .msg.mine{background:#284e70!important}.profile-hero{min-height:0!important}.profile-head{display:flex;align-items:center;gap:14px;margin:17px 0}.profile-avatar{width:76px;height:76px;flex:none;border-radius:50%;display:grid;place-items:center;overflow:hidden;background:linear-gradient(140deg,#397eaa,#7151a4);border:2px solid #a9e6ff;box-shadow:0 0 24px #69caff44;font-size:27px;font-weight:900;color:#fff}.profile-avatar img{width:100%;height:100%;object-fit:cover}.profile-name{min-width:0}.profile-name h1{font-size:23px!important;margin:0 0 4px!important;max-width:none!important;overflow-wrap:anywhere}.profile-name p{font-size:12px!important;color:#c4d9e8!important;max-width:none!important;margin:0 0 7px!important}.profile-status{display:inline-block;padding:4px 9px;border-radius:999px;background:#1c3c53;border:1px solid #6aa2c2;color:#c9efff;font-size:10px;font-weight:900;letter-spacing:.08em}.profile-achievements{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.profile-achievement{padding:12px;border:1px solid #38536d;border-radius:14px;background:linear-gradient(145deg,#142438,#0c1422);min-width:0}.profile-achievement b{display:block;font-size:13px;margin:4px 0}.profile-achievement small{display:block;color:#a9bdd3;font-size:10px;line-height:1.4}.profile-storage-note{line-height:1.55;padding:12px;border:1px solid #344d69;border-radius:12px;background:#0d1826;margin-top:16px}@media(max-width:390px){.profile-avatar{width:64px;height:64px}.profile-name h1{font-size:20px!important}.bottom .nav{font-size:7px!important}.bottom .nav span{font-size:17px}}';
document.head.append(style);
function readState(){try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch{return {}}}
function render(){
 const state=readState();
 const fullName=[user.first_name,user.last_name].filter(Boolean).join(' ').trim()||'Игрок VIAX';
 $('#vpName').textContent=fullName;
 $('#vpUsername').textContent=user.username?'@'+user.username:'Профиль Telegram';
 const avatar=$('#vpAvatar');
 if(user.photo_url&&/^https?:\/\//i.test(user.photo_url)){
  const img=document.createElement('img');img.src=user.photo_url;img.alt='Аватар Telegram';img.referrerPolicy='no-referrer';avatar.replaceChildren(img);
 }else avatar.textContent=(fullName.match(/[A-Za-zА-Яа-яЁё0-9]/)||['V'])[0].toUpperCase();
 const isOwner=String(user.id||'')===OWNER_ID;
 const vip=!!state.vipPermanent||Number(state.vipUntil||0)>Date.now();
 $('#vpStatus').textContent=isOwner?'OWNER':vip?'VIP':'FREE';
 $('#vpPlayed').textContent=String(Math.max(0,Number(state.played)||0));
 $('#vpBest').textContent=String(Math.max(0,Number(state.best)||0));
 $('#vpCoins').textContent=state.ownerUnlimited?'∞':String(Math.max(0,Number(state.coins)||0));
 const records=state.records&&typeof state.records==='object'?Object.values(state.records):[];
 const completed=records.filter(v=>Number(v)>0).length;
 const achievements=[['❄','Первый шаг','Открой Mini App VIAX',!!user.id],['🎮','Игрок','Заверши первую игру',Number(state.played)>0],['🏆','Рекордсмен','Установи результат выше нуля',Number(state.best)>0||completed>0],['♛','VIP-клуб','Получи VIP-статус',vip||isOwner],['🪙','Первая награда','Собери первые 100 монет',Number(state.coins)>=100||!!state.ownerUnlimited],['✨','Коллекционер','Открой рекорды в трёх играх',completed>=3]];
 const list=$('#vpAchievements');list.replaceChildren();let count=0;
 achievements.forEach(([icon,title,desc,done])=>{if(done)count++;const item=document.createElement('div');item.className='profile-achievement';const mark=document.createElement('span');mark.textContent=icon;const name=document.createElement('b');name.textContent=title;const detail=document.createElement('small');detail.textContent=done?desc:'Пока не открыто';item.append(mark,name,detail);item.style.opacity=done?'1':'.58';list.append(item)});
 $('#vpAchievementCount').textContent=count+' / '+achievements.length+' открыто';
}
function activate(id){document.querySelectorAll('.page').forEach(p=>p.classList.toggle('active',p.id===id));document.querySelectorAll('.bottom .nav').forEach(n=>n.classList.toggle('active',n.dataset.page===id));if(id==='profile')render()}
nav.addEventListener('click',()=>{if($('#play')?.classList.contains('active'))$('#back')?.click();activate('profile')});
page.addEventListener('click',e=>{const button=e.target.closest('[data-profile-page]');if(!button)return;const target=bottom.querySelector('.nav[data-page="'+button.dataset.profilePage+'"]');if(target)target.click()});
window.addEventListener('storage',render);
const CHAT_API='https://viax-ai-mini-api.onrender.com/community/messages';
async function refreshCommunity(){
 const box=$('#communityMessages'),count=$('#communityCount'),status=$('#communityStatus');
 if(!box||!count||!document.querySelector('#community.active')||document.visibilityState==='hidden')return;
 const initData=tg?.initData||'';
 if(!initData)return;
 try{
  const response=await fetch(CHAT_API,{headers:{'X-Telegram-Init-Data':initData},cache:'no-store'});
  if(!response.ok)throw new Error('Чат временно недоступен');
  const data=await response.json(),messages=Array.isArray(data.messages)?data.messages:[];
  box.replaceChildren();
  messages.forEach(message=>{
   const bubble=document.createElement('div');
   bubble.className='bubble '+(String(message.user_id)===String(user.id||'')?'user':'bot');
   const name=document.createElement('b');name.textContent=(message.name||'Игрок')+' · ';
   const text=document.createElement('span');text.textContent=message.message||'';
   bubble.append(name,text);box.append(bubble);
  });
  if(!messages.length){const empty=document.createElement('div');empty.className='bubble bot';empty.textContent='Пока тихо. Напиши первым!';box.append(empty)}
  count.textContent=messages.length+' сообщений';
  box.scrollTop=box.scrollHeight;
 }catch(error){if(status)status.textContent=error.message+' — попробуй обновить чат позже.'}
}
const chatTimer=setInterval(refreshCommunity,6000);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')refreshCommunity()});
window.addEventListener('pagehide',()=>clearInterval(chatTimer));
})();