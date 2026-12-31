import http.server,threading,functools,json,re,glob,os
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='../site');
s=http.server.ThreadingHTTPServer(('127.0.0.1',8123),H);threading.Thread(target=s.serve_forever,daemon=True).start()
og='<body style="margin:0;width:1200px;height:630px;background:#4a1f35;color:#fff;font-family:Noto Serif CJK KR;display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box"><div style="font-size:76px;font-weight:800;line-height:1.35">상속세와 증여세,<br>기한과 금액부터 확인하세요</div><div style="font-size:34px;margin-top:36px;color:#e0a63a;font-family:Noto Sans CJK KR;font-weight:700">신우세무회계사무소 임광준 세무사</div>'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    g=b.new_page(viewport={'width':1200,'height':630});g.set_content(og);g.screenshot(path='../site/og.png')
    g.set_viewport_size({'width':180,'height':180});g.set_content('<body style="margin:0;background:#4a1f35">'+open('../site/favicon.svg').read().replace('<svg ','<svg width=180 '));g.screenshot(path='../site/icon-180.png')
    for n,wd,ht in(('d',1280,860),('m',390,844)):
        pg=b.new_page(viewport={'width':wd,'height':ht});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        for f in sorted(glob.glob('../site/*.html')):
            u=os.path.basename(f);pg.goto('http://127.0.0.1:8123/'+u,wait_until='domcontentloaded');pg.wait_for_timeout(150)
            o=pg.evaluate('document.documentElement.scrollWidth-innerWidth')
            if o>0:print('OVERFLOW',n,u,o)
            if u in('index.html','calculator.html','inheritance-tax.html','contact.html','business-succession.html'):pg.screenshot(path=f'../{n}-{u[:-5]}.png',full_page=True)
        print(n,'errors',errs)
    pg.goto('http://127.0.0.1:8123/calculator.html')
    print(pg.evaluate('''()=>{const c=__calc,e=1e8;return [
     ['10억 배우자+2 → 0',c.inh({asset:10*e,debt:0,sp:true,ch:2,spGet:0,fin:0}).pay],
     ['15억 자녀만 → 10억*.3-.6=2.4*.97=2.328억',c.inh({asset:15*e,debt:0,sp:false,ch:2,spGet:0,fin:0}).pay],
     ['배우자단독 10억,실수령10억 → 0',c.inh({asset:10*e,debt:0,sp:true,ch:0,spGet:10*e,fin:0}).pay],
     ['35억 배우자15억+2,fin5억',c.inh({asset:35*e,debt:0,sp:true,ch:2,spGet:20*e,fin:5*e})],
     ['1억 성인 → 485만',c.gift({amt:e,prev:0,rel:'ad'}).pay],['1.5억 혼인 → 0',c.gift({amt:1.5*e,prev:0,rel:'ad',ma:true}).pay],
     ['5억+이전1억 → (5.5*.3-.6 -.05)*.97',c.gift({amt:5*e,prev:e,rel:'ad'}).pay],['손주 1.5억 → 1000*1.3*.97',c.gift({amt:1.5*e,prev:0,rel:'gc'}).pay]]}'''))
    pg.goto('http://127.0.0.1:8123/index.html');pg.fill('#ddate','2027-01-10');print(pg.inner_text('#dout'));pg.fill('#ddate','2026-08-31');print(pg.inner_text('#dout'));pg.check('[value=g]',force=True);print(pg.inner_text('#dout'))
    pg.goto('file://'+os.path.abspath('../preview.html')+'#gift-tax');pg.wait_for_timeout(300);print('pv',pg.inner_text('[data-v]:not([hidden]) h1'));pg.evaluate("location.hash='consult'");pg.wait_for_timeout(200);print(pg.inner_text('[data-v]:not([hidden]) h1'));pg.fill('#phone','01012345678');print(pg.input_value('#phone'))
    b.close()
names=set(os.listdir('../site'))
for f in glob.glob('../site/*.html'):
    t=open(f).read()
    for h in re.findall(r'(?:href|src)="/?([^"#:]+)"',t):
        if h not in names and h!='/':print('BROKEN',f,h)
    json.loads(re.search(r'ld\+json">(.*?)</script>',t,re.S)[1])
    d=re.search(r'name="description" content="([^"]*)',t)[1];ti=re.search('<title>(.*?)</title>',t)[1]
    print(os.path.basename(f),len(ti),len(d),t.count('<h1'))
