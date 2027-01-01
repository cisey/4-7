const button = document.querySelector('#gallery-theme');
function apply(theme) {
  document.documentElement.dataset.theme=theme;
  const dark=theme==='dark';
  button.textContent=dark?'Açık':'Koyu';
  button.setAttribute('aria-label',dark?'Açık temaya geç':'Koyu temaya geç');
  button.setAttribute('aria-pressed',String(dark));
  document.querySelector('meta[name=theme-color]').content=dark?'#141b19':'#f5f5f1';
}
let theme;
try { theme=localStorage.getItem('cisey.4-7.theme'); } catch {}
apply(theme==='dark'||theme==='light'?theme:matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');
button.addEventListener('click',()=>{
  const next=document.documentElement.dataset.theme==='dark'?'light':'dark';
  apply(next);
  try { localStorage.setItem('cisey.4-7.theme',next); } catch {}
});

