(function(){
const $=i=>document.getElementById(i), won=n=>Math.round(n).toLocaleString('ko-KR')+'원';
// 메뉴
const mb=$('mb'),nav=$('nav');
if(mb)mb.addEventListener('click',()=>{const o=nav.classList.toggle('on');mb.setAttribute('aria-expanded',o)});
// 날짜: 말일 기준 계산
const day=['일','월','화','수','목','금','토'];
const endOf=(d,m)=>new Date(d.getFullYear(),d.getMonth()+m+1,0);
function addM(d,m){const last=new Date(d.getFullYear(),d.getMonth()+m+1,0).getDate();return new Date(d.getFullYear(),d.getMonth()+m,Math.min(d.getDate(),last))}
const fmt=d=>d.getFullYear()+'. '+(d.getMonth()+1)+'. '+d.getDate()+'. ('+day[d.getDay()]+')';
function deadlines(){
  const v=$('ddate').value,p=v.split('-').map(Number),d=new Date(p[0],p[1]-1,p[2]),g=document.querySelector('[name=dk]:checked').value==='g';
  $('dlab').textContent=g?'증여받은 날':'돌아가신 날';
  const ok=p.length===3&&!isNaN(d)&&p[0]>1950;
  const rows=g?[['증여세 신고·납부',3,1,1],['취득세 신고·납부 (부동산)',3,1,0]]
   :[['사망신고',1,0,0],['상속포기·한정승인 신청',3,0,0],['상속세 신고·납부',6,1,1],['취득세 신고·납부 (부동산)',6,1,0],['배우자 상속재산 분할',15,1,0]];
  $('dout').innerHTML=rows.map(r=>'<li'+(r[3]?' class="k"':'')+'><span>'+r[0]+'</span><b>'+(ok?fmt(r[2]?endOf(d,r[1]):addM(d,r[1])):'날짜를 선택하세요')+'</b></li>').join('');
  $('dnote').textContent=g?'부동산은 등기접수일, 현금은 받은 날을 기준으로 넣으세요. 기한이 주말·공휴일이면 다음 평일까지입니다.':'사망신고와 상속포기는 사망 사실을 당일에 안 경우입니다. 기한이 주말·공휴일이면 다음 평일까지입니다.';
}
if($('ddate')){
  if(!$('ddate').value){const n=new Date();$('ddate').value=n.getFullYear()+'-'+String(n.getMonth()+1).padStart(2,'0')+'-'+String(n.getDate()).padStart(2,'0')}
  $('ddate').addEventListener('input',deadlines);document.querySelectorAll('[name=dk]').forEach(e=>e.addEventListener('change',deadlines));deadlines();
}
// 세율
const E=1e8;
function tax(b){return b<=E?b*.1:b<=5*E?b*.2-.1*E:b<=10*E?b*.3-.6*E:b<=30*E?b*.4-1.6*E:b*.5-4.6*E}
const num=i=>+($(i).value.replace(/[^\d]/g,''))||0;
function kor(n){if(!n)return'';const e=Math.floor(n/E),m=Math.floor(n%E/1e4),r=n%1e4;return (e?e.toLocaleString()+'억 ':'')+(m?m.toLocaleString()+'만 ':'')+(r?r.toLocaleString():'')+'원'}
const row=(a,b)=>'<div><dt>'+a+'</dt><dd>'+b+'</dd></div>';
// 상속세: 사전증여·동거주택·가업 공제는 반영하지 않음
function inh(a){
  const net=Math.max(0,a.asset-a.debt),share=a.sp?(a.ch?1.5/(1.5+a.ch):1):0;
  const spd=a.sp?Math.max(5*E,Math.min(a.spGet,net*share,30*E)):0;
  const per=(a.sp&&!a.ch)?2*E:Math.max(5*E,2*E+a.ch*.5*E);
  const f=a.fin<=.2*E?a.fin:Math.min(2*E,Math.max(.2*E,a.fin*.2));
  const ded=Math.min(net,spd+per+f),base=net-ded,t=base<5e5?0:tax(base);
  return{net,spd,per,f,ded,base,t,pay:t*.97,share};
}
function gift(a){
  const D={sp:6*E,ad:.5*E,mi:.2*E,gc:.5*E,gm:.2*E,pa:.5*E,re:.1*E,no:0}[a.rel],par=/ad|mi|gc|gm/.test(a.rel);
  const M=a.ma&&par?E:0,tot=a.amt+a.prev,b0=Math.max(0,a.prev-D),ded=Math.min(tot,D+M),base=tot-ded;
  const gs=/gc|gm/.test(a.rel),k=gs?(a.rel==='gm'&&tot>20*E?1.4:1.3):1,t=base<5e5?0:tax(base)*k,pt=b0<5e5?0:tax(b0)*(gs?1.3:1);
  return{ded,base,t,pt,pay:Math.max(0,t-pt)*.97,par};
}
window.__calc={inh,gift,tax};
if($('iasset')){
  const go=()=>{
    $('ispw').hidden=!$('isp').checked;
    const a={asset:num('iasset'),debt:num('idebt'),sp:$('isp').checked,ch:Math.min(20,num('ich')),spGet:num('ispget'),fin:num('ifin')},r=inh(a);
    $('ibig').textContent='약 '+won(r.pay);
    $('irows').innerHTML=row('과세가액',won(r.net))+row(a.sp&&!a.ch?'기초공제':'일괄공제 등',won(r.per))+(a.sp?row('배우자공제',won(r.spd)):'')+row('금융재산공제',won(r.f))+row('과세표준',won(r.base))+row('산출세액',won(r.t))+row('신고세액공제 3%','−'+won(r.t*.03));
    const h=gift({amt:num('gamt'),prev:num('gprev'),rel:$('grel').value,ma:$('gma').checked});
    $('gmaw').hidden=!h.par;
    $('gbig').textContent='약 '+won(h.pay);
    $('grows').innerHTML=row('10년 합산 증여액',won(num('gamt')+num('gprev')))+row('증여재산공제',won(h.ded))+row('과세표준',won(h.base))+row('산출세액',won(h.t))+(h.pt?row('기존 증여분 세액','−'+won(h.pt)):'')+row('신고세액공제 3%','−'+won(Math.max(0,h.t-h.pt)*.03));
  };
  document.querySelectorAll('.calc input,.calc select').forEach(e=>e.addEventListener('input',()=>{
    if(e.dataset.w!==undefined){const n=+e.value.replace(/\D/g,'').slice(0,13);e.value=n?n.toLocaleString('ko-KR'):'';e.parentNode.querySelector('.hint').textContent=kor(n)}go()}));
  document.querySelectorAll('[data-w]').forEach(e=>{e.parentNode.querySelector('.hint').textContent=kor(+e.value.replace(/\D/g,''))});
  document.querySelectorAll('.calc').forEach(f=>f.addEventListener('submit',e=>e.preventDefault()));go();
}
// 상담 신청
const form=$('aform');
if(form){
  const f=form.elements,err=$('aerr'),sub=$('asub');
  f.phone.addEventListener('input',()=>{let v=f.phone.value;
    if(/^\s*\+/.test(v)){f.phone.value='+'+v.replace(/[^\d\s\-().]/g,'').trimStart().slice(0,24);return}
    const d=v.replace(/\D/g,'').slice(0,11),a=d.startsWith('02')?2:3;
    f.phone.value=d.length<=a?d:d.length<=a+4?d.slice(0,a)+'-'+d.slice(a):d.slice(0,a)+'-'+d.slice(a,-4)+'-'+d.slice(-4)});
  const bad=(m,e)=>{err.textContent=m;err.hidden=false;e&&e.focus()};
  form.addEventListener('submit',e=>{e.preventDefault();
    const tel=f.phone.value.trim(),dg=tel.replace(/\D/g,''),em=f.email.value.trim();
    if(!f.category.value)return bad('상담 분야를 선택해 주세요.',f.category);
    if(!f.name.value.trim())return bad('성함을 입력해 주세요.',f.name);
    if(tel[0]==='+'?(dg.length<8||dg.length>15):!/^0\d{8,10}$/.test(dg))return bad('연락처를 정확히 입력해 주세요. 예: 010-1234-5678',f.phone);
    if(em&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em))return bad('이메일 형식을 확인해 주세요.',f.email);
    if(!f.consent.checked)return bad('개인정보 수집·이용에 동의해 주세요.',f.consent);
    if(window.__preview)return bad('미리보기 화면이라 전송되지 않습니다. 사이트를 게시하면 이 버튼으로 접수됩니다.');
    err.hidden=true;sub.disabled=true;sub.textContent='전송 중…';
    const c=f.category.value,data={access_key:'fa2c2ce3-1f67-400d-8c88-c8a3322038f7',subject:'[상속증여 사이트 상담신청] '+c+' - '+f.name.value.trim(),from_name:'신우 상속·증여세 사이트','상담 분야':c,'성함':f.name.value.trim(),'연락처':tel,'신청자 이메일':em||'(입력 없음)','상담 내용':f.message.value.trim()||'(입력 없음)','개인정보 수집·이용 동의':'동의함','접수 시각':new Date().toLocaleString('ko-KR',{timeZone:'Asia/Seoul'}),botcheck:f.website.value};
    if(em)data.email=em;
    const ac=new AbortController(),t=setTimeout(()=>ac.abort(),20000);
    fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(data),signal:ac.signal}).then(r=>r.json()).then(j=>{if(!j.success)throw 0;form.reset();form.hidden=true;$('adone').hidden=false;$('adone').focus()})
    .catch(()=>{sub.disabled=false;sub.textContent='상담 신청하기';bad('전송하지 못했습니다. 잠시 후 다시 시도하거나 02-792-3579로 전화해 주세요.')}).finally(()=>clearTimeout(t))});
}
})();
