import os,csv,io,zipfile,json,re
from playwright.sync_api import sync_playwright
FILE='file:///workspace/builder-update/vitality-ad-name-builder.html'
OUT='/workspace/builder-update/test/'; N=OUT+'newstyle/'; os.makedirs(OUT,exist_ok=True)
EX=[
 {'want':'Pros Una FrankRelief History Animal-Camel VEEO','fan':'VEEO','aud':'Pros','fun':'UNA','url':'https://vitalityextracts.com/pages/frankincense-balm-relief','hint':'','angle':'history','pill':None,
  'typed':[('ANIMAL','camel')]},
 {'want':'Buy Prb Heli5Benefits Bruising Diag-Iceberg TSC','fan':'TSC','aud':'Buy','fun':'PRB','url':'','hint':'heli5benefits','angle':'BRUISING','pill':None,
  'typed':[('DIAG','Iceberg')]},
 {'want':'Pros Prb Frank5Benefits Joints Cur-Knot ARC','fan':'ARC','aud':'Pros','fun':'PRB','url':'','hint':'frank 5 benefits','angle':None,'pill':'Joints',
  'typed':[('CUR','knot'),('CUR','Knot ')]}]
def add_typed(pg,t,n):
    pg.click('#addTyped'); ad=pg.locator('.ad').last
    ad.locator('select').select_option(t); ad.locator('input[type=text]').fill(n); ad.locator('input[type=text]').blur()
NAME_RE=re.compile(r'^(Pros|Buy) (Una|Prb|Sol|Prd|Mst) [A-Z0-9][A-Za-z0-9]* [A-Z][a-z]* [A-Z][a-z]+-[A-Z][a-z0-9]* (VEEO|FFW|TSC|ARC|TOC)$')
FAN_TAIL=re.compile(r' (VEEO|FFW|TSC|ARC|TOC)$')
FILE_RE=re.compile(r'^[A-Z][a-z]+-[A-Z][a-z0-9]*-[A-Z]( (45|11))?\.[a-z0-9]+$')
res={'examples':[]}; errs=[]; bad=[]
def chk_name(n):
    if not NAME_RE.match(n) or '_' in n or re.search(r'\b[A-Z]{3,}\b',FAN_TAIL.sub('',n)): bad.append(('name',n))
def chk_path(p):
    if p.endswith('.csv'):
        if '_' in p or re.search(r'\b[A-Z]{3,}\b',FAN_TAIL.sub('',p[:-4])): bad.append(('csvfile',p))
        return
    folder,fn=p.split('/'); chk_name(folder)
    if not FILE_RE.match(fn): bad.append(('file',p))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1360,'height':960},accept_downloads=True,permissions=['clipboard-read','clipboard-write'])
    for i,e in enumerate(EX):
        pg=ctx.new_page()
        pg.on('pageerror',lambda x:errs.append(str(x))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.goto(FILE); r={'want':e['want']}
        pg.check('input[name=audience][value=%s]'%e['aud'],force=True); pg.check('input[name=funnel][value=%s]'%e['fun'],force=True)
        if e['url']:
            pg.fill('#url',e['url']); r['url_status']=pg.locator('#urlStatus').inner_text()
        if e['hint']: pg.fill('#hint',e['hint']); pg.locator('#hint').blur()
        r['hint_field']=pg.input_value('#hint')
        pg.check('input[name=fanpage][value=%s]'%e['fan'],force=True)
        if e['pill']: pg.click('#anglePills .apill[data-v="%s"]'%e['pill'])
        else: pg.fill('#angle',e['angle']); pg.locator('#angle').blur()
        r['angle_field']=pg.input_value('#angle')
        for t,n in e['typed']: add_typed(pg,t,n)
        pg.wait_for_timeout(200)
        r['cards']=pg.eval_on_selector_all('.ad .nm','e=>e.map(x=>x.textContent)')
        r['fn']=pg.eval_on_selector_all('.ad .fn','e=>e.map(x=>x.textContent)')
        pg.evaluate("navigator.clipboard.writeText('EMPTY')")
        pg.locator('.ad').first.locator('.cpy').click(); pg.wait_for_timeout(300); r['card_clip']=pg.evaluate('navigator.clipboard.readText()')
        pg.click('#outA'); pg.wait_for_timeout(300); r['copyall_clip']=pg.evaluate('navigator.clipboard.readText()')
        r['dl_items']=pg.eval_on_selector_all('#dlMenu button','e=>e.map(x=>x.innerText.replace(/\s+/g," "))')
        with pg.expect_download() as d:
            pg.click('#dlBtn'); pg.click('#outD')
        r['full_csv_file']=d.value.suggested_filename
        rows=list(csv.DictReader(io.StringIO(open(d.value.path()).read())))
        r['csv_first']=rows[0]; r['csv_rows']=len(rows); r['csv_cols']=list(rows[0].keys())
        with pg.expect_download() as d2:
            pg.click('#dlBtn'); pg.click('#outB')
        r['names_csv_file']=d2.value.suggested_filename; r['names_csv']=open(d2.value.path()).read()
        r['ok']= all(c==e['want'] for c in r['cards']) and r['card_clip']==e['want'] and r['copyall_clip']==e['want']+'\n' and all(x['ad_name']==e['want'] for x in rows)
        for n in r['cards']: chk_name(n)
        chk_path(r['full_csv_file']); chk_path(r['names_csv_file'])
        if r['names_csv']!='ad_name\r\n'+e['want']+'\r\n' and r['names_csv']!='ad_name\n'+e['want']+'\n': bad.append(('names_csv',r['names_csv']))
        if any(c in r['csv_cols'] for c in ('file_name','original_filename')): bad.append(('csv cols',r['csv_cols']))
        if r['fn'][0]!='Ad 1': bad.append(('fn',r['fn']))
        if not r['ok']: bad.append(('example',e['want'],r['cards']))
        for x in rows:
            for k,v in x.items():
                if k in ('original_filename','lp_url'): continue
                if k=='fan_page':
                    if v!=e['fan']: bad.append(('csv fan',v))
                    continue
                if k=='ad_name': v=FAN_TAIL.sub('',v)
                if '_' in v or re.search(r'\b[A-Z]{3,}\b',v): bad.append(('csv',k,v))
        if i==0: pg.screenshot(path=OUT+'full.png',full_page=True)
        res['examples'].append(r)
    q=ctx.new_page(); q.on('pageerror',lambda x:errs.append(str(x))); q.goto(FILE)
    lps=['pages/frankincense-balm-relief','pages/5-benefits-helichrysum-balm','pages/5-benefits-frankincense-balm','pages/skin-envy-oil-better-than-botox','pages/immunity-few-drops-spray','pages/lavender-sleep-roller','pages/frankincense-myrrh-gift-set','pages/helichrysum-bruise-story']
    res['slug_hints']={}
    for s in lps:
        q.fill('#hint',''); q.fill('#url','https://vitalityextracts.com/'+s+'?utm_source=fb')
        res['slug_hints'][s]=[q.input_value('#hint'),q.locator('#urlStatus').inner_text()]
    # every hint-map entry via the URL box (full URL, www, and path-only forms)
    hm=q.evaluate('window.__vanb.HINT_MAP'); res['map_size']=len(hm); res['map_fail']=[]
    for k,v in hm.items():
        for form in ['https://www.vitalityextracts.com/'+k,'/'+k]:
            q.fill('#hint',''); q.fill('#url',form)
            if q.input_value('#hint')!=v: res['map_fail'].append([form,q.input_value('#hint'),v])
        if not re.match(r'^[A-Z0-9][A-Za-z0-9]{0,14}$',v): res['map_fail'].append(['bad value',k,v])
    # a typed hint is not overwritten by a later URL
    q.fill('#url',''); q.fill('#hint','MyOwnHint'); q.fill('#url','https://vitalityextracts.com/pages/frankincense-balm-relief'); res['typed_kept']=q.input_value('#hint')
    res['typed_hints']={t:q.evaluate('t=>{const i=document.querySelector("#url");i.value="";i.dispatchEvent(new Event("input"));const h=document.querySelector("#hint");h.value=t;h.dispatchEvent(new Event("input"));h.dispatchEvent(new Event("blur"));return h.value}',t) for t in ['frank relief','FrankRelief','frankrelief','FRANKRELIEF','myrrh priced gold','heli5benefits','not-just-age','Frank5benefits']}
    res['legend']=q.locator('.legend .nmx').inner_text(); res['footer']=q.locator('footer').inner_text()
    res['funnel_chips']=q.eval_on_selector_all('#funnel span.c','e=>e.map(x=>x.firstChild.textContent)')
    res['pills']=q.eval_on_selector_all('#anglePills .apill','e=>e.map(x=>x.textContent)')
    q.locator('.part[data-k="hint"] .lq').click(); res['hint_help']=q.locator('#lgx').inner_text()
    q.locator('.part[data-k="fan"] .lq').click(); res['fan_help']=q.locator('#lgx').inner_text()
    res['fan_chips']=q.eval_on_selector_all('#fanpage label','e=>e.map(x=>x.innerText.replace(/\\s+/g," "))')
    res['field_order']=q.eval_on_selector_all('#batch-card .field .lab','e=>e.map(x=>x.textContent.replace(" *","").trim())')
    q.set_viewport_size({'width':390,'height':844}); q.screenshot(path=OUT+'mobile.png',full_page=False)
    # missing fan page: reason, Fill in notice, copy blocked; then each of the 5 codes
    f=ctx.new_page(); f.on('pageerror',lambda x:errs.append(str(x))); f.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); f.goto(FILE)
    f.check('input[name=audience][value=Pros]',force=True); f.check('input[name=funnel][value=UNA]',force=True)
    f.fill('#url','https://vitalityextracts.com/pages/frankincense-balm-relief'); f.fill('#angle','history'); f.locator('#angle').blur()
    add_typed(f,'ANIMAL','Camel'); f.wait_for_timeout(300)
    ad=f.locator('.ad').first; f.evaluate("navigator.clipboard.writeText('EMPTY')"); ad.locator('.cpy').click(force=True); f.wait_for_timeout(300)
    res['nofan']={'nm':ad.locator('.nm').inner_text(),'why':ad.locator('.cpywhy').inner_text(),'toast':f.locator('#toast').inner_text(),'clip':f.evaluate('navigator.clipboard.readText()'),'issues':f.locator('#pvIssues').inner_text(),'copyall_disabled':f.is_disabled('#outA'),'dl_disabled':f.is_disabled('#dlBtn')}
    res['codes']={}
    for code in ['VEEO','FFW','TSC','ARC','TOC']:
        f.check('input[name=fanpage][value=%s]'%code,force=True); f.wait_for_timeout(150)
        ad.locator('.cpy').click(); f.wait_for_timeout(250); clip=f.evaluate('navigator.clipboard.readText()')
        f.click('#outA'); f.wait_for_timeout(250); allc=f.evaluate('navigator.clipboard.readText()')
        with f.expect_download() as d:
            f.click('#dlBtn'); f.click('#outD')
        rows=list(csv.DictReader(io.StringIO(open(d.value.path()).read())))
        want='Pros Una FrankRelief History Animal-Camel '+code
        r={'card':ad.locator('.nm').inner_text(),'clip':clip,'copyall':allc,'csvname':d.value.suggested_filename,'csv_ad':rows[0]['ad_name'],'csv_fan':rows[0]['fan_page']}
        r['ok']=r['card']==want and clip==want and allc==want+'\n' and r['csv_ad']==want and r['csv_fan']==code
        chk_path(r['csvname'])
        if not r['ok']: bad.append(('fan',code,r))
        res['codes'][code]=r
    # PlantsBtb on index.html, and url-hints.json stays identical to the embedded HINT_MAP
    ip=ctx.new_page(); ip.on('pageerror',lambda x:errs.append(str(x))); ip.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    ip.goto('file:///workspace/builder-update/index.html')
    ip.fill('#url','https://www.vitalityextracts.com/pages/5-anti-aging-plants-are-better-than-botox')
    res['plants_btb']={'hint':ip.input_value('#hint'),'status':ip.locator('#urlStatus').inner_text()}
    if res['plants_btb']['hint']!='PlantsBtb' or 'from the hint map' not in res['plants_btb']['status']: bad.append(('plants',res['plants_btb']))
    hints=json.load(open('/workspace/builder-update/url-hints.json'))
    block=re.search(r'var HINT_MAP=\{(.*?)\n\};',open('/workspace/builder-update/index.html').read(),re.S)
    embedded=dict(re.findall(r"'([^']+)'\s*:\s*'([^']+)'",block.group(1) if block else ''))
    only_json=sorted(set(hints)-set(embedded)); only_html=sorted(set(embedded)-set(hints))
    val_mismatch=sorted(k for k in hints if k in embedded and hints[k]!=embedded[k])
    res['hint_sync']={'keys':len(hints),'only_json':only_json,'only_html':only_html,'val_mismatch':val_mismatch}
    if hints!=embedded: bad.append(('url-hints.json',only_json,only_html,val_mismatch))
    if hints.get('pages/5-anti-aging-plants-are-better-than-botox')!='PlantsBtb': bad.append(('plants key',hints.get('pages/5-anti-aging-plants-are-better-than-botox')))
    b.close()
src=open('/workspace/builder-update/vitality-ad-name-builder.html').read()
res['src_grep']=[l.strip()[:120] for l in src.splitlines() if re.search(r"join\('_'\)|'_'\+|\+'_'",l)]
res['bad']=bad; res['errs']=errs
print(json.dumps(res,indent=1))
assert not bad and not errs, (bad,errs)
print('BUILDER TESTS PASS')
