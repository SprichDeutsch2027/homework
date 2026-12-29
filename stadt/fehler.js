// Ошибку объясняет сам житель: короткая фраза голосом (вид ошибки) + правило целым предложением на языке ученика + что именно поменять. Подписи под вариантами больше нет.
const ESC=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CY=/[а-яіїєґё]/i,LAT=/[a-zäöüß]/i,norm=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
// что заменить: [‘=’|‘-’|‘+’, слово]
export function diff(a,b){const x=a.split(/\s+/),y=b.split(/\s+/),n=x.length,m=y.length,L=Array.from({length:n+1},()=>Array(m+1).fill(0));for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)L[i][j]=norm(x[i])===norm(y[j])?L[i+1][j+1]+1:Math.max(L[i+1][j],L[i][j+1]);const o=[];let i=0,j=0;while(i<n||j<m){if(i<n&&j<m&&norm(x[i])===norm(y[j])){o.push(['=',y[j]]);i++;j++}else if(i<n&&(j>=m||L[i+1][j]>=L[i][j+1]))o.push(['-',x[i++]]);else o.push(['+',y[j++]])}return{o,q:L[0][0]*2/(n+m)}}
const GES={der:['чоловічий рід','мужской род'],die:['жіночий рід','женский род'],das:['середній рід','средний род']};
/* вид ошибки → [вид реплики, объяснение, показывать ли верную форму] */
export function deuten(tl,ui,f,r,h){const u=ui==='ru'?1:0,T=(a,b)=>u?b:a,q=s=>`„${s}“`;h=String(h||'').replace(/·/g,'|').trim();const d=diff(f,r),nah=d.q>=.55,lc=h.toLowerCase();let m;const fin=s=>/[.!?…]$/.test(s)?s:s+'.',gr=s=>CY.test(s[0]||'')?s[0].toUpperCase()+s.slice(1):s,neu=d.o.filter(x=>x[0]==='+').map(x=>norm(x[1])),alt=d.o.filter(x=>x[0]==='-').map(x=>norm(x[1])),lage=nah&&neu.length&&[...neu].sort().join()===[...alt].sort().join();
  if((m=/^(где|де)\s*\?\s*→\s*(.+)/i.exec(h)))return[tl==='de'?'wo':'prae',tl==='de'?T(`Питання «де?» — тут потрібен Dativ: ${q(m[2])}.`,`Вопрос «где?» — здесь нужен Dativ: ${q(m[2])}.`):T(`Питання «де?» — кажемо ${q(m[2])}.`,`Вопрос «где?» — говорим ${q(m[2])}.`),1];
  if(/артикл/i.test(h))return['art',gr(fin(h)),1];
  if((m=/^(куда|куди)\s*\?\s*→\s*(.+)/i.exec(h)))return[tl==='de'?(/^(zu|zum|zur|nach)\b/.test(m[2])?'prae':'wohin'):'prae',tl==='de'&&!/^(zu|zum|zur|nach)\b/.test(m[2])?T(`Питання «куди?» — тут потрібен Akkusativ: ${q(m[2])}.`,`Вопрос «куда?» — здесь нужен Akkusativ: ${q(m[2])}.`):T(`Питання «куди?» — кажемо ${q(m[2])}.`,`Вопрос «куда?» — говорим ${q(m[2])}.`),1];
  if((m=/^кому\s*\?\s*→\s*(.+)/i.exec(h)))return['wem',T(`Питання «кому?» — тут ${q(m[1])}.`,`Вопрос «кому?» — здесь ${q(m[1])}.`),1];
  if((m=/^(кого|кого\/что|кого\/що)\s*\??\s*(?:→|:)\s*(.+)/i.exec(h)))return['wen',T(`Питання «кого? що?» — тут ${q(m[2])}.`,`Вопрос «кого? что?» — здесь ${q(m[2])}.`),1];
  if((m=/^(.+?)\s*\+\s*(Dativ|Akkusativ|Genitiv)[^:→]*(?:(?::|→)\s*(.+))?$/i.exec(h)))return[/^D/i.test(m[2])?'dat':/^A/i.test(m[2])?'akk':'form',T(`Після ${q(m[1])} завжди ${m[2]}${m[3]?`: ${q(m[3])}`:''}.`,`После ${q(m[1])} всегда ${m[2]}${m[3]?`: ${q(m[3])}`:''}.`),1];
  if((m=/^(.+?)\s*\+\s*(?:кого|что|що)[^:]*(?::\s*(.+))?$/i.exec(h)))return['wen',T(`${gr(m[1])} — «кого? що?»${m[2]?`: ${q(m[2])}`:''}.`,`${gr(m[1])} — «кого? что?»${m[2]?`: ${q(m[2])}`:''}.`),1];
  if(tl==='de'&&(m=/^(der|die|das) ([^→]+?)\s*→\s*(.+)$/.exec(h)))return['art',T(`${q(m[2])} — ${GES[m[1]][0]} (${m[1]}), тому тут ${q(m[3])}.`,`${q(m[2])} — ${GES[m[1]][1]} (${m[1]}), поэтому здесь ${q(m[3])}.`),1];
  if(tl==='de'&&(m=/^(der|die|das) ([A-ZÄÖÜ][\wäöüß-]+)$/.exec(h)))return['art',T(`${q(m[2])} — ${GES[m[1]][0]}: ${q(h)}.`,`${q(m[2])} — ${GES[m[1]][1]}: ${q(h)}.`),1];
  if((m=/^(will|can|could|should|must|did|let's|soll|muss|kann|können|will|möchte)\s*\+\s*([\w' äöüß-]+)$/i.exec(h)))return['inf',T(`Після ${q(m[1])} дієслово стоїть у простій формі: ${q(m[2])}.`,`После ${q(m[1])} глагол стоит в простой форме: ${q(m[2])}.`),1];
  if((m=/^(will|let's push|let's|could[^,]*|did)[^а-яіїєґ]*без\s+(\w+)/i.exec(h))&&LAT.test(m[2]))return['ohne',T(`Тут ${q(m[2])} зайве.`,`Здесь ${q(m[2])} лишнее.`),1];
  if((m=/^(.+?)[ ,(]+без\s+[«„"]?([a-zäöüß' ]+)[»“"]?\)?$/i.exec(h)))return['ohne',T(`Тут ${q(m[2].trim())} зайве${LAT.test(m[1])&&!CY.test(m[1])&&!/[—+]/.test(m[1])?`: ${q(m[1].trim())}`:''}.`,`Здесь ${q(m[2].trim())} лишнее${LAT.test(m[1])&&!CY.test(m[1])&&!/[—+]/.test(m[1])?`: ${q(m[1].trim())}`:''}.`),1];
  if(/(придат|в кінці|наприкінці|в конце|в кінець|в конец)/i.test(lc))return[/→|…|an — |trenn/.test(h)&&!/після|после|придат/i.test(lc)?'trenn':'ende',gr(fin(h)),1];
  if(/(друг(ому|ий) місц|втором мест|дієслово друге|глагол второй)/i.test(lc))return['zwei',gr(fin(h)),1];
  if(/^(питання|вопрос|непряме питання|косвенный вопрос)\s*:/i.test(h))return['frage',gr(fin(h)),1];
  if((m=/^([\wäöüß' ]+?)\s*→\s*([\wäöüß]+ (?:…|\.\.\.) ?[\wäöüß …]+)$/i.exec(h))&&tl==='de')return['trenn',T(`Дієслово ${q(m[1])} розділяється: ${q(m[2])}.`,`Глагол ${q(m[1])} разделяется: ${q(m[2])}.`),1];
  if((m=/^([\wäöüß]+n)\s*→\s*(ist|bin|hat|habe|sind|haben)$/i.exec(h))&&tl==='de')return['hilfs',T(`Минулий час від ${q(m[1])} — з ${q(m[2])}.`,`Прошедшее время от ${q(m[1])} — с ${q(m[2])}.`),1];
  if((m=/^(один|одна|одне|двоє|два|дві|zwei|two|one|багато|много|мн\w*|множ\w*|несколько|кілька)[^→]*→\s*(.+)$/i.exec(h)))return['zahl',`${gr(m[1])}: ${CY.test(m[2])?m[2]:q(m[2])}.`,1];
  if(tl==='en'&&/^(голосн|гласн|приголосн|согласн)/i.test(h))return['art',gr(fin(h.replace('→','— тому кажемо').replace('тому кажемо',T('тому кажемо','поэтому говорим')))),1];
  if((m=/^(.+?) — (.+?)[,;] ?а? ?(.+?) — (.+)$/i.exec(h))&&LAT.test(m[1])&&LAT.test(m[3]))return['wort',fin(`${q(m[1])} — ${m[2]}, ${T('а','а')} ${q(m[3])} — ${m[4]}`),0];
  if((m=/^([\wäöüß' ]+?)\s*→\s*([\wäöüß' ]+)$/i.exec(h)))return[nah?'form':'wort',T(`Не ${q(alt.length===1&&nah?d.o.find(x=>x[0]==='-')[1].replace(/[.,!?]/g,''):m[1])}, а ${q(m[2])}.`,`Не ${q(alt.length===1&&nah?d.o.find(x=>x[0]==='-')[1].replace(/[.,!?]/g,''):m[1])}, а ${q(m[2])}.`),1];
  if((m=/^(ich|du|er|sie|es|wir|ihr|I|he|she|it|you|we|they) [\w' äöüß…]+$/.exec(h)))return['form',T(`З ${q(m[1])} дієслово має таку форму: ${q(h)}.`,`С ${q(m[1])} глагол стоит в такой форме: ${q(h)}.`),1];
  if(h&&!CY.test(h))return[lage?'platz':nah?'form':'rest',T(`Правильно так: ${q(h.replace(/ \+ /g,' '))}.`,`Правильно так: ${q(h.replace(/ \+ /g,' '))}.`),1];
  if(/→/.test(h)&&(CY.test(h.split('→').pop())||h.split('→').length>2))return[nah?'form':'sinn',gr(fin(h.replace(/\s*→\s*/g,' — '))),nah];
  if((m=/^(.*[а-яіїєґё][^→]*?)\s*→\s*(.+)$/i.exec(h)))return[nah?'form':'sinn',`${gr(m[1].replace(/\?$/,''))}${/\?$/.test(m[1])?'?':''} — ${T('кажемо','говорим')} ${CY.test(m[2])?m[2]:q(m[2])}.`,nah];
  if(!h){const A=d.o.filter(x=>x[0]==='-').map(x=>x[1].replace(/[.,!?]/g,'')).join(' '),N=d.o.filter(x=>x[0]==='+').map(x=>x[1].replace(/[.,!?]/g,'')).join(' ');return nah&&N&&A?[/^(der|die|das|dem|den|des|k?ein\w*|[mds]ein\w*|an?|the)$/i.test(N)?'art':lage?'platz':'form',T(`Не ${q(A)}, а ${q(N)}.`,`Не ${q(A)}, а ${q(N)}.`),1]:['sinn','',0]}
  return[nah&&lage?'platz':'sinn',gr(fin(h)),nah&&lage]}
export function bild(f,r,tl){const D=diff(f,r);return`<span class="df" lang="${tl}">${D.o.map(([k,w])=>k==='='?ESC(w):k==='-'?`<s>${ESC(w)}</s>`:`<b>${ESC(w)}</b>`).join(' ')}</span>`}
