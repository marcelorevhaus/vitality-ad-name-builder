import os,json,re
from playwright.sync_api import sync_playwright
# Uploads were removed from the UI (Dec 16 2026). The file-name parser stays in the code for a future AI image reader,
# so its pure logic is still tested through window.__vanb.guess; the UI checks confirm typed ads are the only way in.
FILE='file:///workspace/builder-update/index.html'
EXPECT={
 'cur01-camel-eye_1x1.png':('CUR','Camel'),'animal02-camel_4x5.jpg':('ANIMAL','Camel'),'EMO-HIDDEN-A_IMG45.jpg':('EMO','Hidden'),
 'ANIMAL-CAMEL-B_45.jpg':('ANIMAL','Camel'),'diag_iceberg_v2.png':('DIAG','Iceberg'),'Animal-Camel-A 45.jpg':('ANIMAL','Camel'),
 'Pros Una FrankRelief History Animal-Camel VEEO.jpg':('ANIMAL','Camel'),'Buy Prb Heli5Benefits Bruising Diag-Iceberg TSC':('DIAG','Iceberg'),
 'final_v2_copy_REVIEW_STARS_1080x1080.png':('REVIEW','Stars'),'vs-jar-B1_9x16.png':('VS','Jar'),'raw 03 Hands A1 final.jpeg':('RAW','Hands'),
 'offer_sale_edit2.png':('OFFER','Sale'),'view-baobab-v1-copy.webp':('VIEW','Baobab'),'camel_cur.png':('CUR','Camel'),
 'Before Bed Magnesium Spray How-To.png':('PROD','Magnesium'),'Three-Gifts-Final (1).mp4':('OFFER','Three'),
 'Black Friday Frankincense Bundle v2.jpg':('OFFER','Frankincense'),'Frankincense Balm $8 Off 4x5.png':('OFFER','Frankincense'),
 'helichrysum-5-star-customer-testimonial.jpg':('REVIEW','Helichrysum'),'Frankincense vs Ibuprofen 1x1.png':('VS','Ibuprofen'),
 'Myrrh Before After Hands.png':('VIEW','Myrrh'),'Before Bed Lavender Routine.jpg':('PROD','Lavender'),'knee-anatomy-infographic_45.png':('DIAG','Knee'),
 'grandma-with-dog-final.jpg':('ANIMAL','Grandma'),'Worried Grandpa Hands copy.png':('EMO','Grandpa'),'Ancient Boswellia Tree Oman.jpg':('CUR','Boswellia'),
 'selfie kitchen lofi.mov':('RAW','Kitchen'),'MagnesiumSprayDemo.mp4':('PROD','Magnesium'),'Frankincense Balm Jar New.png':('PROD','Frankincense'),
 'balm-jar_11.jpg':('PROD','Balm'),'close-up wrinkled hands B 45.jpg':('VIEW','Wrinkled'),'sunset.jpg':('','Sunset'),
 'Screenshot 2026-12-16 at 4.52.03 PM.png':None,'IMG_4512.jpg':None}
res={}; fail=[]; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1360,'height':960})
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.goto(FILE)
    for n,want in EXPECT.items():
        g=pg.evaluate('n=>{const g=window.__vanb.guess(n);return g&&[g.type,g.name]}',n); res[n]=g
        if (g is None)!=(want is None) or (g is not None and tuple(g)!=want): fail.append((n,g,want))
    # UI: no upload anywhere; typed concepts stay editable and never show a file-name note
    ui={'file_inputs':pg.locator('input[type=file]').count(),'drop':pg.locator('#drop,.drop').count(),'media':pg.locator('#ads-card img,#ads-card video,.thumb').count(),'hint':pg.locator('.adshead .hint').inner_text()}
    pg.click('#addTyped'); ad=pg.locator('.ad').first
    ad.locator('select').select_option('PROD'); ad.locator('input[type=text]').fill('magnesium'); ad.locator('input[type=text]').blur()
    ui['typed']=[ad.locator('select').input_value(),ad.locator('input[type=text]').input_value(),ad.locator('.flags').inner_text()]
    ad.locator('select').select_option('EMO'); ad.locator('input[type=text]').fill('Bedtime'); ad.locator('input[type=text]').blur()
    ui['edited']=[ad.locator('select').input_value(),ad.locator('input[type=text]').input_value(),ad.locator('.nm').inner_text()]
    b.close()
if ui['file_inputs'] or ui['drop'] or ui['media']: fail.append(('upload ui',ui))
if ui['hint']!='Type the ad concept word': fail.append(('hint',ui['hint']))
if ui['typed'][:2]!=['PROD','Magnesium'] or 'file name' in ui['typed'][2].lower(): fail.append(('typed',ui['typed']))
if ui['edited'][:2]!=['EMO','Bedtime'] or 'Emo-Bedtime' not in ui['edited'][2]: fail.append(('edited',ui['edited']))
print(json.dumps({'guess':res,'ui':ui,'errs':errs},indent=1))
print('FAILS',fail)
assert not fail and not errs,(fail,errs)
print('AUTOFILL TESTS PASS',len(EXPECT))
