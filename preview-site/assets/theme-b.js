(function(){
 function headerSetup(){
  var h=document.querySelector('header.top');
  if(!h||h.dataset.tb)return !!h; h.dataset.tb=1; if(h.classList.contains('ship'))return true;
  var f=function(){var p=document.querySelector('.promo'),ph=p?p.offsetHeight:0;h.classList.toggle('solid',scrollY>ph);document.body.classList.toggle('scrolled',scrollY>ph);h.style.top=Math.max(0,ph-scrollY)+'px';};
  addEventListener('scroll',f,{passive:true});addEventListener('resize',f);f();return true;
 }
 function chat(){
  if(document.querySelector('.cchat'))return;
  var home=document.getElementById('tvchat'),fin=document.querySelector('#finder');
  var href=home?'#cruises':(fin?'#finder':(location.pathname.indexOf('/preview-site/')===0?'/preview-site/cruises/#finder':'/cruises/#finder'));
  var a=document.createElement('a');a.className='cchat';a.href=href;a.setAttribute('aria-label','Cruise chat with Ryan: find your ship');
  a.innerHTML='<span class="cchat-av" aria-hidden="true"></span><span class="cchat-t"><b>Cruise chat</b><small>Find your ship with Ryan</small></span><span class="cchat-dot" aria-hidden="true"></span>';
  document.body.appendChild(a);
 }
 var n=0,t=setInterval(function(){var ok=headerSetup();if(ok||++n>40){clearInterval(t);chat();}},100);
 headerSetup();
})();
