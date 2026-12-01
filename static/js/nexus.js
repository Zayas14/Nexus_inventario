'use strict';
if(document.body.classList.contains('workspace')) document.documentElement.dataset.theme=localStorage.getItem('nexus-theme')||'light';
document.getElementById('sidebarToggle')?.addEventListener('click',()=>document.getElementById('sidebar').classList.toggle('open'));
document.querySelectorAll('nav a').forEach(a=>{if(a.pathname===location.pathname)a.classList.add('active')});document.getElementById('theme')?.addEventListener('click',()=>{let t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;localStorage.setItem('nexus-theme',t)});
if(document.getElementById('cards') && document.getElementById('toggle')) {
let mode=localStorage.getItem('nexus-view')||'cards';function draw(){document.getElementById('cards').classList.toggle('hidden',mode!=='cards');document.getElementById('table').classList.toggle('hidden',mode!=='table')}draw();document.getElementById('toggle').onclick=()=>{mode=mode==='cards'?'table':'cards';localStorage.setItem('nexus-view',mode);draw()};let params=new URLSearchParams(location.search);document.querySelectorAll('.filters select').forEach(s=>{if(params.has(s.name))s.value=params.get(s.name)});
}
document.querySelectorAll('form[data-confirm]').forEach(form=>form.addEventListener('submit',event=>{if(!window.confirm(form.dataset.confirm))event.preventDefault()}));
