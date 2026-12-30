#!/usr/bin/env python3
"""Build a dependency-free, prerendered GitHub Pages site from source JSON."""
from __future__ import annotations
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
CREATORS = json.loads((ROOT / "data/creators.json").read_text(encoding="utf8"))
CFG = json.loads((ROOT / "data/site.json").read_text(encoding="utf8"))


def esc(x):
    return html.escape(str(x), quote=True)


def safe_url(url):
    if not isinstance(url,str) or not url.startswith("https://"):
        raise ValueError(f"Unsafe external URL: {url}")
    return esc(url)


def nav(home=False):
    prefix = "" if home else "../"
    return f'''<a class="skip" href="#main">跳过导航</a><header class="topbar"><div class="wrap nav">
      <a class="brand" href="{prefix}index.html" aria-label="返回首页"><span class="brandmark">X</span><span>中文 X 创作者图鉴</span></a>
      <nav class="navlinks" aria-label="主导航"><a href="{prefix}index.html#cases">案例库</a><a href="{prefix}index.html#method">研究方法</a><a href="{prefix}about.html">关于项目</a><a href="{prefix}evidence.html">收入证据</a><a href="{prefix}compare.html">双人对比</a><a href="{safe_url(CFG['otherOpenSource'])}" target="_blank" rel="noopener noreferrer">保姆级教程</a><a class="navcta" href="{safe_url(CFG['officialWebsite'])}" target="_blank" rel="noopener noreferrer">认识 Andy ↗</a></nav>
    </div></header>'''


def footer(home=False):
    prefix = "" if home else "../"
    return f'''<footer class="footer"><div class="wrap footer-inner"><span>© 2026 AI酋长Andy · 基于公开资料整理 · 收入不代表收益承诺</span>
      <div class="footer-links"><a href="{prefix}index.html#method">证据标准</a><a href="{prefix}evidence.html">收入证据</a><a href="{prefix}compare.html">双人对比</a><a href="{prefix}about.html">关于项目</a><a href="{safe_url(CFG['officialWebsite'])}" target="_blank" rel="noopener noreferrer">官方网站</a><a href="{safe_url(CFG['serviceUrl'])}" target="_blank" rel="noopener noreferrer">咨询 / 微信联系</a><a href="https://github.com/{esc(CFG['githubOwner'])}/{esc(CFG['repo'])}" target="_blank" rel="noopener noreferrer">GitHub</a></div>
    </div></footer>'''


def head(title, description, canonical, base=""):
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
      <title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#f7f8f4">
      <meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}">
      <meta property="og:url" content="{safe_url(canonical)}"><meta property="og:site_name" content="{esc(CFG['projectName'])}"><meta property="og:locale" content="zh_CN">
      <meta property="og:image" content="{safe_url(CFG['siteUrl']+'assets/og-image.png')}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
      <meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{safe_url(CFG['siteUrl']+'assets/og-image.png')}"><meta name="twitter:creator" content="@AIPMAndy"><meta name="author" content="AI酋长Andy">
      <link rel="canonical" href="{safe_url(canonical)}"><link rel="icon" type="image/svg+xml" href="{base}assets/logo.svg"><link rel="apple-touch-icon" href="{base}assets/apple-touch-icon.png"><link rel="stylesheet" href="{base}assets/style.css">
      <style>
.andy-contact{{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:4px 18px;padding:18px 16px calc(18px + env(safe-area-inset-bottom));background:#f3f6f8;color:#23394b;font:500 14px/1.5 system-ui,sans-serif;text-align:center}}
.andy-contact :is(a,button){{display:inline-flex;align-items:center;min-height:44px;color:#174d70;text-decoration:underline;text-underline-offset:4px;font:inherit}}
.andy-contact code{{color:inherit;background:none;font-size:15px;padding:0;user-select:all}}
.andy-contact button{{font-weight:650;cursor:pointer;background:#174d70;color:#fff;padding:4px 14px;border:none;border-radius:9px;text-decoration:none}}
.andy-contact :focus-visible{{outline:3px solid #ad4900;outline-offset:3px}}
.andy-contact [role=status]:not(:empty){{flex-basis:100%}}
.andy-contact [role=status]:empty{{display:contents}}
</style></head><body>'''


LABELS = {'出海':'Global markets','AI / 咨询':'AI / consulting','内容':'Content','SEO / 出海':'SEO / global','SaaS / 出海':'SaaS / global',
          '千万级候选':'¥10M candidates','百万级实战':'¥1M+ cases','百万以下实战':'Below ¥1M',
          '海外对照':'International','研究观察':'Observed','身份待核':'Identity pending'}
GRADES = {'A':('独立核验','Verifiable'),'B':('本人自述','Self-report'),'C':('第三方转述','Secondhand'),'D':('待补证','Unresolved')}


def pair(zh,en):
    return f'<span data-en="{esc(en)}">{esc(zh)}</span>'


def option(value,zh,en):
    return f'<option value="{esc(value)}" data-en="{esc(en)}">{esc(zh)}</option>'


MODEL_TERMS = {
    "订阅": "subscription",
    "广告": "ads advertising",
    "返佣": "commissions",
    "社群": "community",
    "咨询": "consulting",
    "课程": "course",
    "开源": "open source",
    "联盟": "affiliate",
    "教育": "education",
    "模板": "templates",
    "工具": "tools",
    "产品": "product",
    "商单": "sponsorship",
    "提示词": "prompts",
    "服务": "services",
    "软件": "software",
    "内容": "content",
    "创业": "startups",
    "品牌": "brand",
    "工作流": "workflows"
}


def card(c, translations):
    slug = c['id']
    record = translations.get(slug, {})
    english = record.get('en') if record.get('source') == c['headline'] else None
    grade = c.get('evidenceGrade','D')
    search = ' '.join(filter(None,[slug,c['name'],c.get('handle'),c['focus'],c['category'],c['headline'],english,LABELS.get(c['category']),*c['businessModel']]))
    models = ' '.join(c['businessModel'])
    search += ' ' + ' '.join(en for zh,en in MODEL_TERMS.items() if zh in models)
    handle = '@'+esc(c['handle']) if c.get('handle') else pair('身份待核','Identity pending')
    category = pair(c['category'], LABELS.get(c['category'],c['category']))
    stage = pair(c['stage'], LABELS.get(c['stage'],c['stage']))
    model = ' · '.join(c['businessModel'][:2])
    return f'''<article class="creator-card" data-id="{esc(slug)}" data-search="{esc(search)}" data-category="{esc(c['category'])}" data-stage="{esc(c['stage'])}" data-grade="{grade}">
  <div class="identity"><div class="avatar" aria-hidden="true">{esc(c['initials'])}</div><div><h3>{esc(c['name'])}</h3><small>{handle} · {category}</small></div></div>
  <div><span class="card-grade" data-level="{grade}">{grade} · {pair(*GRADES[grade])} / {stage}</span>
  <p>{pair(c['headline'],english or c['headline'])}</p>
  <details><summary>{pair('商业模式与摘要','Business model (Chinese)')}</summary>
    <p lang="zh-CN">{esc(model)} · {esc(c['summary'])}</p><small>{esc(c['updatedAt'])}</small></details></div>
  <div class="actions"><button type="button" aria-pressed="false">{pair('＋ 比较','+ Pair')}</button><a href="cases/{esc(slug)}.html">{pair('读案例','Case (ZH)')} ↗</a></div>
</article>'''


def home():
    template = (ROOT/'templates/site-index.html').read_text(encoding='utf8')
    translations = json.loads((ROOT/'templates/home-en.json').read_text(encoding='utf8'))
    claims = json.loads((ROOT/'data/revenue_claims.json').read_text(encoding='utf8'))
    counts = {grade:sum(c.get('evidenceGrade','D') == grade for c in CREATORS) for grade in GRADES}
    def choices(field):
        return ''.join(option(key,key,LABELS.get(key,key)) for key in sorted({c[field] for c in CREATORS}))
    site_ld=json.dumps({"@context":"https://schema.org","@type":"WebSite","name":CFG['projectName'],"url":CFG['siteUrl'],"inLanguage":"zh-CN","description":"中文 X 创作者商业化研究库：公开证据、收入归因与商业模式拆解。","author":{"@type":"Person","name":"AI酋长Andy","alternateName":"AIPMAndy","url":"https://github.com/AIPMAndy","sameAs":["https://x.com/AIPMAndy","https://metaver.vip/"]},"sameAs":["https://github.com/AIPMAndy/chinese-x-creators"]},ensure_ascii=False).replace('<','\\u003c')
    values = {
        'SCHEMA':site_ld,
        'TOTAL':str(len(CREATORS)),
        'TEN':str(sum(c['stage']=='千万级候选' for c in CREATORS)),
        'CLAIMS':str(len({c['creator_id'] for c in claims})),
        'MARKS':''.join(f'<i data-level="{k}"></i>'*v for k,v in counts.items()),
        'GRADES':''.join(f'<button type="button" data-level="{k}" aria-pressed="false">{k} {pair(*GRADES[k])} {v}</button>' for k,v in counts.items() if v),
        'OPTIONS':''.join(option(k,k+' · '+zh,k+' · '+en) for k,(zh,en) in GRADES.items() if counts[k]),
        'CATEGORIES':choices('category'),
        'STAGES':choices('stage'),
        'CARDS':'\n'.join(card(c,translations) for c in CREATORS),
    }
    return re.sub(r'@@([A-Z]+)@@',lambda token:values[token[1]],template)


def li(items):
    return '<ul>' + ''.join('<li>'+esc(x)+'</li>' for x in items)+'</ul>'


def detail(c):
    slug=c['id']
    info=c['revenue']
    vals=[('已公开收入',info['label']),('数据区间',info['period']),('统计口径',info['scope']),('X 贡献',info['attribution'])]
    vals.append(('证据等级', c.get('evidenceGrade','D')+' · '+c['stage']))
    facts=''.join(f'<div class="fact"><small>{esc(k)}</small><strong>{esc(v)}</strong></div>' for k,v in vals)
    sources=''.join(f'<li><a href="{safe_url(s["url"])}" target="_blank" rel="noopener noreferrer">{esc(s["title"])}</a><br><small>{esc(s["type"])} · 上次正文检查 {esc(s["checked"])} · {esc(s.get("review_note", ""))}</small></li>' for s in c['sources'])
    desc=c['summary']
    structured={"@context":"https://schema.org","@type":"Article","inLanguage":"zh-CN","headline":f"{c['name']}：中文 X 创作者商业化案例","description":desc,"author":{"@type":"Person","name":"AI酋长Andy"},"dateModified":c['updatedAt'],"mainEntityOfPage":CFG['siteUrl']+f'cases/{slug}.html'}
    jsonld=json.dumps(structured,ensure_ascii=False).replace('<','\\u003c')
    return head(f"{c['name']}｜中文 X 商业化案例 - AI酋长Andy",desc,CFG['siteUrl']+f'cases/{slug}.html',"../")+f'<script type="application/ld+json">{jsonld}</script>'+nav()+f'''
    <main id="main"><div class="wrap"><section class="detail-hero"><div class="breadcrumb"><a href="../index.html">全部案例</a> / {esc(c['name'])}</div><span class="eyebrow">CREATOR FIELD NOTES / {esc(c['category'])}</span>
    <h1>{esc(c['name'])}：<br>{esc(c['focus'])}</h1><p class="detail-lead">{esc(c['headline'])}</p><div class="meta"><span>{esc(c['stage'])}</span><span>{('@'+esc(c['handle'])) if c.get('handle') else 'X 账号身份待核'}</span><span>{esc(c['readMinutes'])} 分钟阅读</span><span>核验 {esc(c['updatedAt'])}</span></div>
    </section><div class="detail-layout"><article class="article"><h2>01 / 先把数字说清楚</h2><div class="fact-grid">{facts}</div>
    <p class="callout">证据说明：{esc('本人公开自述，未经独立审计' if info['kind']=='self_report' else ('公开商业规模表述存在限制或不同报道口径，未核验个人年度净收入' if info['kind']=='business_claim' else '目前未找到可靠的公开年度收入数据'))}。本站不保证任何人能达到类似结果。</p>
    <h2>02 / 这个人做什么</h2><p>{esc(desc)}</p>
    <h2>03 / 商业链路</h2><p>{esc(c['mechanism'])}</p>
    <h2>04 / 最值得研究的 3 件事</h2>{li(c['insights'])}
    <h2>05 / 普通人怎么开始</h2>{li(c['actions'])}
    <h2>06 / 哪些结论不能直接照抄</h2>{li(c['limitations'])}
    <h2>07 / 公开来源</h2><ol class="sources">{sources}</ol>
    <p class="callout">纠错与补充：若发现金额、统计口径或来源有误，请在 GitHub 提交 Issue，并附公开原始链接。我们优先修正错误，不将未经证实的主张包装成成功案例。</p>
    </article><aside class="aside"><h3>读完了，开始实践。</h3><p>建议先完成一项可验证的产出，再研究营销。工具、咨询、课程各有不同成本，先算清楚。</p><a class="button primary" href="{safe_url(CFG['otherOpenSource'])}" target="_blank" rel="noopener noreferrer">X 保姆级赚钱指南 ↗</a><a class="button secondary" href="{safe_url(CFG['serviceUrl'])}" target="_blank" rel="noopener noreferrer">Andy 咨询 / 微信联系 ↗</a><div class="mini-note">由 AI酋长Andy 基于公开资料独立整理，未经案例当事人背书。网站与全部代码开源。</div></aside>
    </div></div></main>'''+footer()+'''<div class="andy-contact">
<span>微信</span> <code>AIPMAndy</code> <button type="button">复制微信号</button>
<a href="https://x.com/AIPMAndy">X · @AIPMAndy ↗</a>
<a class="andy-personal" href="https://metaver.vip/">Andy 个人官网 ↗</a>
<a class="andy-company" href="https://www.a6no1.cn/">公司官网 ↗</a>
<a href="https://github.com/AIPMAndy/chinese-x-creators">GitHub ↗</a><span role="status"></span>
</div><script defer src="../assets/andy-contact.js"></script></body></html>'''


def main():
    if len(set(c['id'] for c in CREATORS))!=len(CREATORS):
        raise ValueError('Duplicated creator id')
    for c in CREATORS:
        if not re.fullmatch(r'[a-z0-9-]+', c['id']):raise ValueError('Invalid slug')
        if not c['sources']:raise ValueError('Missing sources')
        if c.get('evidenceGrade') not in ('A','B','C','D'):raise ValueError('Invalid grade')
        if c['stage']=='千万级候选' and c['revenue']['value'] is not None:raise ValueError('Candidate cannot be machine-ranked')
        for s in c['sources']:safe_url(s['url'])
        if c['revenue']['value'] is not None and not c['revenue']['period']:
            raise ValueError('Revenue period must be known')
    import csv
    (OUT/'data').mkdir(parents=True,exist_ok=True)
    with (OUT/'data'/'claims.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['id','name','handle','stage','evidence_grade','claim','period','scope','x_attribution','value_CNY_if_observed','first_source','last_checked'])
        for c in CREATORS:
            r=c['revenue'];writer.writerow([c['id'],c['name'],c.get('handle',''),c['stage'],c.get('evidenceGrade','D'),r['label'],r['period'],r['scope'],r['attribution'],r['value'] if r['currency']=='CNY' and r['value'] is not None else '',c['sources'][0]['url'],c['updatedAt']])
    claims=json.loads((ROOT/'data/revenue_claims.json').read_text(encoding='utf8'))
    with (OUT/'data'/'revenue_claims.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fieldnames=['id','creator_id','claim','amount','currency','comparator','period','metric_type','reporting_entity','evidence_grade','source_url','source_date','verified_at','x_attribution','caveat']
        writer=csv.DictWriter(f,fieldnames=fieldnames,extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        for claim in claims:writer.writerow(claim)
    for name in ('creators.json','revenue_claims.json'):
        (OUT/'data'/name).write_bytes((ROOT/'data'/name).read_bytes())
    (OUT/'index.html').write_text(home().replace('</body>', '<script data-aw="pv-v1">\n(() => {\n if (location.origin!==\'https://aipmandy.github.io\' || top!==self || window.__awVisible || navigator.doNotTrack===\'1\' || navigator.globalPrivacyControl || navigator.webdriver) return;\n const path=\'/chinese-x-creators/\';\n if (path===\'/\' ? ![\'/\',\'/index.html\'].includes(location.pathname) : !location.pathname.startsWith(path)) return;\n window.__awVisible=true;\n let sent=false;\n function show(){\n  if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n  requestAnimationFrame(()=>requestAnimationFrame(()=>{\n   if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n   sent=true;\n   document.removeEventListener(\'visibilitychange\',show);\n   fetch(\'https://metaver.vip/api/analytics/collect\',{method:\'POST\',credentials:\'omit\',referrerPolicy:\'no-referrer\',keepalive:true,body:JSON.stringify({type:\'PAGE_VIEW\',path,target:\'pages:visible-v1\'})}).catch(()=>{});\n  }));\n }\n document.addEventListener(\'visibilitychange\',show);\n show();\n})();\n</script>\n</body>'),encoding='utf8')
    for extra in ('about.html','404.html','evidence.html','compare.html'):
        (OUT/extra).write_text((ROOT/'templates'/('site-'+extra)).read_text(encoding='utf8'),encoding='utf8')
    for c in CREATORS:
        (OUT/'cases'/f'{c["id"]}.html').write_text(detail(c),encoding='utf8')
    targets=[CFG['siteUrl'],CFG['siteUrl']+'about.html',CFG['siteUrl']+'evidence.html',CFG['siteUrl']+'compare.html',CFG['siteUrl']+'investigations.html']+[CFG['siteUrl']+f'cases/{c["id"]}.html' for c in CREATORS]
    revised = {CFG['siteUrl'] + page for page in ('', 'evidence.html', 'compare.html')}
    xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{esc(u)}</loc><lastmod>{"2026-12-29" if u in revised else "2026-10-31"}</lastmod></url>\n' for u in targets)+'</urlset>\n'
    (OUT/'sitemap.xml').write_text(xml,encoding='utf8')
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+CFG['siteUrl']+'sitemap.xml\n',encoding='utf8')
    print(f"Generated {len(CREATORS)} case pages, homepage, sitemap and robots.txt")

if __name__=='__main__':main()
