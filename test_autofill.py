
import os,json,zipfile,re
from playwright.sync_api import sync_playwright
FILE='file:///workspace/builder-update/index.html'
D='/workspace/builder-update/test/autofill/'
six=['cur01-camel-eye_1x1.png','animal02-camel_4x5.jpg','EMO-HIDDEN-A_IMG45.jpg','ANIMAL-CAMEL-B_45.jpg','diag_iceberg_v2.png','sunset.jpg']
full='Pros_UNA_frankrelief_HISTORY_ANIMAL-CAMEL.jpg'
extra=['Pros Una FrankRelief History Animal-Camel VEEO.jpg','Buy Prb Heli5Benefits Bruising Diag-Iceberg TSC','Pros Una FrankRelief History Arc-Camel ARC','Pros Una FrankRelief History Animal-Camel-B 45 TOC.jpg','veeo-camel-A_45.jpg','FFW tsc hands 11.png','Pros_UNA_frankrelief_HISTORY_ANIMAL-CAMEL','Pros Una FrankRelief History Animal-Camel.jpg','Pros Una FrankRelief History Animal-Camel','Animal-Camel-A 45.jpg','Animal-Camel-B 11.jpg','Buy Prb Heli5Benefits Bruising Diag-Iceberg-B 11.png','Cur-Knot-A 45.png','Screenshot 2026-12-16 at 4.52.03 PM.png','Buy_PRB_heli5benefits_BRUISING_EMO-HIDDEN-A_45.jpg','final_v2_copy_REVIEW_STARS_1080x1080.png','IMG_4512.jpg','vs-jar-B1_9x16.png','raw 03 Hands A1 final.jpeg','prod.png','offer_sale_edit2.png','view-baobab-v1-copy.webp','camel_cur.png']
res={}; errs=[]
def watch(pg):
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1360,'height':960},accept_downloads=True,permissions=['clipboard-read','clipboard-write'])
    pg=ctx.new_page(); watch(pg); pg.goto(FILE)
    res['format_size_ui']=pg.evaluate("""()=>[...document.querySelectorAll('label,.lab,option,h2,h3,.part b,select')].map(x=>x.textContent).filter(x=>/\\b(format|size)\\b/i.test(x))""")
    res['pure']={n:pg.evaluate('n=>{const g=window.__vanb.guess(n);return g&&[g.type,g.name,g.v,g.batch]}',n) for n in extra}
    pg.check('input[name=audience][value=Pros]',force=True); pg.check('input[name=funnel][value=UNA]',force=True); pg.check('input[name=fanpage][value=VEEO]',force=True)
    pg.fill('#url','https://vitalityextracts.com/pages/frankincense-balm-relief'); pg.fill('#angle','history'); pg.locator('#angle').blur()
    pg.set_input_files('#files',[D+n for n in six]); pg.wait_for_timeout(1500)
    res['rows']=[{'file':six[i],'concept':ad.locator('select').input_value(),'name':ad.locator('input[type=text]').input_value(),'nm':ad.locator('.nm').inner_text(),'flags':ad.locator('.flags').inner_text().replace('\n',' | ')} for i,ad in enumerate(pg.locator('.ad').all())]
    last=pg.locator('.ad').last
    last.locator('select').select_option('VIEW'); last.locator('input[type=text]').fill('dusk'); last.locator('input[type=text]').blur()
    res['sunset_edited']=[last.locator('.nm').inner_text(),last.locator('.flags').inner_text()]
    first=pg.locator('.ad').first; first.locator('input[type=text]').fill('gaze'); first.locator('input[type=text]').blur()
    res['cur_edited']=first.locator('.nm').inner_text()
    res['names']=pg.evaluate('window.__vanb.namesList()')
    with pg.expect_download() as d:
        pg.click('#dlBtn'); pg.click('#outC')
    zp=D+'out.zip'; d.value.save_as(zp); res['zip']=sorted(zipfile.ZipFile(zp).namelist())
    pg.screenshot(path=D+'full.png',full_page=True)
    # Marcelo's case: single 1:1, Buy, funnel empty -> reason; then fill funnel -> copy works
    q=ctx.new_page(); watch(q); q.goto(FILE)
    q.check('input[name=audience][value=Buy]',force=True); q.check('input[name=fanpage][value=FFW]',force=True); q.fill('#hint','myrrh priced gold'); q.locator('#hint').blur(); q.fill('#angle','joints'); q.locator('#angle').blur()
    q.set_input_files('#files',[D+'cur01-camel-eye_1x1.png']); q.wait_for_timeout(1000)
    ad=q.locator('.ad').first
    q.evaluate("navigator.clipboard.writeText('EMPTY')")
    ad.locator('.cpy').click(force=True); q.wait_for_timeout(300)
    res['case_before']={'nm':ad.locator('.nm').inner_text(),'why':ad.locator('.cpywhy').inner_text(),'toast':q.locator('#toast').inner_text(),'clip':q.evaluate('navigator.clipboard.readText()'),'flags':ad.locator('.flags').inner_text().replace('\n',' | '),'issues':q.locator('#pvIssues').inner_text(),'dl_disabled':q.is_disabled('#dlBtn')}
    q.screenshot(path=D+'case_before.png',full_page=True)
    q.check('input[name=funnel][value=PRB]',force=True); q.wait_for_timeout(200)
    ad.locator('.cpy').click(); q.wait_for_timeout(400)
    res['case_after']={'nm':ad.locator('.nm').inner_text(),'why_visible':ad.locator('.cpywhy').is_visible(),'btn':ad.locator('.cpy').inner_text(),'clip':q.evaluate('navigator.clipboard.readText()'),'flags':ad.locator('.flags').inner_text().replace('\n',' | '),'issues':q.locator('#pvIssues').inner_text(),'dl_disabled':q.is_disabled('#dlBtn'),'copyall_disabled':q.is_disabled('#outA')}
    q.click('#outA'); q.wait_for_timeout(300); res['copyall_clip']=q.evaluate('navigator.clipboard.readText()')
    with q.expect_download() as d2:
        q.click('#dlBtn'); q.click('#outC')
    z2=D+'case.zip'; d2.value.save_as(z2); res['case_zip']=sorted(zipfile.ZipFile(z2).namelist())
    q.screenshot(path=D+'case_after.png',full_page=True)
    # full ad name fills empty batch fields only
    r=ctx.new_page(); watch(r); r.goto(FILE); r.set_input_files('#files',[D+full]); r.wait_for_timeout(800)
    res['fullname_fill']={'aud':r.evaluate("document.querySelector('input[name=audience]:checked')?.value"),'fun':r.evaluate("document.querySelector('input[name=funnel]:checked')?.value"),'hint':r.input_value('#hint'),'angle':r.input_value('#angle'),'nm':r.locator('.ad .nm').inner_text()}
    t=ctx.new_page(); watch(t); t.goto(FILE); t.check('input[name=audience][value=Buy]',force=True); t.fill('#angle','Knees'); t.locator('#angle').blur()
    t.set_input_files('#files',[D+full]); t.wait_for_timeout(800); res['no_overwrite']=t.locator('.ad .nm').inner_text()
    # new-style full ad names and new-style file names on upload
    for nm in ['Pros Una FrankRelief History Animal-Camel.jpg','Buy Prb Heli5Benefits Bruising Diag-Iceberg-B 11.png']:
        u=ctx.new_page(); watch(u); u.goto(FILE); u.set_input_files('#files',[D+nm]); u.wait_for_timeout(800)
        res.setdefault('newstyle_fill',{})[nm]={'aud':u.evaluate("document.querySelector('input[name=audience]:checked')?.value"),'fun':u.evaluate("document.querySelector('input[name=funnel]:checked')?.value"),'hint':u.input_value('#hint'),'angle':u.input_value('#angle'),'nm':u.locator('.ad .nm').inner_text(),'fn':u.locator('.ad .fn').inner_text()}
    u=ctx.new_page(); watch(u); u.goto(FILE); u.set_input_files('#files',[D+'Animal-Camel-A 45.jpg']); u.wait_for_timeout(800)
    res['newstyle_file']={'concept':u.locator('.ad select').input_value(),'name':u.locator('.ad input[type=text]').input_value(),'fn':u.locator('.ad .fn').inner_text(),'nm':u.locator('.ad .nm').inner_text()}
    # fan page auto-fill from a full ad name; old names without a fan leave it empty; a picked fan is not overwritten
    def fanpage(pg): return pg.evaluate("document.querySelector('input[name=fanpage]:checked')?.value||''")
    for nm,pre in [('Pros Una FrankRelief History Animal-Camel VEEO.jpg',None),('Buy Prb Heli5Benefits Bruising Diag-Iceberg TSC.png',None),('Pros Una FrankRelief History Animal-Camel.jpg',None),('Pros_UNA_frankrelief_HISTORY_ANIMAL-CAMEL.jpg',None),('Pros Una FrankRelief History Animal-Camel VEEO.jpg','ARC')]:
        u=ctx.new_page(); watch(u); u.goto(FILE)
        if pre: u.check('input[name=fanpage][value=%s]'%pre,force=True)
        u.set_input_files('#files',[D+nm]); u.wait_for_timeout(800)
        res.setdefault('fan_fill',[]).append({'file':nm,'preset':pre,'fan':fanpage(u),'concept':u.locator('.ad select').input_value(),'name':u.locator('.ad input[type=text]').input_value(),'nm':u.locator('.ad .nm').inner_text()})
    res['errs']=errs; b.close()
print(json.dumps(res,indent=1))

# ---- keyword fallback + smarter name (Dec 16 2026) ----
EXPECT={
 'Before Bed Magnesium Spray How-To.png':('PROD','Magnesium'),
 'Three-Gifts-Final (1).mp4':('OFFER','Three'),
 'cur01-camel-eye_1x1.png':('CUR','Camel'),
 'Animal-Camel-A 45.jpg':('ANIMAL','Camel'),
 'EMO-HIDDEN-A_IMG45.jpg':('EMO','Hidden'),
 'Black Friday Frankincense Bundle v2.jpg':('OFFER','Frankincense'),
 'Frankincense Balm \$8 Off 4x5.png':('OFFER','Frankincense'),
 'helichrysum-5-star-customer-testimonial.jpg':('REVIEW','Helichrysum'),
 'Frankincense vs Ibuprofen 1x1.png':('VS','Ibuprofen'),
 'Myrrh Before After Hands.png':('VIEW','Myrrh'),
 'Before Bed Lavender Routine.jpg':('PROD','Lavender'),
 'knee-anatomy-infographic_45.png':('DIAG','Knee'),
 'grandma-with-dog-final.jpg':('ANIMAL','Grandma'),
 'Worried Grandpa Hands copy.png':('EMO','Grandpa'),
 'Ancient Boswellia Tree Oman.jpg':('CUR','Boswellia'),
 'selfie kitchen lofi.mov':('RAW','Kitchen'),
 'MagnesiumSprayDemo.mp4':('PROD','Magnesium'),
 'Frankincense Balm Jar New.png':('PROD','Frankincense'),
 'balm-jar_11.jpg':('PROD','Balm'),
 'close-up wrinkled hands B 45.jpg':('VIEW','Wrinkled'),
 'sunset.jpg':('','Sunset'),
 'Screenshot 2026-12-16 at 4.52.03 PM.png':None,
 'IMG_4512.jpg':None,
}
kres={}; kfail=[]; kerrs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1360,'height':960})
    pg=ctx.new_page(); pg.on('pageerror',lambda e:kerrs.append(str(e))); pg.goto(FILE)
    for n,want in EXPECT.items():
        g=pg.evaluate('n=>{const g=window.__vanb.guess(n);return g&&[g.type,g.name]}',n)
        kres[n]=g
        if (g is None and want is not None) or (g is not None and (want is None or tuple(g)!=want)): kfail.append((n,g,want))
    # UI: Marcelo's file auto-fills, stays editable; no-match file shows the hint; no size warnings
    for n in ['Before Bed Magnesium Spray How-To.png','IMG_4512.jpg']:
        if not os.path.exists(D+n):
            import shutil; shutil.copy(D+'sunset.jpg',D+n)
    pg.set_input_files('#files',[D+'Before Bed Magnesium Spray How-To.png',D+'IMG_4512.jpg']); pg.wait_for_timeout(1200)
    ads=pg.locator('.ad').all()
    ui={'concept':ads[0].locator('select').input_value(),'name':ads[0].locator('input[type=text]').input_value(),'flags':ads[0].locator('.flags').inner_text(),
        'empty_concept':ads[1].locator('select').input_value(),'empty_flags':ads[1].locator('.flags').inner_text()}
    ads[0].locator('select').select_option('EMO'); ads[0].locator('input[type=text]').fill('Bedtime'); ads[0].locator('input[type=text]').blur()
    ui['edited']=[ads[0].locator('select').input_value(),ads[0].locator('input[type=text]').input_value()]
    allflags=pg.locator('.flags').all_inner_texts()
    b.close()
if ui['concept']!='PROD' or ui['name']!='Magnesium': kfail.append(('ui',ui))
if ui['edited']!=['EMO','Bedtime']: kfail.append(('edit',ui['edited']))
if ui['empty_concept']!='' or 'Choose a concept' not in ui['empty_flags']: kfail.append(('empty',ui))
if any(re.search(r'4:5|1:1|size',x,re.I) for x in allflags): kfail.append(('sizeflag',allflags))
print(json.dumps({'keyword':kres,'ui':ui,'errs':kerrs},indent=1))
print('KEYWORD_FAILS',kfail)
assert not kfail and not kerrs, kfail
print('KEYWORD TESTS PASS', len(EXPECT))
