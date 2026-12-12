(function(){
 var pend=false;
 function apply(){
  pend=false;
  var h=document.querySelector('header.top'); if(!h) return;
  var p=document.querySelector('.promo'), ph=p?p.offsetHeight:0, on=scrollY>ph;
  document.body.classList.toggle('scrolled',on);
  if(h.classList.contains('ship')) return;
  h.classList.toggle('solid',on);
  var t=Math.max(0,ph-scrollY)+'px'; if(h.style.top!==t) h.style.top=t;
 }
 function soon(){ if(!pend){pend=true;requestAnimationFrame(apply);} }
 addEventListener('scroll',soon,{passive:true}); addEventListener('resize',soon);
 new MutationObserver(function(){ soon(); chat(); }).observe(document.documentElement,{childList:true,subtree:true});
 function chat(){
  if(document.querySelector('.cchat')||!document.body) return;
  var home=document.getElementById('tvchat'),fin=document.querySelector('#finder');
  if(!document.querySelector('header.top')) return;
  var href=home?'#cruises':(fin?'#finder':(location.pathname.indexOf('/preview-site/')===0?'/preview-site/cruises/#finder':'/cruises/#finder'));
  var a=document.createElement('a');a.className='cchat';a.href=href;a.setAttribute('aria-label','Cruise chat with Ryan: find your ship');
  a.innerHTML='<span class="cchat-av" aria-hidden="true"></span><span class="cchat-t"><b>Cruise chat</b><small>Find your ship with Ryan</small></span><span class="cchat-dot" aria-hidden="true"></span>';
  document.body.appendChild(a);
 }
 apply(); chat();
 document.addEventListener('DOMContentLoaded',function(){apply();chat();});
})();
