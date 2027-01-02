import json,re,os,shutil,html,sys
from content import *
BASE='https://inherit.swtax.co.kr'   # 게시 주소가 정해지면 이 한 줄만 바꿉니다
DATE='2026-12-31';DK='2026년 12월 31일'
NAME='신우 상속증여센터';OUT='../site';SRC='./'
VERIFY='<meta name="naver-site-verification" content="7fd8c93fd7867a9a19be218afba030897464f135" />\n'  # 네이버 소유확인: 지우지 마세요
TEL='02-792-3579';KA='https://pf.kakao.com/_WxhyqC/chat'
OFF={"@type":"AccountingService","@id":"https://www.swtax.co.kr/#office","name":"신우세무회계사무소","alternateName":"Sinwoo Tax & Accounting Office","url":"https://www.swtax.co.kr/","telephone":"+82-2-792-3579","faxNumber":"+82-508-118-1179","email":"wetax77@naver.com","image":BASE+"/og.png","address":{"@type":"PostalAddress","addressCountry":"KR","addressRegion":"서울특별시","addressLocality":"용산구","streetAddress":"새창로 217, 1303호(한강로2가, 토투밸리)"},"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:30","closes":"17:30"},"areaServed":"KR","knowsAbout":["상속세","증여세","가업승계","비상장주식 평가","부동산 감정평가와 상속세"],"employee":{"@id":BASE+"/about.html#person"},"sameAs":["https://pf.kakao.com/_WxhyqC","https://blog.naver.com/wetax"]}
PER={"@type":"Person","@id":BASE+"/about.html#person","name":"임광준","jobTitle":"세무사","worksFor":{"@id":"https://www.swtax.co.kr/#office"},"url":BASE+"/about.html","image":BASE+"/profile.jpg"}
SITE={"@type":"WebSite","@id":BASE+"/#site","url":BASE+"/","name":NAME,"inLanguage":"ko-KR","publisher":{"@id":"https://www.swtax.co.kr/#office"}}
plain=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
url=lambda s:BASE+'/' if s=='index' else f'{BASE}/{s}.html'
NAV=[('inheritance-tax','상속세'),('gift-tax','증여세'),('gift-vs-inheritance','증여·상속 비교'),('business-succession','가업승계'),('calculator','세금 계산기'),('faq','자주 묻는 질문'),('contact','상담 신청')]
ACTS=f'<div class="acts"><a class="btn" href="contact.html">상담 신청하기</a><a class="btn o" href="tel:{TEL}">전화 {TEL}</a><a class="btn o" href="{KA}">카카오톡 문의</a></div>'
def qa(l): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in l]}
def bc(name,slug): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"홈","item":BASE+"/"},{"@type":"ListItem","position":2,"name":name,"item":url(slug)}]}
def det(l): return ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in l)
FOOT=f'''<footer><div class="w"><address><strong>신우세무회계사무소</strong><br>대표세무사 임광준<br>서울특별시 용산구 새창로 217, 1303호<br>(한강로2가, 토투밸리)<br>전화 <a href="tel:{TEL}">{TEL}</a>, 팩스 0508-118-1179<br><a href="mailto:wetax77@naver.com">wetax77@naver.com</a><br>평일 09:30~17:30 (점심 12:00~13:00)</address><nav aria-label="전체 페이지"><ul>'''+''.join(f'<li><a href="{p["slug"]}.html">{p["menu"]}</a></li>' for p in PAGES)+'''<li><a href="faq.html">자주 묻는 질문</a></li><li><a href="about.html">세무사 소개</a></li><li><a href="contact.html">상담 신청</a></li><li><a href="https://www.swtax.co.kr/">신우세무회계사무소 메인 홈페이지</a></li></ul></nav></div></footer>'''
def header(slug): return '<a class="skip" href="#main">본문으로 바로가기</a><div class="ub"><div class="w"><a href="https://www.swtax.co.kr/">신우세무회계사무소 메인 홈페이지</a></div></div><header class="top"><div class="w"><a class="logo" href="index.html">신우 상속증여센터</a><button class="mb" id="mb" type="button" aria-expanded="false" aria-controls="nav">메뉴</button><nav id="nav" aria-label="주요 메뉴">'+''.join(f'<a href="{s}.html"{" aria-current=page" if s==slug else ""}>{n}</a>' for s,n in NAV)+'</nav></div></header>'
CTA=f'<section class="cta"><div class="w"><div><h2>우리 가족은 얼마가 나올까요?</h2><p>재산 목록과 가족관계를 알려 주시면 검토할 쟁점부터 말씀드립니다. 상담 내용에 따라 상담료가 발생할 수 있습니다.</p></div>{ACTS}</div></section>'
FONT='<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@800&display=swap"><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
def page(slug,title,desc,main,graph,robots='index,follow,max-snippet:-1,max-image-preview:large'):
    u=url(slug);t=f'{title} | {NAME}' if slug!='index' else title
    e=lambda s:html.escape(s,quote=True)
    ld=json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False)
    typ='website' if slug=='index' else 'article'
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{VERIFY if slug=="index" else ""}<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{u}">
<meta property="og:type" content="{typ}"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{BASE}/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#4a1f35"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-180.png">
{FONT}<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{ld}</script></head>
<body>{header(slug)}<main id="main">{main}</main>{FOOT}<script src="app.js" defer></script></body></html>'''
def ph(name,h1,by=True): return f'<div class="ph"><div class="w"><nav class="bc" aria-label="현재 위치"><a href="index.html">홈</a> &gt; {name}</nav><h1>{h1}</h1>'+(f'<p class="by">작성 <a href="about.html">신우세무회계사무소</a>, 기준일 <time datetime="{DATE}">{DK}</time></p>' if by else '')+'</div></div>'
won=lambda i,l,v,h='':f'<label for="{i}">{l}<input id="{i}" data-w inputmode="numeric" autocomplete="off" value="{v}"><span class="hint"></span></label>'
CALC=f'''<form class="calc" autocomplete="off"><h2>상속세 계산</h2><div>{won('iasset','상속재산 전체 (원)','1,500,000,000')}{won('idebt','채무와 장례비 (원)','100,000,000')}{won('ifin','그중 금융재산, 금융채무를 뺀 금액 (원)','200,000,000')}<label for="ich">자녀 수<input id="ich" type="number" min="0" max="20" value="2"></label><label for="isp"><input id="isp" type="checkbox" checked>배우자가 있습니다</label><div id="ispw">{won('ispget','배우자가 실제로 받을 금액 (원)','500,000,000')}</div></div><div class="res" aria-live="polite"><p style="margin:0">예상 상속세</p><p class="big" id="ibig"></p><dl id="irows"></dl></div></form>
<p class="nt" style="margin-bottom:40px">사전증여, 동거주택공제, 가업상속공제, 손주 상속 할증은 반영하지 않습니다. 자녀 수를 0명으로 하고 배우자를 선택하면 배우자 단독상속으로 보고 일괄공제를 빼고 계산합니다.</p>
<form class="calc" autocomplete="off"><h2>증여세 계산</h2><div><label for="grel">누가 누구에게 주나요?<select id="grel"><option value="ad">부모가 성인 자녀에게</option><option value="mi">부모가 미성년 자녀에게</option><option value="sp">배우자에게</option><option value="gc">조부모가 성인 손주에게</option><option value="gm">조부모가 미성년 손주에게</option><option value="pa">자녀가 부모에게</option><option value="re">그 밖의 친족에게</option><option value="no">친족이 아닌 사람에게</option></select></label>{won('gamt','이번에 증여할 금액 (원)','300,000,000')}{won('gprev','같은 사람에게 10년 안에 받은 금액 (원)','')}<label for="gma" id="gmaw"><input id="gma" type="checkbox">혼인·출산 공제 1억 원을 적용합니다</label></div><div class="res" aria-live="polite"><p style="margin:0">예상 증여세</p><p class="big" id="gbig"></p><dl id="grows"></dl></div></form>
<p class="nt">받는 사람이 국내 거주자이고 기한 안에 신고하는 경우입니다. 부모에게 받은 금액은 아버지와 어머니를 합해 넣으세요. 조부모에게 받은 금액이 따로 있으면 공제 한도를 나누어 쓰므로 결과가 달라집니다.</p>
<div class="warn" style="margin-top:28px"><p>이 계산은 대략의 규모를 보기 위한 것입니다. 재산 평가방법과 공제 요건에 따라 실제 세액은 크게 달라질 수 있으니 신고 전에 반드시 확인하세요.</p></div>'''
def article(p):
    s=p['slug'];rel=[q for q in PAGES if q['slug']!=s]
    i=PAGES.index(p);rel=(PAGES[i+1:]+PAGES[:i])[:4]
    src='<section class="src"><h2>근거와 참고자료</h2><ul>'+''.join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for n,u in p['src'])+f'</ul><p>{DK} 기준 일반 안내입니다. 개별 사정에 따라 적용이 달라질 수 있습니다.</p></section>'
    reln='<section><h2>함께 보면 좋은 안내</h2><ul>'+''.join(f'<li><a href="{q["slug"]}.html">{q["menu"]}</a>: {q["short"]}</li>' for q in rel)+'</ul></section>'
    g=[OFF,PER,SITE,bc(p['menu'],s)]
    if p.get('calc'):
        g.append({"@type":"WebApplication","name":p['h1'],"url":url(s),"description":p['desc'],"applicationCategory":"FinanceApplication","operatingSystem":"Web","inLanguage":"ko-KR","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"},"publisher":{"@id":OFF["@id"]}})
        body=f'<div class="w" style="padding-block:40px 64px"><article>{CALC}<h2>계산에 적용한 세율</h2>{RATE}{src}{reln}</article></div>'
    else:
        g.append({"@type":"Article","headline":p['h1'],"description":p['desc'],"mainEntityOfPage":url(s),"datePublished":DATE,"dateModified":DATE,"inLanguage":"ko-KR","author":{"@id":OFF["@id"]},"publisher":{"@id":OFF["@id"]},"image":BASE+"/og.png","isPartOf":{"@id":SITE["@id"]},"citation":[u for _,u in p['src']]})
        g.append(qa([(p['h1'],p['answer'])]+p['faq']))
        secs=''.join(f'<section id="{s}-{a}"><h2>{h}</h2>{b}</section>' for a,h,b in p['sections'])
        toc='<nav class="toc" aria-label="이 글의 목차"><b>이 글의 내용</b>'+''.join(f'<a href="#{s}-{a}">{h}</a>' for a,h,_ in p['sections'])+'</nav>'
        body=f'<div class="w doc"><article><div class="ans"><strong>짧은 답변</strong><p>{p["answer"]}</p></div>{secs}<section><h2>자주 묻는 질문</h2>{det(p["faq"])}</section>{src}{reln}</article>{toc}</div>'
    return page(s,p['title'],p['desc'],ph(p['menu'],p['h1'])+body+CTA,g)
# ---- 홈
HOME='''<section class="hero"><div class="w"><div><h1>상속과 증여,<br>세금까지 설계합니다</h1><p>상속세는 돌아가신 달의 말일부터 6개월, 증여세는 받은 달의 말일부터 3개월 안에 신고합니다. 날짜를 넣으면 우리 가족의 기한을 바로 알려 드립니다.</p>'''+ACTS+'''</div>
<div class="tool"><h2>신고기한 확인</h2><fieldset class="seg"><label><input type="radio" name="dk" value="i" checked><span>상속</span></label><label><input type="radio" name="dk" value="g"><span>증여</span></label></fieldset><label for="ddate"><span id="dlab">돌아가신 날</span><input type="date" id="ddate"></label><ol class="dl" id="dout" aria-live="polite"><li><span>상속세 신고·납부</span><b>사망한 달의 말일부터 6개월</b></li><li><span>증여세 신고·납부</span><b>증여한 달의 말일부터 3개월</b></li></ol><p class="nt" id="dnote"></p></div></div></section>
<section class="band"><div class="w"><h2>어떤 상황이신가요?</h2><p class="lead">가까운 상황을 고르면 짧은 답변과 자세한 설명을 함께 볼 수 있습니다.</p><ul class="topics">'''+''.join(f'<li><a href="{s}.html"><strong>{t}</strong>{d}</a></li>' for s,t,d in [
('inheritance-tax','가족이 돌아가셔서 상속세를 신고해야 합니다','신고기한, 공제, 나누어 내는 방법'),('gift-tax','자녀나 배우자에게 재산을 주려고 합니다','증여재산공제와 혼인·출산 공제'),
('gift-vs-inheritance','미리 증여할지 상속까지 기다릴지 고민입니다','세율, 취득세, 10년 합산 비교'),('property-valuation','부동산을 얼마로 신고해야 할지 모르겠습니다','시가, 공시가격, 감정평가'),
('family-transfer','전세를 낀 집을 넘기거나 싸게 팔려고 합니다','부담부증여와 가족 간 매매'),('business-succession','회사를 자녀에게 물려주려고 합니다','가업상속공제와 증여특례'),
('documents','무엇부터 준비해야 할지 모르겠습니다','상속 순서와 서류 목록'),('tax-law-2027','2027년에 세법이 어떻게 바뀌는지 궁금합니다','바뀌는 것과 그대로인 것')])+'''</ul></div></section>
<section class="band p"><div class="w"><h2>세금 없이 물려줄 수 있는 금액</h2><p class="lead">2027년에도 그대로 적용되는 기준입니다. 이 금액을 넘으면 넘은 부분에 10%부터 50%까지 세율을 적용합니다.</p><div class="nums"><div><h3>상속할 때</h3><ul class="bars"><li><span>배우자와 자녀</span><div><i style="width:62.0%"></i><b>10억 원</b></div></li><li><span>자녀만</span><div><i style="width:31.0%"></i><b>5억 원</b></div></li></ul><p class="nt">일괄공제와 배우자공제 최소액 기준입니다. 사전증여가 있거나 배우자가 단독으로 상속받으면 달라집니다.</p></div><div><h3>10년 동안 증여할 때</h3><ul class="bars"><li><span>배우자</span><div><i style="width:37.2%"></i><b>6억 원</b></div></li><li><span>성인 자녀, 혼인·출산</span><div><i style="width:9.3%"></i><b>1억 5,000만 원</b></div></li><li><span>성인 자녀</span><div><i style="width:3.1%"></i><b>5,000만 원</b></div></li><li><span>미성년 자녀</span><div><i style="width:1.2%"></i><b>2,000만 원</b></div></li></ul><p class="nt">혼인·출산 공제 1억 원은 평생 한 번의 한도입니다.</p></div></div><p style="margin:32px 0 0"><a class="btn" href="calculator.html">내 예상 세액 계산하기</a></p></div></section>
<section class="band"><div class="w ab"><img src="profile.jpg" width="540" height="620" alt="신우세무회계사무소 임광준 세무사" loading="lazy"><div><h2>임광준 세무사</h2><p>15년 이상의 세무 실무 경험을 바탕으로 상속세, 증여세, 양도소득세를 상담합니다. 부동산과 비상장주식 평가, 가업승계, 세무조사 대응까지 이어서 검토하며, 감정평가법인과 법무사 등 필요한 전문가와 함께 진행합니다.</p><p>국세청 국세상담센터 운영심의회 위원, 세무서 국세심사위원회 위원, 서울시립대학교 세무학과 멘토세무사 등의 활동을 해 왔습니다.</p><p style="margin:0"><a href="about.html">약력과 사무소 안내</a><br><a href="https://www.swtax.co.kr/">신우세무회계사무소 메인 홈페이지</a></p></div></div></section>'''
FAQ=[('상속세',[('상속세는 언제까지 신고하나요?','사망일이 속한 달의 말일부터 6개월 이내입니다. <a href="inheritance-tax.html">상속세 안내</a>에서 계산 순서까지 볼 수 있습니다.'),
('상속재산이 얼마부터 상속세가 나오나요?','사전증여가 없다면 배우자와 자녀가 있을 때 대체로 10억 원, 자녀만 있을 때 5억 원을 넘는 경우부터 상속세를 검토합니다. 배우자가 단독으로 상속받으면 일괄공제를 선택할 수 없어 기준이 달라집니다.'),
('상속세는 누가 내나요?','상속인과 유언으로 재산을 받은 사람이 각자 받은 비율대로 냅니다. 한 사람이 내지 않으면 다른 상속인이 자기가 받은 재산 한도에서 함께 책임집니다.'),
('사망보험금에도 상속세가 붙나요?','돌아가신 분이 보험료를 냈다면 상속재산으로 봅니다. 상속인이 자기 돈으로 보험료를 냈다면 상속재산에 포함하지 않습니다.')]),
('증여세',[('증여세는 누가 내나요?','재산을 받은 사람이 냅니다. 부모가 대신 내주면 그 세금도 증여로 봅니다.'),
('자녀에게 증여세 없이 얼마까지 줄 수 있나요?','10년간 성인 자녀 5,000만 원, 미성년 자녀 2,000만 원까지입니다. 혼인·출산 요건을 갖추면 1억 원을 더합니다. <a href="gift-tax.html">증여세 안내</a>에 요건이 있습니다.'),
('축의금에도 증여세가 붙나요?','사회 통념에 맞는 축의금은 과세하지 않습니다. 다만 부모 손님이 낸 축의금을 자녀가 집을 사는 데 쓰면 부모가 증여한 것으로 볼 수 있습니다.'),
('주식을 증여하면 가격은 어떻게 정하나요?','상장주식은 증여일 전후 2개월씩 총 4개월 종가의 평균으로 평가합니다. 비상장주식은 시가가 없으면 순손익가치와 순자산가치를 가중평균합니다.')]),
('상담과 신고 대행',[('상담 전에 무엇을 준비하면 되나요?','재산 목록, 가족관계, 10년 안에 증여한 내역이 있으면 충분합니다. 부동산은 주소만 있어도 검토를 시작할 수 있습니다. <a href="documents.html">준비서류 목록</a>도 참고하세요.'),
('상담은 어떻게 신청하나요?','<a href="contact.html">상담 신청서</a>를 남기거나 02-792-3579로 전화하시면 됩니다. 상담 시간은 평일 오전 9시 30분부터 오후 5시 30분까지입니다.'),
('상담료가 있나요?','상담 내용에 따라 상담료가 발생할 수 있습니다. 신청하실 때 먼저 안내해 드립니다.'),
('사무소에서 멀리 살아도 맡길 수 있나요?','전화, 카카오톡, 온라인 신청으로 상담할 수 있고, 상속세와 증여세는 전자신고가 가능합니다.')])]
faqmain=ph('자주 묻는 질문','상속세·증여세 자주 묻는 질문')+'<div class="w" style="padding-block:4px 64px;max-width:860px"><article class="faq">'+''.join(f'<section><h2>{t}</h2>{det(l)}</section>' for t,l in FAQ)+'</article></div>'+CTA
CAR=[('국세청·세무서',['국세청 국세상담센터 운영심의회 위원','국세청 국민정책참여단 정책혁신 위원','세무서 국세심사위원회 위원','세무서 민생지원소통추진단 외부위원']),('납세자 권익 보호',['국세청 바른세금지킴이 위원','세무서 납세자보호위원회 위원','세무서 영세납세지원단 나눔세무사','국선세무대리인']),('서울시·지방자치단체',['서울시 시민감사옴부즈만위원회 시민참여옴부즈만','구청 결산검사위원','구청 공유재산심의위원회 위원','구청 금고선정위원회 위원','구청 통합재정안정화기금 운용심의위원회 위원']),('세무 전문 활동',['서울시립대학교 세무학과 멘토세무사','서울신용보증재단 자문세무사','용산지역세무사회 간사'])]
about=ph('세무사 소개','상속세·증여세를 상담하는 임광준 세무사',False)+'<div class="w" style="padding-block:48px 64px"><div class="ab" style="align-items:start"><img src="profile.jpg" width="540" height="620" alt="임광준 세무사"><article><p style="font-size:19px">신우(信友)는 믿을 수 있는 벗이라는 뜻입니다. 임광준 세무사는 15년 이상의 세무 실무 경험을 바탕으로 상속세, 증여세, 양도소득세 등 재산과 관련된 세금을 상담합니다.</p>'+''.join(f'<h3>{t}</h3>{U(*l)}' for t,l in CAR)+T('사무소 안내',['항목','내용'],[['상호','신우세무회계사무소'],['주소','서울특별시 용산구 새창로 217, 1303호(한강로2가, 토투밸리)'],['전화','02-792-3579'],['팩스','0508-118-1179'],['이메일','wetax77@naver.com'],['상담 시간','평일 09:30~17:30, 점심 12:00~13:00, 주말·공휴일 휴무'],['대표 홈페이지','<a href="https://www.swtax.co.kr/">www.swtax.co.kr</a>']]).replace('<div class="sc"','<div style="height:28px"></div><div class="sc"')+'</article></div></div>'+CTA
contact=ph('상담 신청','상속세·증여세 상담 신청',False)+f'''<div class="w doc"><div><p>아래 내용을 남겨 주시면 확인 후 연락드립니다. 급하시면 <a href="tel:{TEL}">{TEL}</a>로 전화해 주세요. 상담 내용에 따라 상담료가 발생할 수 있습니다.</p>
<form id="aform" novalidate><label for="category">상담 분야<select id="category" name="category"><option value="">선택해 주세요</option><option>상속세 신고</option><option>증여세 신고·증여 계획</option><option>사전증여와 상속 비교</option><option>부동산 평가·감정평가</option><option>부담부증여·가족 간 매매</option><option>가업승계·비상장주식</option><option>세무조사·조세불복</option><option>기타</option></select></label>
<label for="name">성함<input id="name" name="name" autocomplete="name" maxlength="40"></label><label for="phone">연락처<input id="phone" name="phone" type="tel" autocomplete="tel" placeholder="010-1234-5678"></label><label for="email">이메일 (선택)<input id="email" name="email" type="email" autocomplete="email"></label>
<label for="message">상담 내용 (선택)<textarea id="message" name="message" rows="5" maxlength="2000" placeholder="예) 아버지가 10월에 돌아가셨고 아파트 한 채와 예금이 있습니다."></textarea><span class="hint">주민등록번호나 계좌번호는 적지 마세요.</span></label><input name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px">
<div class="consent" tabindex="0"><strong>개인정보 수집·이용 안내</strong><br>수집·이용 목적: 세무 상담 신청 접수, 상담 일정 안내 및 회신<br>수집 항목: 상담분야, 상담내용, 성함, 연락처, 이메일(선택)<br>보유 및 이용 기간: 상담 종료 후 1년간 보관하며, 기간이 지나면 지체 없이 파기합니다. 다만 관계 법령에 따라 보존해야 하는 경우에는 해당 기간 동안 보관합니다.<br>동의를 거부할 권리가 있으며, 거부하시면 온라인 상담 신청이 제한됩니다. 이 경우 전화로 문의해 주세요.</div>
<label for="consent"><input type="checkbox" id="consent" name="consent">위 개인정보 수집·이용에 동의합니다. (필수)</label><p class="err" id="aerr" role="alert" hidden></p><button class="btn" id="asub">상담 신청하기</button></form><div id="adone" class="ans" tabindex="-1" hidden><strong>상담 신청이 접수되었습니다</strong><p>확인 후 남겨 주신 연락처로 연락드리겠습니다.</p></div></div>
<aside><h3 style="margin-top:0">다른 방법으로 문의</h3><p>전화 <a href="tel:{TEL}">{TEL}</a><br><a href="{KA}">카카오톡 채널</a><br><a href="mailto:wetax77@naver.com">wetax77@naver.com</a></p><p>평일 09:30~17:30<br>점심 12:00~13:00</p><p>서울특별시 용산구 새창로 217, 1303호 (한강로2가, 토투밸리)</p></aside></div>'''
HD='상속세·증여세 신고기한과 예상 세액을 바로 확인하세요. 상속공제, 증여재산공제, 부동산 평가, 가업승계, 2027년 개정 세법을 임광준 세무사 사무소가 쉽게 설명합니다.'
R={'index':page('index','신우 상속증여센터 | 상속세·증여세 신고 상담, 세무사 임광준',HD,HOME+CTA,[OFF,PER,SITE,{"@type":"WebPage","url":BASE+"/","name":"상속세·증여세 상담과 신고","about":["상속세","증여세"],"dateModified":DATE,"isPartOf":{"@id":SITE["@id"]}}])}
for p in PAGES:R[p['slug']]=article(p)
R['faq']=page('faq','상속세·증여세 자주 묻는 질문 12가지','상속세는 얼마부터 나오는지, 증여세는 누가 내는지, 사망보험금과 축의금도 과세되는지, 상담 전에 무엇을 준비하는지 자주 묻는 질문에 답합니다.',faqmain,[OFF,PER,SITE,bc('자주 묻는 질문','faq'),qa([x for _,l in FAQ for x in l])])
R['about']=page('about','임광준 세무사 소개 | 상속세·증여세 상담','신우세무회계사무소 임광준 세무사의 약력과 활동, 사무소 위치와 상담 시간을 안내합니다. 15년 이상의 세무 실무 경험으로 상속·증여·양도세를 상담합니다.',about,[OFF,PER,SITE,bc('세무사 소개','about'),{"@type":"ProfilePage","url":url('about'),"mainEntity":{"@id":PER["@id"]}}])
R['contact']=page('contact','상속세·증여세 세무사 상담 신청','상속세 신고, 증여 계획, 부동산 평가, 가업승계 상담을 온라인으로 신청하세요. 전화 02-792-3579, 평일 오전 9시 30분부터 오후 5시 30분까지 상담합니다.',contact,[OFF,SITE,bc('상담 신청','contact'),{"@type":"ContactPage","url":url('contact')}])
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
w=lambda n,s:open(f'{OUT}/{n}','w',encoding='utf-8').write(s)
for k,v in R.items():w(k+'.html',v)
nf=page('404','페이지를 찾을 수 없습니다','주소가 바뀌었거나 없는 페이지입니다.',ph('안내','페이지를 찾을 수 없습니다',False)+'<div class="w" style="padding-block:40px 80px"><p>주소가 바뀌었거나 없는 페이지입니다.</p><a class="btn" href="/">처음 화면으로 가기</a></div>',[SITE],'noindex')
w('404.html',re.sub(r'(href|src)="(?!https?:|/|#|tel:|mailto:)([^"]+)"',r'\1="/\2"',nf))
for f in('style.css','app.js'):shutil.copy(f,OUT)
w('favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="10" fill="#4a1f35"/><path d="M32 12v14M32 26H16v12M32 26h16v12M32 26v12" fill="none" stroke="#fff" stroke-width="4"/><g fill="#e0a63a"><circle cx="32" cy="14" r="7"/></g><g fill="#fff"><circle cx="16" cy="44" r="6"/><circle cx="32" cy="44" r="6"/><circle cx="48" cy="44" r="6"/></g></svg>')
from PIL import Image
im=Image.open(SRC+'profile.jpg').convert('RGB').crop((60,60,680,772));im.resize((540,620),Image.LANCZOS).save(OUT+'/profile.jpg',quality=84,optimize=True)
w('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{url(k)}</loc><lastmod>{DATE}</lastmod></url>\n' for k in R)+'</urlset>\n')
w('robots.txt','User-agent: *\nAllow: /\n\n# 검색·AI 크롤러 명시 허용\n'+''.join(f'User-agent: {b}\nAllow: /\n\n' for b in 'Googlebot Google-Extended Bingbot Yeti Daum OAI-SearchBot ChatGPT-User GPTBot PerplexityBot ClaudeBot Claude-SearchBot'.split())+f'Sitemap: {BASE}/sitemap.xml\n')
w('llms.txt',f'# {NAME}\n\n> 신우세무회계사무소(세무사 임광준)가 운영하는 상속세·증여세 안내 사이트입니다. {DK} 세법 기준이며 신고기한, 공제, 세율, 부동산 평가, 가업승계를 다룹니다.\n\n- 전화: {TEL}\n- 주소: 서울특별시 용산구 새창로 217, 1303호(한강로2가, 토투밸리)\n- 상담 시간: 평일 09:30~17:30\n\n## 안내 글\n'+''.join(f'- [{p["menu"]}]({url(p["slug"])}): {p["answer"] or p["desc"]}\n' for p in PAGES)+f'\n## 기타\n- [자주 묻는 질문]({url("faq")})\n- [세무사 소개]({url("about")})\n- [상담 신청]({url("contact")})\n- [사무소 대표 홈페이지](https://www.swtax.co.kr/)\n')
w('.nojekyll','')
if BASE.split('//')[1].count('github.io')==0:w('CNAME',BASE.split('//')[1]+'\n')
# ---- 미리보기(한 파일)
import base64
views=''.join(f'<div data-v="{k}"{"" if k=="index" else " hidden"}>'+re.search(r'<main id="main">(.*)</main>',v,re.S)[1]+'</div>' for k,v in R.items())
pv=header('')+'<main id="main">'+views+'</main>'+FOOT
pv=re.sub(r'href="([a-z0-9-]+)\.html"',lambda m:f'href="#{m[1] if m[1]!="contact" else "consult"}"',pv).replace('profile.jpg','data:image/jpeg;base64,'+base64.b64encode(open(OUT+'/profile.jpg','rb').read()).decode())
rt='''window.__preview=1;(()=>{const vs=[...document.querySelectorAll('[data-v]')];function r(){let h=location.hash.slice(1);if(h==='main')return;const el=h&&document.getElementById(h),k=el&&el.closest('[data-v]')?el.closest('[data-v]').dataset.v:h==='consult'?'contact':h;const t=vs.find(v=>v.dataset.v===k)||vs[0];vs.forEach(v=>v.hidden=v!==t);document.querySelectorAll('.top nav a').forEach(a=>{a.getAttribute('href')==='#'+(k==='contact'?'consult':k)?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current')});document.getElementById('nav').classList.remove('on');el&&el.closest('[data-v]')?el.scrollIntoView():scrollTo(0,0)}addEventListener('hashchange',r);r()})();'''
open('../preview.html','w',encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>신우 상속증여센터</title><meta name="claude:search" content="상속세와 증여세 안내 사이트의 전체 미리보기입니다. 신고기한 확인, 상속세·증여세 계산기, 공제와 세율 안내, 가업승계, 자주 묻는 질문, 상담 신청 화면을 볼 수 있습니다. 자주색과 흰색 바탕의 세무 홈페이지입니다."><meta name="viewport" content="width=device-width,initial-scale=1">{FONT}<style>{open("style.css").read()}</style></head><body>{pv}<script>{rt}</script><script>{open("app.js").read()}</script></body></html>')
