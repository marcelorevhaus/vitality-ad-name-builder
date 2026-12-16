import json,re,csv,io
from playwright.sync_api import sync_playwright
# Was the video-upload test. Uploads were removed (Dec 16 2026): this now checks nothing user-visible mentions
# uploads, images, videos or ZIPs, that typed ads build names, and that Download gives the CSVs. Saves a phone shot.
FILE='file:///workspace/builder-update/vitality-ad-name-builder.html'
OUT='/workspace/builder-update/test/'
res={}; fail=[]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':420,'height':900},device_scale_factor=2,accept_downloads=True,permissions=['clipboard-read','clipboard-write'])
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.goto(FILE)
    res['file_inputs']=pg.locator('input[type=file]').count(); res['drop']=pg.locator('#drop,.drop,#files').count(); res['zip_btn']=pg.locator('#outC,#zipNote').count()
    pg.check('input[name=audience][value=Pros]',force=True); pg.check('input[name=funnel][value=UNA]',force=True); pg.check('input[name=fanpage][value=VEEO]',force=True)
    pg.fill('#url','https://vitalityextracts.com/pages/frankincense-balm-relief'); pg.fill('#angle','history'); pg.locator('#angle').blur()
    for t,n in [('ANIMAL','camel'),('OFFER','three'),('ANIMAL','Camel')]:
        pg.click('#addTyped'); ad=pg.locator('.ad').last; ad.locator('select').select_option(t); ad.locator('input[type=text]').fill(n); ad.locator('input[type=text]').blur()
    pg.wait_for_timeout(200)
    res['cards']=pg.eval_on_selector_all('.ad .nm','e=>e.map(x=>x.textContent)'); res['labels']=pg.eval_on_selector_all('.ad .fn','e=>e.map(x=>x.textContent)')
    pg.locator('.ad').nth(1).locator('.btn.del').click(); pg.wait_for_timeout(150)
    res['labels_after_delete']=pg.eval_on_selector_all('.ad .fn','e=>e.map(x=>x.textContent)')
    pg.click('#dlBtn'); res['menu']=pg.eval_on_selector_all('#dlMenu button','e=>e.map(x=>x.innerText.replace(/\\s+/g," "))'); pg.keyboard.press('Escape')
    # all user-visible text (incl. hidden menu, help modal, tooltips) must not mention uploads/media/zip
    txt=pg.evaluate("()=>document.body.innerText+' '+[...document.querySelectorAll('[title],[aria-label],[placeholder]')].map(e=>(e.title||'')+' '+(e.getAttribute('aria-label')||'')+' '+(e.placeholder||'')).join(' ')+' '+document.querySelector('#dlMenu').textContent")
    res['bad_words']=sorted(set(m.lower() for m in re.findall(r'\b(upload\w*|drop images|videos?|zip|thumbnail|file name)\b',txt,re.I)))
    res['image_mentions']=[l.strip() for l in txt.splitlines() if re.search(r'\bimages?\b',l,re.I)][:10]
    with pg.expect_download() as d:
        pg.click('#dlBtn'); pg.click('#outB')
    res['names_file']=d.value.suggested_filename; res['names_csv']=open(d.value.path()).read()
    with pg.expect_download() as d2:
        pg.click('#dlBtn'); pg.click('#outD')
    res['full_file']=d2.value.suggested_filename; rows=list(csv.DictReader(io.StringIO(open(d2.value.path()).read()))); res['full_rows']=rows
    pg.locator('#ads-card').screenshot(path=OUT+'no_upload.png')
    b.close()
want=['Pros Una FrankRelief History Animal-Camel VEEO','Pros Una FrankRelief History Offer-Three VEEO','Pros Una FrankRelief History Animal-Camel VEEO']
if res['file_inputs'] or res['drop'] or res['zip_btn']: fail.append('upload ui present')
if res['cards']!=want: fail.append(('cards',res['cards']))
if res['labels']!=['Ad 1','Ad 2','Ad 3'] or res['labels_after_delete']!=['Ad 1','Ad 2']: fail.append(('labels',res['labels'],res['labels_after_delete']))
if res['bad_words']: fail.append(('words',res['bad_words']))
if res['names_csv'].replace('\r','')!='ad_name\nPros Una FrankRelief History Animal-Camel VEEO\n': fail.append(('names',res['names_csv']))
if [r['ad_name'] for r in rows]!=[want[0],want[0]] or 'file_name' in rows[0]: fail.append(('full',rows))
print(json.dumps(res,indent=1)); print('FAILS',fail)
assert not fail and not errs,(fail,errs)
print('NO-UPLOAD TESTS PASS')
