
(() => {
  const get = id => document.getElementById(id);
  const search = get('search');
  if (!search) return;
  const filters = {q:search,category:get('category'),stage:get('stage'),grade:get('grade')};
  const cards = [...document.querySelectorAll('.creator-card')];
  const grades = [...document.querySelectorAll('.legend button')];
  const params = new URLSearchParams(location.search);
  function filter(sync=true) {
    let visible=0;
    const terms = search.value.trim().replace(/^@/,'').toLowerCase().split(/\s+/);
    for(const card of cards){
      card.hidden = !terms.every(word=>card.dataset.search.toLowerCase().includes(word)) ||
        ['category','stage','grade'].some(key=>filters[key].value && filters[key].value!==card.dataset[key]);
      if(!card.hidden) visible++;
    }
    get('visible-count').textContent = visible;
    get('empty').hidden = visible>0;
    for(const b of grades)b.setAttribute('aria-pressed',String(filters.grade.value===b.dataset.level));
    for(const mark of document.querySelectorAll('.marks i')){
      mark.style.opacity = !filters.grade.value || mark.dataset.level===filters.grade.value ? 1 : .18;
    }
    if(sync){
      const url = new URL(location.href);
      for(const [key,input] of Object.entries(filters)){
        if(input.value)url.searchParams.set(key,input.value);
        else url.searchParams.delete(key);
      }
      url.hash='';
      history.replaceState(null,'',url);
    }
  }
  for(const [key,el] of Object.entries(filters)){
    el.value = params.get(key)||'';
    if(el.selectedIndex===-1) el.selectedIndex=0;
    el.addEventListener(el===search?'input':'change',()=>filter());
  }
  grades.forEach(b=>b.onclick=()=>{
    filters.grade.value=filters.grade.value===b.dataset.level?'':b.dataset.level;
    filter();
  });
  get('reset').onclick=()=>{
    Object.values(filters).forEach(el=>el.value='');
    filter();search.focus();
  };
  const selected = new Set();
  function compare(){
    for(const card of cards){
      const button = card.querySelector('button');
      button.setAttribute('aria-pressed',String(selected.has(card)));
      button.disabled=selected.size===2 && !selected.has(card);
      button.setAttribute('aria-label',button.textContent.trim()+' '+card.querySelector('h3').textContent);
    }
    get('comparison').hidden = !selected.size;
    get('names').textContent = [...selected].map(c=>c.querySelector('h3').textContent).join(' × ') + (selected.size===1 ? locale(' · 再选一位',' · Pick one more'):'');
    get('compare').hidden = selected.size!==2;
    if (selected.size===2){
      const [a,b]=[...selected].map(c=>c.dataset.id);
      get('compare').href='compare.html?'+new URLSearchParams({a,b});
    }
  }
  cards.forEach(card=>card.querySelector('button').onclick=()=>{
    if(selected.has(card))selected.delete(card);
    else selected.add(card);
    compare();
    if (selected.size===2) get('compare').focus({preventScroll:true});
  });
  get('cancel').onclick=()=>{selected.clear();compare();search.focus();};
  document.addEventListener('site-language',compare);
  compare();filter(false);
})();
