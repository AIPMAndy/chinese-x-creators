(()=>{
"use strict";
let en = !/^zh/i.test(navigator.language);
try {
  const saved = localStorage.getItem('chinese-x-creators.language');
  if(saved) en = saved==='en';
} catch {}
const local = (zh,english)=>en?english:zh;
if(en){
  document.documentElement.lang='en';
  document.querySelectorAll('[data-en]').forEach(el=>el.textContent=el.dataset.en);
  for(const attr of ['aria-label','placeholder']){
    document.querySelectorAll('[data-en-'+attr+']').forEach(el=>el.setAttribute(attr,el.getAttribute('data-en-'+attr)));
  }
}
const stages = {'千万级候选':'¥10M candidate','百万级实战':'¥1M+ case','百万以下实战':'Below ¥1M','海外对照':'International','研究观察':'Observed','身份待核':'Identity pending'};
const stage = c=>en?(stages[c.stage]||c.stage):c.stage;
const one=id=>document.getElementById(id);
const node=(tag,cls,txt)=>{const e=document.createElement(tag);if(cls)e.className=cls;
if(en && typeof txt==='string' && /[一-龥]/.test(txt)) e.lang='zh-CN';if(txt!==undefined)e.textContent=String(txt);return e};
const metricMap={business_revenue:local("业务营收","Business revenue"),company_revenue:local("公司营收","Company revenue"),product_business_revenue:local("产品业务收入","Product revenue"),content_business_revenue:local("内容商业收入","Content revenue"),x_related_multi_stream_revenue:local("X 关联多渠道收入","X-linked multichannel revenue"),gross_creator_related_income:local("创作者关联总收入","Gross creator-related income"),mixed_personal_income_including_salary:local("个人收入（含工资）","Income including salary"),monthly_business_revenue:local("月度业务收入","Monthly revenue"),trailing_30_day_product_revenue:local("近 30 天产品收入","30-day product revenue"),arr_run_rate:local("ARR 年化指标","Annual recurring revenue")};
const attributionMap={verified:local("已核查","Verified"),creator_claimed:local("作者自述相关","Creator-reported link"),related_unquantified:local("相关但贡献未量化","Related, share unknown"),not_established:local("无法建立归因","Attribution not established"),unknown:local("X 贡献未知","Unknown X contribution")};
const gradeMap={A:local("A · 可独立核验","A · Verifiable"),B:local("B · 本人自述","B · Self-reported"),C:local("C · 媒体转述","C · Secondhand"),D:local("D · 待核验","D · Unresolved")};
const safeLink=u=>typeof u==="string"&&/^https:\/\//.test(u)?u:"#";
const money=c=>{const n=Number(c.amount);if(!Number.isFinite(n))return local("金额未核实","Unverified amount");const num=new Intl.NumberFormat(local("zh-CN","en-US")).format(n);const pre=c.comparator===">"?"> ":c.comparator==="~"?local("约 ","Approx. "):c.comparator==="~<"?local("接近但低于 ","Just under "):c.comparator||"";return pre+num+" "+(c.currency==="CNY"?local("元","CNY"):c.currency==="USD"?local("美元","USD"):c.currency)};
async function load(file){const response=await fetch("data/"+file,{cache:"no-store"});if(!response.ok)throw Error("HTTP "+response.status);return response.json()}
const addLine=(root,label,value)=>{const d=node("div","research-detail");d.append(node("span","research-key",label),node("span","",value||local("未披露","Undisclosed")));root.append(d)};
function ledgerCard(c,names){const article=node("article","research-card");const title=node("h3","research-card-title",names[c.creator_id]||c.creator_id);const meta=node("div","research-meta");meta.append(node("span","chip",gradeMap[c.evidence_grade]||local("等级未定","Unrated")),node("span","chip wait",metricMap[c.metric_type]||c.metric_type));article.append(title,meta,node("p","research-money",money(c)),node("p","research-claim",c.claim));
const detail=node("div","research-details");addLine(detail,local("期间","Period"),c.period);addLine(detail,local("收入主体","Reporting entity"),c.reporting_entity);addLine(detail,local("X 归因","X attribution"),attributionMap[c.x_attribution]||c.x_attribution);addLine(detail,local("来源日期","Source date"),c.source_date);addLine(detail,local("最近核验","Last checked"),c.verified_at);article.append(detail);
const caveat=node("p","research-caveat",local("限制：","Caveat (Chinese) · ")+c.caveat);const links=node("div","research-links");const source=node("a","", local("查看原始资料 ↗","Original source ↗"));source.href=safeLink(c.source_url);source.target="_blank";source.rel="noopener noreferrer";const profile=node("a","", local("查看案例 ↗","Case (Chinese) ↗"));profile.href="cases/"+encodeURIComponent(c.creator_id)+".html";links.append(source,profile);article.append(caveat,links);return article}
async function evidence(){const status=one("ledger-status"),grid=one("ledger"),query=one("ledger-query"),grade=one("ledger-grade"),metric=one("ledger-metric");
const [claims,creators]=await Promise.all([load("revenue_claims.json"),load("creators.json")]);const names=Object.fromEntries(creators.map(c=>[c.id,c.name]));const metrics=[...new Set(claims.map(c=>c.metric_type))].sort();for(const m of metrics){const o=node("option","",metricMap[m]||m);o.value=m;metric.append(o)}
const render=()=>{const q=query.value.trim().replace(/^@/,"").toLocaleLowerCase();const filtered=claims.filter(c=>(!grade.value||c.evidence_grade===grade.value)&&(!metric.value||c.metric_type===metric.value)&&(!q||[c.claim,c.period,c.reporting_entity,c.caveat,names[c.creator_id],c.source_url,c.creator_id,c.metric_type,metricMap[c.metric_type],creators.find(item=>item.id===c.creator_id)?.handle].join(" ").toLocaleLowerCase().includes(q)));grid.replaceChildren(...filtered.map(c=>ledgerCard(c,names)));status.textContent=local(filtered.length ? "显示 "+filtered.length+" / "+claims.length+" 条公开收入主张；数据非独立审计。" : "没有匹配的主张。请重置筛选或换个关键词。",
  filtered.length ? `${filtered.length} of ${claims.length} claims. Figures are unaudited.` : "No matching claims. Reset filters or try another term.");};
one('ledger-reset').onclick=()=>{query.value=grade.value=metric.value='';render();query.focus()};
for(const el of [query,grade,metric])el.addEventListener(el===query?"input":"change",render);render();
}
const compareFields=[[local("公开收入","Reported revenue"),"revenue.label"],[local("数据期间","Period"),"revenue.period"],[local("统计口径","Metric"),"revenue.scope"],[local("X 贡献","X contribution"),"revenue.attribution"],[local("证据等级","Evidence grade"),"evidenceGrade"],[local("业务模式","Business model"),"businessModel"],[local("内容领域","Field"),"category"],[local("研究限制","Limitations"),"limitations"]];
function comparePanel(c){const article=node("article","compare-panel");article.append(node("span","eyebrow",stage(c)),node("h2","",c.name),node("p","research-claim",c.summary));for(const [label,key] of compareFields){const value=key.split(".").reduce((v,k)=>v?.[k],c);const text=Array.isArray(value)?value.join("；"):value;addLine(article,label,text)}const a=node("a","button secondary",local("阅读完整案例 ↗","Full case (Chinese) ↗"));a.href="cases/"+encodeURIComponent(c.id)+".html";article.append(a);return article}
async function compare(){const status=one("compare-status"),a=one("creator-a"),b=one("creator-b"),grid=one("compare-results");
const creators=await load("creators.json");const byId=Object.fromEntries(creators.map(c=>[c.id,c]));const sorted=[...creators].sort((x,y)=>x.name.localeCompare(y.name,"zh-CN"));for(const c of sorted){for(const sel of [a,b]){const opt=node("option","",c.name+" · "+stage(c));opt.value=c.id;sel.append(opt)}}
const params=new URLSearchParams(location.search);a.value=byId[params.get("a")]?params.get("a"):creators[0]?.id||"";b.value=byId[params.get("b")]?params.get("b"):creators[1]?.id||"";
const render=()=>{grid.replaceChildren();if(!byId[a.value]||!byId[b.value]){status.textContent=local("请选择两位研究对象。","Select two creators.");return}if(a.value===b.value){status.textContent=local("请选不同的研究对象。","Choose two different creators.");return}grid.append(comparePanel(byId[a.value]),comparePanel(byId[b.value]));status.textContent=local("并排呈现公开资料，不能据此比较个人净利润。","Public figures only. These do not establish personal net profit.");const u=new URL(location.href);u.searchParams.set("a",a.value);u.searchParams.set("b",b.value);history.replaceState(null,"",u);};
a.addEventListener("change",render);b.addEventListener("change",render);render();}

// Do not offer filters until their records and options are available.
function startResearch(status, controls, loadPage, errorText) {
  const loading = status.textContent;
  const retry = node('button','button secondary research-retry',local('重新加载','Try again'));
  retry.type='button';
  retry.hidden=true;
  status.after(retry);
  async function start(){
    const retrying = !retry.hidden;
    controls.forEach(control=>control.disabled=true);
    retry.disabled=true;
    status.classList.remove('research-error');
    status.textContent=loading;
    try {
      await loadPage();
      controls.forEach(control=>control.disabled=false);
      retry.hidden=true;
      if(retrying && document.activeElement===document.body) controls[0].focus();
    } catch {
      status.textContent=errorText;
      status.classList.add('research-error');
      retry.disabled=false;
      retry.hidden=false;
      if(retrying && document.activeElement===document.body) retry.focus();
    }
  }
  retry.onclick=start;
  start();
}
if(document.body.dataset.page==='evidence'){
  startResearch(one('ledger-status'),['ledger-query','ledger-grade','ledger-metric','ledger-reset'].map(one),evidence,
    local('公开证据加载失败。可重试，或下载上方 CSV。','Could not load claims. Try again or download the CSV above.'));
}
if(document.body.dataset.page==='compare'){
  startResearch(one('compare-status'),[one('creator-a'),one('creator-b')],compare,
    local('创作者资料加载失败。可重试，或返回案例库。','Could not load profiles. Try again or return to the profile directory.'));
}
})();
