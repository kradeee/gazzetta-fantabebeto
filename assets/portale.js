const panel = document.querySelector('#classifica');
panel.querySelectorAll('button').forEach(button => button.onclick = () => {
  panel.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
  panel.querySelectorAll('table').forEach(t=>t.hidden=t.id!=='rank'+button.dataset.rank);
});
const rounds = document.querySelector('#risultati select');
function showRound(){
  document.querySelectorAll('.scores').forEach(s=>s.hidden=s.id!=='g'+rounds.value);
  document.querySelectorAll('.cronaca').forEach(a=>a.hidden=a.dataset.g!==rounds.value);
  document.getElementById('nota7').hidden=rounds.value!=='7';
}
rounds.onchange=showRound;
showRound();
