// Кошелёк города: талеры зарабатываются словами (wort.js → lohn) и тратятся на дорогу, вещи для дома и велосипед. localStorage sd_taler {g: сейчас, s: заработано всего, d: купленное}
import{rechne}from'./konto.js?v=13';
// у каждого устройства — своя строка [заработано, потрачено] в a.v; остаток и «всего» считаются из них
const ICH=(()=>{try{let i=localStorage.getItem('sd_geraet');if(!i){i=Math.random().toString(36).slice(2,8);localStorage.setItem('sd_geraet',i)}return i}catch(e){return'x'}})();
const J=()=>{try{return JSON.parse(localStorage.getItem('sd_taler')||'')||null}catch(e){return null}};
export const MUENZE='<svg class="mz" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10.500" fill="#C98A1B"/><circle cx="12" cy="11.300" r="10" fill="#F5C35B"/><circle cx="12" cy="11.300" r="7.300" fill="none" stroke="#C98A1B" stroke-width="1.300"/><path d="M8.300 8.200h7.400M12 8.200v7" stroke="#8F5E0C" stroke-width="2.200" stroke-linecap="round" fill="none"/></svg>';
export class Geld{
  constructor(){this.neu=0;this.lies()}
  lies(){const a=J()||{g:10,s:0,d:[]};if(!a.v){a.v={[ICH]:[a.s,Math.max(0,10+a.s-a.g)]};if(J())try{localStorage.setItem('sd_taler',JSON.stringify(a))}catch(e){}}a.d=a.d||[];this.a=rechne(a);this.zeig()}
  buch(i,n){(this.a.v[ICH]=this.a.v[ICH]||[0,0])[i]+=n;rechne(this.a)}
  sichern(){try{localStorage.setItem('sd_taler',JSON.stringify(this.a))}catch(e){}this.zeig();this.beimSichern?.()}
  plus(n){this.buch(0,n);this.neu+=n;this.sichern();this.flug(n)}
  minus(n){if(this.a.g<n)return false;this.buch(1,n);this.sichern();this.chip?.animate([{transform:'scale(1)'},{transform:'scale(.88)'},{transform:'scale(1)'}],{duration:260});return true}
  hat(x){return this.a.d.includes(x)}
  kauf(x){if(!this.hat(x))this.a.d.push(x);this.sichern()}
  knopf(){const b=document.createElement('button');b.className='gl taler';b.innerHTML=MUENZE+`<b>${this.a.g}</b>`;b.setAttribute('aria-label',this.a.g+' Taler');b.onclick=()=>this.auf?.();this.chip=b;return b}
  zeig(){for(const b of document.querySelectorAll('.taler b'))b.textContent=this.a.g}
  // монета летит от ответа к кошельку; за один ответ — одна монета с суммой
  flug(n){this.wart=(this.wart||0)+n;if(this.t)return;this.t=setTimeout(()=>{this.t=0;const k=this.wart;this.wart=0;const z=this.chip;if(!z?.isConnected)return;const r=z.getBoundingClientRect(),m=document.createElement('div');m.className='flug';m.innerHTML=MUENZE+`<b>+${k}</b>`;document.body.append(m);const x0=innerWidth/2,u=document.querySelector('#unten')?.firstElementChild?.getBoundingClientRect(),y0=Math.min(innerHeight*.62,u&&u.height?u.top-34:1e4),x1=r.left+r.width/2,y1=r.top+r.height/2;
    m.animate([{transform:`translate(${x0}px,${y0+30}px) scale(.5)`,opacity:0},{transform:`translate(${x0}px,${y0}px) scale(1.15)`,opacity:1,offset:.25},{transform:`translate(${x0}px,${y0-6}px) scale(1)`,opacity:1,offset:.5},{transform:`translate(${x1}px,${y1}px) scale(.45)`,opacity:.9}],{duration:1250,easing:'cubic-bezier(.4,0,.3,1)'}).onfinish=()=>{m.remove();z.animate([{transform:'scale(1)'},{transform:'scale(1.18)'},{transform:'scale(1)'}],{duration:320,easing:'ease-out'})}},60)}
}
