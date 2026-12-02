const screens = {
 login:{img:'p13_0.png',size:[519,632],title:'Вход в систему',fields:[['Email',6,39,88,8,'attendee@event.ru','email'],['Пароль',6,55,88,8,'password','password']],buttons:[['Войти как рядовой пользователь',6.2,77.7,58.4,7.6,'catalog'],['Войти как администратор',6.2,87,48,7.6,'moderation'],['Ошибка входа',56.1,87,29.9,7.6,'!Ошибка входа']]},
 catalog:{img:'p13_1.png',size:[1920,800],title:'Каталог',fields:[['Поиск',22.7,32.8,37,6,'','search'],['Формат',60,32.8,12,6,'Все форматы',['Все форматы','ONLINE','OFFLINE','HYBRID']]],buttons:[['Панель организатора',67,2,11,6,'organizer'],['Личный кабинет',79,2,9,6,'account'],['Выход',88.4,2,9.6,6,'login'],['Найти',72.7,32.8,4.6,6,'catalog'],['Выбрать мероприятие',22.7,81.4,11.4,6,'event'],['Выбрать мероприятие',42.3,80.1,11.4,6,'event']]},
 event:{img:'p14_0.png',size:[1920,647],title:'Карточка события',buttons:[['Назад в каталог',80,2,8,7,'catalog'],['Личный кабинет',89,2,9,7,'account'],['Купить билет',22.7,77.7,7.6,7.4,'tickets'],['Назад в каталог',31,77.7,8.5,7.4,'catalog']]},
 tickets:{img:'p14_1.png',size:[766,538],title:'Выбор категории и количества мест',fields:[['Категория билета',4.8,40.8,89,9,'Standard Pass — 3 500 $ (Доступно мест: 42 из 100)',['Standard Pass — 3 500 $ (Доступно мест: 42 из 100)']],['Количество билетов',4.8,59.2,89,9,'1','number']],buttons:[['Продолжить',4.8,72.3,55.2,8.9,'registration'],['Отмена / Квота исчерпана',4.8,83.5,34.1,8.9,'event']]},
 registration:{img:'p15_0.png',size:[755,696],title:'Персональные данные участника',fields:[['ФИО участника',5,40,90,7,'Иванов Иван Иванович','text'],['Email',5,54,90,7,'ivanov@example.com','email'],['Организация / Должность',5,68.5,90,7,'Системный аналитик','text']],buttons:[['Анкета заполнена — переход к оплате',5,78.7,45.8,6.9,'payment'],['Истек таймер 15 мин',5,87.2,51.1,6.9,'tickets']]},
 payment:{img:'p15_1.png',size:[647,656],title:'Оплата заказа #1042',fields:[['Номер банковской карты (макет)',5.9,49,88,7.5,'4276 **** **** 9012','text'],['Срок действия',5.9,64,43,7.5,'12/28','text'],['CVC',51,64,43,7.5,'***','password']],buttons:[['Оплата успешна',5.9,77.9,50.2,7.3,'account'],['Ошибка оплаты / Таймаут',5.9,87,66,7.3,'tickets']]},
 account:{img:'p16_0.png',size:[1920,544],title:'Мои заказы и электронные билеты',buttons:[['Возврат в каталог',78,3.3,9,8.8,'catalog'],['Выход',88.4,3.3,9.6,8.8,'login'],['Скачать билет',67.7,67.8,8,8.3,'download'],['Возврат в каталог',22.7,83,9,8.3,'catalog']]},
 organizer:{img:'p16_1.png',size:[1137,457],title:'Список моих мероприятий',buttons:[['Создать новое событие',74.8,20.1,21.4,10.5,'editor'],['Редактировать',76,55,14,11,'editor'],['Редактировать черновик',76,73,19,16,'editor']]},
 editor:{img:'p16_2.png',size:[857,757],title:'Форма создания и редактирования мероприятия',fields:[['Название мероприятия',4,23,92,7,'Зимний митап по системному анализу','text'],['Формат',4,36,30,7,'OFFLINE',['OFFLINE','ONLINE','HYBRID']],['Локация',36,36,60,7,'Москва, ул. Тверская, 12, Конференц-зал','text'],['Описание и программа',4,51,92,14,'Разбор практических кейсов BPMN, ER и UML моделирования.','textarea'],['Название тарифа',4,76,43,7,'Standard','text'],['Цена',49,76,22,7,'1500','number'],['Квота мест',73,76,23,7,'50','number']],buttons:[['Сохранить как черновик',4,87.2,36,6.3,'organizer'],['Отправить на модерацию',40.5,87.2,52.4,6.3,'organizer']]},
 moderation:{img:'p17_0.png',size:[1920,501],title:'Панель модерации карточек событий',buttons:[['Переход к финансовым отчетам',72.3,3.6,15.5,9.6,'finance'],['Выход',88.4,3.6,9.6,9.6,'login'],['Утвердить',62.9,73.7,6.4,9,'!Событие утверждено (демо)'],['Отклонить',69.5,73.7,6.5,9,'!Событие отклонено (демо)']]},
 finance:{img:'p17_1.png',size:[1919,809],title:'Экран финансового контроля и сводных отчетов',buttons:[['Переход к очереди модерации',73,2.2,14,5.9,'moderation'],['Выход',88.5,2.2,9.6,5.9,'login'],['Сформировать сводный отчет',22.7,86.9,14.6,5.9,'!Сводный отчет (демо)'],['Переход к очереди модерации',38.5,86.9,14.5,5.9,'moderation']]}
};
const main=document.getElementById('screen');
let token=sessionStorage.getItem('event-token')||'', state=null, selected=null, editId=null, cart=null, clock=null, current='login', busy=false;
const $=label=>main.querySelector(`[aria-label="${label}"]`);
const value=label=>$(label).value;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const date=v=>new Date(v).toLocaleDateString('ru-RU');
const money=v=>Number(v).toLocaleString('ru-RU')+' $';
async function api(action,data={}){const r=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','Authorization':token},body:JSON.stringify(data)});const j=await r.json();if(!r.ok)throw Error(j.error||'Ошибка запроса');return j;}
async function refresh(){state=await api('state');if(selected)selected=state.events.find(e=>e.id===selected.id)||selected;}
function place(el,x,y,w,h){Object.assign(el.style,{left:x+'%',top:y+'%',width:w+'%',height:h+'%'});return el;}
function overlay(x,y,w,h,html,cls=''){const el=document.createElement('div');el.className='dynamic '+cls;el.innerHTML=html;main.append(place(el,x,y,w,h));return el;}
function actionButton(parent,label,fn,cls=''){const b=document.createElement('button');b.textContent=label;b.className='real '+cls;b.onclick=()=>run(fn);parent.append(b);return b;}
function run(fn){if(busy)return;busy=true;Promise.resolve().then(fn).catch(e=>alert(e.message)).finally(()=>busy=false);}
function download(name,text){const url=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function setField(label,v){const el=$(label);if(el){el.value=v;el.classList.add('changed');}}
function go(name){if(location.hash!=='#'+name)history.replaceState(null,'','#'+name);show(name);}
async function leave(){if(cart?.status==='RESERVED'){try{await api('expire',{cart:cart.id});}catch{}}await api('logout');token='';sessionStorage.removeItem('event-token');state=null;cart=null;selected=null;go('login');}
function chosenCart(){if(!cart||cart.status!=='RESERVED')throw Error('Нет активной брони');return cart.id;}
async function click(name,target,index){
 if(name==='login'){
  if(target.startsWith('!')){alert('Неверные учетные данные');return;}
  const r=await api('login',{email:value('Email'),password:value('Пароль'),role:target==='moderation'?'ADMIN':'USER'});token=r.token;sessionStorage.setItem('event-token',token);await refresh();go(target);return;
 }
 if(target==='login'){await leave();return;}
 if(name==='catalog'&&target==='catalog'){renderCatalog();return;}
 if(name==='tickets'&&target==='registration'){cart=await api('book',{category:Number(value('Категория билета')),count:Number(value('Количество билетов'))});await refresh();go('registration');return;}
 if(name==='registration'&&target==='payment'){cart=await api('register',{cart:chosenCart(),name:value('ФИО участника'),email:value('Email'),organization:value('Организация / Должность')});cart.registered=true;go('payment');return;}
 if(name==='payment'&&target==='account'){cart=await api('pay',{cart:chosenCart()});await refresh();go('account');return;}
 if((name==='registration'||name==='payment')&&target==='tickets'){try{cart=await api(name==='payment'?'fail':'expire',{cart:chosenCart()});}finally{await refresh();go('tickets');}return;}
 if(name==='editor'&&target==='organizer'){await api('save',{id:editId,title:value('Название мероприятия'),format:value('Формат'),location:value('Локация'),description:value('Описание и программа'),category:value('Название тарифа'),price:value('Цена'),quota:value('Квота мест'),start:document.getElementById('start').value,end:document.getElementById('end').value,submit:index===1});await refresh();go('organizer');return;}
 if(name==='organizer'&&target==='editor'){editId=null;go('editor');return;}
 if(name==='finance'&&target.startsWith('!')){const r=await api('report');download('report-'+r.id+'.txt',`Сводный отчет\nПериод: ${r.period}\nОборот: ${r.total} $\nНарушения: ${r.violations||'нет'}\nДата: ${r.created}`);return;}
 go(target);
}
function renderCatalog(){main.querySelector('.catalog-list')?.remove();const q=value('Поиск').toLowerCase().trim(),fmt=value('Формат');const list=overlay(21,44,58,50,'','catalog-list');const events=state.events.filter(e=>(fmt==='Все форматы'||e.format===fmt)&&[e.title,e.location,e.description].join(' ').toLowerCase().includes(q));for(const e of events){const el=document.createElement('article');el.innerHTML=`<small class="tag">${esc(e.format)} • ${esc(e.location.split(',')[0])}</small><h3>${esc(e.title)}</h3><p class="muted">${date(e.start)} • ${esc(e.location)}</p><p>${esc(e.description)}</p>`;actionButton(el,'Выбрать мероприятие',()=>{selected=e;go('event');});list.append(el);}if(!events.length)list.textContent='Мероприятия не найдены';}
function table(headers,rows){return `<table><thead><tr>${headers.map(h=>`<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(v=>`<td>${esc(v)}</td>`).join('')+'<td></td></tr>').join('')}</tbody></table>`;}
function show(name){
 clearInterval(clock);clock=null;
 if(!screens[name])name='login';
 if(!state&&name!=='login')name='login';
 if(state){const admin=state.user.role==='ADMIN';if(name==='login')name=admin?'moderation':'catalog';if(admin&&!['moderation','finance'].includes(name))name='moderation';if(!admin&&['moderation','finance'].includes(name))name='catalog';if(['event','tickets','registration','payment'].includes(name)&&!selected)name='catalog';if(['registration','payment'].includes(name)&&cart?.status!=='RESERVED')name=selected?'tickets':'catalog';if(name==='payment'&&!cart?.registered)name='registration';}
 current=name;history.replaceState(null,'','#'+name);const s=screens[name];document.title=s.title+' — EventPlatform';main.replaceChildren();main.style.setProperty('--w',s.size[0]+'px');main.style.setProperty('--ratio',s.size.join('/'));main.style.setProperty('--field-size',s.size[0]>1000?'0.9cqw':'2.2cqw');
 const picture=document.createElement('img');picture.src=s.img;picture.alt=s.title;main.append(picture);
 for(const [label,x,y,w,h,v,type] of s.fields||[]){
  const el=document.createElement(Array.isArray(type)?'select':type==='textarea'?'textarea':'input');el.className='field';el.setAttribute('aria-label',label);el.title=label;
  if(Array.isArray(type)){for(const o of type)el.add(new Option(o,o));}else if(type!=='textarea')el.type=type;
  el.value=v;el.autocomplete='off';el.addEventListener('input',()=>el.classList.add('changed'));main.append(place(el,x,y,w,h));
 }
 (s.buttons||[]).forEach(([label,x,y,w,h,target],index)=>{
  if(name==='event'&&index>=2||name==='catalog'&&target==='event'||name==='account'&&target==='download'||name==='organizer'&&index>0||name==='moderation'&&target.startsWith('!'))return;
  const el=document.createElement('button');el.className='control';el.textContent=label;el.title=label;el.setAttribute('aria-label',label);el.onclick=()=>run(()=>click(name,target,index));main.append(place(el,x,y,w,h));
 });
 if(name==='login'){
  const aux=overlay(6,101,88,10,'<small>Демо: attendee@event.ru / organizer@event.ru / admin@event.ru, пароль password</small>','aux');actionButton(aux,'Регистрация',async()=>{const email=prompt('Email');if(!email)return;const name=prompt('ФИО');if(!name)return;const pw=prompt('Пароль (не менее 6 символов)');if(!pw)return;const r=await api('signup',{email,name,password:pw});token=r.token;sessionStorage.setItem('event-token',token);await refresh();go('catalog');});
 }
 if(name==='catalog'){renderCatalog();$('Поиск').onkeydown=e=>{if(e.key==='Enter')renderCatalog();};$('Формат').onchange=()=>{$('Формат').classList.add('changed');renderCatalog();};}
 if(name==='event'){
  const p=overlay(22.3,31,55.7,56, `<h2>${esc(selected.title)}</h2><p class="muted">Формат: ${esc(selected.format)} • ${esc(selected.location)} • ${date(selected.start)}</p><h3>О мероприятии и программе</h3><p>${esc(selected.description)}</p>${selected.title.startsWith('Конференция HighLoad')?'<ul><li>10:00 — Открытие и регистрация участников</li><li>11:00 — Секция 1: Проектирование высоконагруженных систем и UML-моделирование</li><li>14:00 — Секция 2: Асинхронная обработка транзакций и очередей</li></ul>':''}`,'panel');actionButton(p,'Купить билет',()=>go('tickets'));actionButton(p,'Назад в каталог',()=>go('catalog'),'secondary');
 }
 if(name==='tickets'){
  overlay(4.8,24,90,9,`<span class="muted">Мероприятие: ${esc(selected.title)}</span>`,'panel');const sel=$('Категория билета');sel.replaceChildren();for(const c of selected.categories)sel.add(new Option(`${c.name} — ${money(c.price)} (Доступно мест: ${c.available} из ${c.total})`,c.id));sel.classList.add('changed');$('Количество билетов').min=1;
 }
 if(name==='registration'||name==='payment'){
  const timer=overlay(71,3,25,10,'','timer');let until=Date.now()+cart.seconds*1000;
  const tick=()=>{const left=Math.max(0,Math.ceil((until-Date.now())/1000));timer.textContent='Осталось времени: '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0');if(!left&&!busy){clearInterval(clock);clock=null;run(async()=>{try{await api('expire',{cart:cart.id});}catch{}await refresh();cart=null;go('tickets');alert('Время бронирования истекло');});}};clock=setInterval(tick,1000);tick();
  if(name==='registration'){setField('ФИО участника',state.user.name);setField('Email',state.user.email);setField('Организация / Должность','');}
  else{overlay(5.9,29,88,14,`<h2>Оплата заказа #${cart.id}</h2><p>К оплате: ${money(cart.total)} (${cart.tickets.length}× ${esc(cart.tickets[0].category)})</p>`,'panel');for(const l of ['Номер банковской карты (макет)','Срок действия','CVC'])$(l).readOnly=true;}
 }
 if(name==='account'){
  const p=overlay(22,46,56,46,`<p class="muted">Пользователь: ${esc(state.user.name)}</p>`,'panel');const items=state.carts.flatMap(c=>c.tickets.map(t=>({c,t})));p.insertAdjacentHTML('beforeend',table(['Код билета','Мероприятие','Категория','Статус заказа','Действие'],items.map(({c,t})=>[t.code?'#'+t.code.slice(0,12):'—',t.event,t.category,t.revoked?'Аннулирован':c.status])));p.querySelectorAll('tbody tr').forEach((tr,i)=>{const {c,t}=items[i];if(c.status==='PAID'&&!t.revoked)actionButton(tr.lastChild,'Скачать билет',()=>download('ticket-'+t.id+'.txt',`Электронный билет\n${t.event}\n${t.category}\nКод: ${t.code}\nЗаказ #${c.id}`));});if(!items.length)p.insertAdjacentHTML('beforeend','<p>Заказов пока нет</p>');actionButton(p,'Возврат в каталог',()=>go('catalog'),'secondary');
 }
 if(name==='organizer'){
  const p=overlay(3,34,94,63,table(['ID','Название мероприятия','Дата','Статус жизненного цикла','Продано билетов','Управление'],state.own.map(e=>[e.id,e.title,date(e.start),e.status+(e.note?' — '+e.note:''),`${e.sold} / ${e.categories.reduce((s,c)=>s+c.total,0)}`])),'panel');p.querySelectorAll('tbody tr').forEach((tr,i)=>{const e=state.own[i];if(!['CANCELLED','COMPLETED'].includes(e.status)){actionButton(tr.lastChild,'Редактировать',()=>{editId=e.id;go('editor');},'secondary');actionButton(tr.lastChild,'Отменить',async()=>{const reason=prompt('Причина отмены');if(reason){await api('cancel',{id:e.id,reason});await refresh();go('organizer');}},'danger');}});actionButton(p,'Назад в каталог',()=>go('catalog'),'secondary');
 }
 if(name==='editor'){
  const e=state.own.find(e=>e.id===editId);const c=e?.categories[0];for(const [l,v] of Object.entries({'Название мероприятия':e?.title||'','Формат':e?.format||'OFFLINE','Локация':e?.location||'','Описание и программа':e?.description||'','Название тарифа':c?.name||'Standard','Цена':c?.price||'1500','Квота мест':c?.total||'50'}))setField(l,v);
  const aux=overlay(4,101,92,16,`<label>Начало <input id="start" type="datetime-local" value="${esc(e?.start.slice(0,16)||'2026-12-10T10:00')}"></label> <label>Окончание <input id="end" type="datetime-local" value="${esc(e?.end.slice(0,16)||'2026-12-10T18:00')}"></label>`,'aux');actionButton(aux,'Назад',()=>go('organizer'),'secondary');
 }
 if(name==='moderation'){
  const p=overlay(22,57,56,38,table(['ID','Событие','Статус','Решение модератора'],state.pending.map(e=>[e.id,e.title,e.status])),'panel');p.querySelectorAll('tbody tr').forEach((tr,i)=>{const e=state.pending[i];for(const decision of [true,false])actionButton(tr.lastChild,decision?'Утвердить':'Отклонить',async()=>{const reason=decision?'':prompt('Замечания к мероприятию');if(!decision&&!reason)return;await api('moderate',{id:e.id,decision,reason});await refresh();go('moderation');},decision?'success':'danger');});if(!state.pending.length)p.insertAdjacentHTML('beforeend','<p>Нет заявок на модерации</p>');const extra=overlay(22,97,56,12,'','aux');actionButton(extra,'Отменить мероприятие',async()=>{const listing=state.allEvents.map(e=>`${e.id}: ${e.title}`).join('\n');const id=prompt('Введите ID мероприятия:\n'+listing);if(!id)return;const reason=prompt('Причина отмены');if(reason){await api('cancel',{id,reason});await refresh();go('moderation');}},'secondary');actionButton(extra,'Снять участника (ID билета)',async()=>{const id=prompt('ID билета');const reason=id&&prompt('Причина');if(reason){await api('revoke',{id,reason});alert('Билет аннулирован');}},'secondary');
 }
 if(name==='finance'){
  const success=state.transactions.filter(t=>t.status==='SUCCESS');overlay(22.7,34,17,18,`<b>Оборот платформы за период</b><h3 class="green">${money(success.reduce((a,t)=>a+Number(t.amount),0))}</h3>`,'panel');overlay(41,34,17,18,`<b>Успешных транзакций</b><h3>${success.length}</h3>`,'panel');const p=overlay(22.7,63,54,23,table(['ID транзакции','Сумма','Статус','Дата',''],state.transactions.map(t=>[t.id,money(t.amount),t.status,t.date.slice(0,16)])),'panel');if(!state.transactions.length)p.insertAdjacentHTML('beforeend','<p>Транзакций пока нет</p>');
 }
}
window.addEventListener('hashchange',()=>show(location.hash.slice(1)));
(async()=>{if(token){try{await refresh();}catch{token='';sessionStorage.removeItem('event-token');}}go(state?(state.user.role==='ADMIN'?'moderation':'catalog'):'login');})();
