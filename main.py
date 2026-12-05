import os
from datetime import datetime, date, timedelta

import pandas as pd
import requests
import yfinance as yf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

app = FastAPI(title="Finans Takip API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

PERIYOT = {"1g": "5d", "1h": "1mo", "1a": "1mo", "3a": "3mo", "1y": "1y"}
SON_GUN = {"1g": 2, "1h": 6}

SAYFA = r"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Finans Takip</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,Helvetica,Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:14px}
h1{font-size:22px;margin:6px 0 14px;text-align:center}
.tabs{display:flex;gap:8px;margin-bottom:12px}
.tab{flex:1;padding:12px 4px;border-radius:12px;border:1px solid #334155;background:#1e293b;color:#cbd5e1;font-size:15px}
.tab.on{background:#2563eb;color:#fff;border-color:#2563eb}
.kutu{position:relative;margin-bottom:12px}
input{width:100%;padding:14px;border-radius:12px;border:1px solid #475569;background:#1e293b;color:#fff;font-size:16px}
#menu{display:none;position:absolute;left:0;right:0;top:54px;z-index:5;background:#1e293b;border:1px solid #475569;border-radius:12px;max-height:260px;overflow-y:auto}
.item{padding:13px 14px;border-bottom:1px solid #334155;font-size:15px}
#donemler{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.d{padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#1e293b;color:#cbd5e1;font-size:14px}
.d.on{background:#2563eb;color:#fff;border-color:#2563eb}
.baslik{background:#1d4ed8;border-radius:12px;padding:12px 14px;margin-bottom:12px;font-size:17px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
.kart{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:12px}
.kart small{color:#94a3b8;display:block;margin-bottom:4px}
.kart b{font-size:19px}
.yesil{color:#4ade80}.kirmizi{color:#f87171}
.panel{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:12px;margin-bottom:12px}
.mut{color:#94a3b8;font-size:13px}
.uyari{background:#7f1d1d;border-radius:12px;padding:12px;margin-bottom:12px}
.not{background:#78350f;border-radius:12px;padding:12px;font-size:13px;margin-top:8px}
</style></head><body>
<h1>Finans Takip</h1>
<div class="tabs">
<button class="tab on" data-t="hisse">Hisse (BIST)</button>
<button class="tab" data-t="doviz">Döviz</button>
<button class="tab" data-t="altin">Altın</button>
</div>
<div class="kutu"><input id="ara" placeholder="Hisse ara (örn: THYAO)" autocomplete="off"><div id="menu"></div></div>
<div id="donemler">
<button class="d" data-d="1g">1 Gün</button>
<button class="d" data-d="1h">1 Hafta</button>
<button class="d on" data-d="1a">1 Ay</button>
<button class="d" data-d="3a">3 Ay</button>
<button class="d" data-d="1y">1 Yıl</button>
</div>
<div id="sonuc"><p class="mut">Yukarıdan bir hisse arayın veya seçin.</p></div>
<script>
const HISSELER="THYAO|Türk Hava Yolları;GARAN|Garanti BBVA;AKBNK|Akbank;ASELS|Aselsan;BIMAS|BİM Mağazalar;EREGL|Ereğli Demir Çelik;KCHOL|Koç Holding;SAHOL|Sabancı Holding;TUPRS|Tüpraş;SISE|Şişecam;PGSUS|Pegasus;TCELL|Turkcell;YKBNK|Yapı Kredi;ISCTR|İş Bankası C;FROTO|Ford Otosan;ARCLK|Arçelik;TOASO|Tofaş;HEKTS|Hektaş;KOZAL|Koza Altın;VAKBN|VakıfBank;HALKB|Halkbank;ISGYO|İş GYO;ISMEN|İş Yatırım Menkul;TTKOM|Türk Telekom;OTKAR|Otokar;TTRAK|Türk Traktör;ENKAI|Enka İnşaat;ULKER|Ülker Bisküvi;MGROS|Migros;SOKM|Şok Marketler;TAVHL|TAV Havalimanları;DOAS|Doğuş Otomotiv;CCOLA|Coca-Cola İçecek;AEFES|Anadolu Efes;KOZAA|Koza Anadolu Metal;VESTL|Vestel;VESBE|Vestel Beyaz Eşya;ALARK|Alarko Holding;AKSA|Aksa Akrilik;AKSEN|Aksa Enerji;AGHOL|AG Anadolu Grubu;ASTOR|Astor Enerji;BRSAN|Borusan Boru;BRYAT|Borusan Yatırım;CIMSA|Çimsa;CANTE|Çan2 Termik;DOHOL|Doğan Holding;ECILC|Eczacıbaşı İlaç;EKGYO|Emlak Konut GYO;ENJSA|Enerjisa;EUPWR|Europower Enerji;GUBRF|Gübre Fabrikaları;GESAN|Girişim Elektrik;GWIND|Galata Wind;IPEKE|İpek Doğal Enerji;KARSN|Karsan Otomotiv;KONTR|Kontrolmatik;KORDS|Kordsa Teknik;MAVI|Mavi Giyim;MPARK|MLP Sağlık;ODAS|Odaş Elektrik;OYAKC|Oyak Çimento;PETKM|Petkim;PENTA|Penta Teknoloji;QUAGR|QUA Granite;REEDR|Reeder Teknoloji;SASA|Sasa Polyester;SMRTG|Smart Güneş Enerjisi;TABGD|Tab Gıda;TATEN|Tatenerji;TKFEN|Tekfen Holding;TSKB|TSKB;TURSG|Türkiye Sigorta;ZOREN|Zorlu Enerji;YEOTK|Yeo Teknoloji;BTCIM|Batı Çimento;SKBNK|Şekerbank;SARKY|Sarkuysan".split(";").map(s=>{const p=s.split("|");return {k:p[0],a:p[1]}});
const DOVIZ=[["USD","Amerikan Doları"],["EUR","Euro"],["GBP","İngiliz Sterlini"],["CHF","İsviçre Frangı"],["JPY","Japon Yeni"]].map(x=>({k:x[0],a:x[1]}));
const ALTIN=[["gram","Gram Altın"],["ceyrek","Çeyrek Altın"],["yarim","Yarım Altın"],["tam","Tam Altın"],["ons","Ons Altın (USD)"]].map(x=>({k:x[0],a:x[1]}));
let sekme="hisse",donem="1a",secili=null;
const $=id=>document.getElementById(id);
const fmt=(n,d=2)=>Number(n).toLocaleString("tr-TR",{minimumFractionDigits:d,maximumFractionDigits:d});

function liste(){return sekme==="hisse"?HISSELER:sekme==="doviz"?DOVIZ:ALTIN;}
function menuCiz(q){
  q=(q||"").toLocaleUpperCase("tr-TR");
  const l=liste().filter(x=>x.k.toUpperCase().includes(q)||x.a.toLocaleUpperCase("tr-TR").includes(q));
  $("menu").innerHTML=l.length?l.map(x=>`<div class="item" data-k="${x.k}"><b>${x.k}</b> — ${x.a}</div>`).join(""):"<div class='item'>Sonuç bulunamadı</div>";
}
function sekmeDegistir(t){
  sekme=t;secili=null;
  document.querySelectorAll(".tab").forEach(b=>b.classList.toggle("on",b.dataset.t===t));
  $("ara").value="";
  $("ara").placeholder=t==="hisse"?"Hisse ara (örn: THYAO)":t==="doviz"?"Döviz seç":"Altın seç";
  $("donemler").style.display=t==="hisse"?"flex":"none";
  $("sonuc").innerHTML="<p class='mut'>Yukarıdan seçim yapın.</p>";
  $("menu").style.display="none";
}
function rsiHesapla(c){
  const n=Math.min(14,c.length-1);if(n<1)return null;
  let k=0,z=0;
  for(let i=c.length-n;i<c.length;i++){const f=c[i]-c[i-1];if(f>0)k+=f;else z-=f;}
  if(z===0)return 100;
  return 100-100/(1+(k/n)/(z/n));
}
function grafik(v){
  const W=340,H=160,p=6;
  const c=v.map(x=>x.kapanis);
  const mn=Math.min(...c),mx=Math.max(...c);
  const pts=c.map((y,i)=>(p+i*(W-2*p)/Math.max(1,c.length-1))+","+(H-p-(y-mn)/((mx-mn)||1)*(H-2*p))).join(" ");
  return `<svg viewBox="0 0 ${W} ${H}" width="100%"><polyline fill="none" stroke="#3b82f6" stroke-width="2" points="${pts}"/></svg>
  <div class="mut" style="display:flex;justify-content:space-between"><span>${v[0].tarih}</span><span>${v[v.length-1].tarih}</span></div>`;
}
function hisseGoster(d){
  const renk=d.degisim>=0?"yesil":"kirmizi";
  const isaret=d.degisim>=0?"▲":"▼";
  const c=d.tarihsel_veri.map(x=>x.kapanis);
  const rsi=rsiHesapla(c);
  const son7=c.slice(-7);
  const ma7=son7.reduce((a,b)=>a+b,0)/son7.length;
  const konum=d.en_yuksek===d.en_dusuk?50:(d.guncel_fiyat-d.en_dusuk)/(d.en_yuksek-d.en_dusuk)*100;
  let rsiYazi="Nötr bölge";
  if(rsi!==null&&rsi>=70)rsiYazi="Aşırı alım bölgesi";
  if(rsi!==null&&rsi<=30)rsiYazi="Aşırı satım bölgesi";
  $("sonuc").innerHTML=`
  <div class="baslik"><b>${d.sembol}</b> — ${secili.a}</div>
  <div class="grid">
   <div class="kart"><small>Güncel Fiyat</small><b>₺${fmt(d.guncel_fiyat)}</b><div class="${renk}">${isaret} %${fmt(d.degisim_yuzde)}</div></div>
   <div class="kart"><small>Açılış (dönem başı)</small><b>₺${fmt(d.acilis)}</b></div>
   <div class="kart"><small>Kapanış</small><b>₺${fmt(d.kapanis)}</b></div>
   <div class="kart"><small>Ortalama</small><b>₺${fmt(d.ortalama)}</b></div>
   <div class="kart"><small>En Yüksek</small><b>₺${fmt(d.en_yuksek)}</b></div>
   <div class="kart"><small>En Düşük</small><b>₺${fmt(d.en_dusuk)}</b></div>
  </div>
  <div class="panel"><b>Fiyat Grafiği</b>${grafik(d.tarihsel_veri)}</div>
  <div class="panel"><b>Teknik Göstergeler</b>
   <p>RSI: <b>${rsi===null?"-":fmt(rsi,1)}</b> — ${rsiYazi}</p>
   <p>Kısa vadeli trend: fiyat son 7 günlük ortalamanın <b>${d.guncel_fiyat>ma7?"üzerinde":"altında"}</b></p>
   <p>Dönem aralığındaki konum: <b>%${fmt(konum,0)}</b> <span class="mut">(0 = dip, 100 = zirve)</span></p>
   <div class="not">Bu göstergeler geçmiş fiyatlara dayanan istatistiklerdir, yatırım tavsiyesi değildir. RSI 70 üstü sık "pahalı", 30 altı sık "ucuz" diye yorumlanır, ama fiyatın bundan sonra ne yapacağını garanti etmez.</div>
  </div>
  <p class="mut">Veri Yahoo Finance'ten gelir, borsa verisi gecikmeli olabilir.</p>`;
}
function dovizGoster(d){
  let kur=d.kur,etiket=d.birim;
  if(d.kod==="JPY"){kur=kur*100;etiket="100 JPY/TRY";}
  $("sonuc").innerHTML=`
  <div class="baslik"><b>${d.kod}</b> — ${secili.a}</div>
  <div class="grid"><div class="kart"><small>${etiket}</small><b>₺${fmt(kur,4)}</b></div>
  <div class="kart"><small>Son güncelleme</small><b>${d.son_guncelleme}</b></div></div>
  <p class="mut">Kur günlük güncellenir, gün içi anlık oynamaz. Döviz için geçmiş grafiği henüz yok.</p>`;
}
function altinGoster(d){
  $("sonuc").innerHTML=`
  <div class="baslik"><b>${secili.a}</b></div>
  <div class="grid"><div class="kart"><small>Fiyat</small><b>${fmt(d.deger)} ${d.birim==="USD"?"$":"₺"}</b></div></div>`;
}
async function getir(){
  if(!secili)return;
  $("sonuc").innerHTML="<p class='mut'>Yükleniyor... İlk açılışta 30-60 saniye sürebilir.</p>";
  const url=sekme==="hisse"?`/api/hisse/${secili.k}?donem=${donem}`:sekme==="doviz"?`/api/doviz/${secili.k}`:`/api/altin/${secili.k}`;
  try{
    const r=await fetch(url);
    const d=await r.json();
    if(!r.ok){
      if(sekme==="altin"&&r.status===501)throw new Error("Altın verisi için goldapi.io API anahtarı gerekiyor. Anahtarı henüz eklemedik.");
      throw new Error(d.detail||"Bir hata oluştu");
    }
    if(sekme==="hisse")hisseGoster(d);else if(sekme==="doviz")dovizGoster(d);else altinGoster(d);
  }catch(e){
    $("sonuc").innerHTML=`<div class="uyari">${e.message}</div>`;
  }
}
document.querySelectorAll(".tab").forEach(b=>b.onclick=()=>sekmeDegistir(b.dataset.t));
document.querySelectorAll(".d").forEach(b=>b.onclick=()=>{
  donem=b.dataset.d;
  document.querySelectorAll(".d").forEach(x=>x.classList.toggle("on",x===b));
  getir();
});
$("ara").addEventListener("focus",()=>{menuCiz($("ara").value);$("menu").style.display="block";});
$("ara").addEventListener("input",()=>{menuCiz($("ara").value);$("menu").style.display="block";});
$("menu").addEventListener("click",e=>{
  const el=e.target.closest(".item");
  if(!el||!el.dataset.k)return;
  secili=liste().find(x=>x.k===el.dataset.k);
  $("ara").value=secili.k+" - "+secili.a;
  $("menu").style.display="none";
  getir();
});
</script><style>#gecmis{background:#1e293b!important;color:#e2e8f0!important;border-color:#334155!important}</style><script>(function(){function g(){var t=document.querySelector(".tab.on"),s=document.getElementById("gecmis");if(s)s.style.display=(t&&t.textContent.indexOf("Döviz")>=0)?"":"none";}document.querySelectorAll(".tab").forEach(function(b){b.addEventListener("click",function(){setTimeout(g,0)})});window.addEventListener("load",g);})();</script><section id="gecmis" style="max-width:720px;margin:24px auto;padding:16px;background:#fff;color:#111;border-radius:12px;border:1px solid #ddd">
<h2 style="margin:0 0 12px;font-size:18px">Döviz Geçmişi</h2>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
<select id="g-kod" style="padding:8px;border-radius:8px;border:1px solid #ccc;font-size:15px">
<option>USD</option><option>EUR</option><option>GBP</option><option>CHF</option><option>JPY</option>
</select>
<button data-p="haftalik" style="padding:8px 12px;border-radius:8px;border:1px solid #ccc;background:#fff;font-size:15px">Haftalık</button>
<button data-p="aylik" style="padding:8px 12px;border-radius:8px;border:1px solid #ccc;background:#fff;font-size:15px">Aylık</button>
<button data-p="yillik" style="padding:8px 12px;border-radius:8px;border:1px solid #ccc;background:#fff;font-size:15px">Yıllık</button>
</div>
<div id="g-kartlar" class="grid"></div>
<div id="g-ozet" style="font-size:15px;margin-bottom:8px"></div>
<div id="g-grafik"></div>
</section>
<script>
(function(){
var periyot="haftalik";
var kodSel=document.getElementById("g-kod");
var btns=document.querySelectorAll("#gecmis [data-p]");
var ozet=document.getElementById("g-ozet");
var graf=document.getElementById("g-grafik");

function secili(){
  btns.forEach(function(b){
    var a=b.getAttribute("data-p")===periyot;
    b.style.background=a?"#0d6efd":"#fff";
    b.style.color=a?"#fff":"#111";
  });
}

function ciz(d){
  var v=d.veri,W=680,H=260,L=56,R=12,T=14,B=30;
  var k=v.map(function(x){return x.kur});
  var min=Math.min.apply(null,k),max=Math.max.apply(null,k);
  if(min===max){min-=1;max+=1;}
  var n=Math.max(v.length-1,1);
  var pts=v.map(function(x,i){
    return [L+i*(W-L-R)/n, T+(1-(x.kur-min)/(max-min))*(H-T-B)];
  });
  var yol=pts.map(function(p,i){return (i?"L":"M")+p[0].toFixed(1)+" "+p[1].toFixed(1)}).join(" ");
  var renk=d.degisim>=0?"#16a34a":"#dc2626";
  var s='<svg viewBox="0 0 '+W+' '+H+'" style="width:100%;height:auto">';
  s+='<line x1="'+L+'" y1="'+T+'" x2="'+(W-R)+'" y2="'+T+'" stroke="#eee"/>';
  s+='<line x1="'+L+'" y1="'+(H-B)+'" x2="'+(W-R)+'" y2="'+(H-B)+'" stroke="#eee"/>';
  s+='<text x="'+(L-6)+'" y="'+(T+4)+'" text-anchor="end" font-size="12" fill="#666">'+max.toFixed(2)+'</text>';
  s+='<text x="'+(L-6)+'" y="'+(H-B+4)+'" text-anchor="end" font-size="12" fill="#666">'+min.toFixed(2)+'</text>';
  s+='<text x="'+L+'" y="'+(H-8)+'" font-size="12" fill="#666">'+v[0].tarih+'</text>';
  s+='<text x="'+(W-R)+'" y="'+(H-8)+'" text-anchor="end" font-size="12" fill="#666">'+v[v.length-1].tarih+'</text>';
  s+='<path d="'+yol+'" fill="none" stroke="'+renk+'" stroke-width="2.5" stroke-linejoin="round"/>';
  if(v.length<=40){
    pts.forEach(function(p,i){
      s+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="3.5" fill="'+renk+'"><title>'+v[i].tarih+': '+v[i].kur+'</title></circle>';
    });
  }
  s+='</svg>';
  graf.innerHTML=s;
  var y=d.degisim_yuzde;
  ozet.innerHTML='<b>'+d.birim+'</b>: '+d.baslangic_kur+' → <b>'+d.son_kur+'</b> <span style="color:'+renk+'">('+(y>=0?'+':'')+y+'%)</span>';

  var kc=document.getElementById("g-kartlar");
  var ort=k.reduce(function(a,b){return a+b;},0)/k.length;
  var rr=d.degisim>=0?"yesil":"kirmizi";
  function f(n){return Number(n).toLocaleString("tr-TR",{minimumFractionDigits:4,maximumFractionDigits:4});}
  function kart(e,x){return '<div class="kart"><small>'+e+'</small><b>₺'+f(x)+'</b></div>';}
  kc.innerHTML='<div class="kart"><small>Güncel Kur</small><b>₺'+f(d.son_kur)+'</b><div class="'+rr+'">'+(d.degisim>=0?'▲':'▼')+' %'+Math.abs(y).toFixed(2).replace(".",",")+'</div></div>'
   +kart('Açılış (dönem başı)',d.baslangic_kur)+kart('Kapanış',d.son_kur)+kart('Ortalama',ort)+kart('En Yüksek',Math.max.apply(null,k))+kart('En Düşük',Math.min.apply(null,k));
}

function yukle(){
  secili();
  ozet.textContent="Yükleniyor...";
  graf.innerHTML="";
  document.getElementById("g-kartlar").innerHTML="";
  fetch("/api/doviz/"+kodSel.value+"/gecmis?periyot="+periyot)
    .then(function(r){if(!r.ok)throw new Error("Hata "+r.status);return r.json()})
    .then(ciz)
    .catch(function(e){ozet.textContent="Veri alınamadı: "+e.message});
}

btns.forEach(function(b){
  b.addEventListener("click",function(){periyot=b.getAttribute("data-p");yukle()});
});
kodSel.addEventListener("change",yukle);
yukle();
})();
</script>
<section id="altingecmis" style="display:none;max-width:720px;margin:24px auto;padding:16px;background:#1e293b;color:#e2e8f0;border-radius:12px;border:1px solid #334155">
<h2 style="margin:0 0 12px;font-size:18px">Altın Geçmişi</h2>
<select id="a-tur" style="width:100%;padding:12px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;font-size:15px;margin-bottom:10px">
<option value="gram">Gram Altın</option><option value="ceyrek">Çeyrek Altın</option><option value="yarim">Yarım Altın</option><option value="tam">Tam Altın</option><option value="ons">Ons (USD)</option>
</select>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
<button data-p="1g" style="padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;font-size:14px">1 Gün</button>
<button data-p="1h" style="padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;font-size:14px">1 Hafta</button>
<button data-p="1a" style="padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;font-size:14px">1 Ay</button>
<button data-p="3a" style="padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;font-size:14px">3 Ay</button>
<button data-p="1y" style="padding:10px 14px;border-radius:10px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;font-size:14px">1 Yıl</button>
</div>
<div id="a-kartlar" class="grid"></div>
<div id="a-ozet" style="font-size:15px;margin-bottom:8px"></div>
<div id="a-grafik"></div>
<p style="color:#94a3b8;font-size:12px;margin:8px 0 0">Geçmiş veri, vadeli ons fiyatı ve USD/TRY kuruyla hesaplanır; piyasa/kuyumcu fiyatından farklı olabilir.</p>
</section>
<script>
(function(){
var sec=document.getElementById("altingecmis");
var turSel=document.getElementById("a-tur");
var btns=document.querySelectorAll("#altingecmis [data-p]");
var ozet=document.getElementById("a-ozet");
var graf=document.getElementById("a-grafik");
var periyot="1a",istek=0;

function fmt(n){return Number(n).toLocaleString("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2});}

function renkle(){
  btns.forEach(function(b){
    var a=b.getAttribute("data-p")===periyot;
    b.style.background=a?"#2563eb":"#0f172a";
    b.style.borderColor=a?"#2563eb":"#334155";
    b.style.color=a?"#fff":"#cbd5e1";
  });
}

function ciz(d){
  var v=d.veri,W=680,H=260,L=70,R=12,T=14,B=30;
  var k=v.map(function(x){return x.kur});
  var min=Math.min.apply(null,k),max=Math.max.apply(null,k);
  if(min===max){min-=1;max+=1;}
  var n=Math.max(v.length-1,1);
  var pts=v.map(function(x,i){
    return [L+i*(W-L-R)/n, T+(1-(x.kur-min)/(max-min))*(H-T-B)];
  });
  var yol=pts.map(function(p,i){return (i?"L":"M")+p[0].toFixed(1)+" "+p[1].toFixed(1)}).join(" ");
  var renk=d.degisim>=0?"#4ade80":"#f87171";
  var s='<svg viewBox="0 0 '+W+' '+H+'" style="width:100%;height:auto">';
  s+='<line x1="'+L+'" y1="'+T+'" x2="'+(W-R)+'" y2="'+T+'" stroke="#334155"/>';
  s+='<line x1="'+L+'" y1="'+(H-B)+'" x2="'+(W-R)+'" y2="'+(H-B)+'" stroke="#334155"/>';
  s+='<text x="'+(L-6)+'" y="'+(T+4)+'" text-anchor="end" font-size="12" fill="#94a3b8">'+fmt(max)+'</text>';
  s+='<text x="'+(L-6)+'" y="'+(H-B+4)+'" text-anchor="end" font-size="12" fill="#94a3b8">'+fmt(min)+'</text>';
  s+='<text x="'+L+'" y="'+(H-8)+'" font-size="12" fill="#94a3b8">'+v[0].tarih+'</text>';
  s+='<text x="'+(W-R)+'" y="'+(H-8)+'" text-anchor="end" font-size="12" fill="#94a3b8">'+v[v.length-1].tarih+'</text>';
  s+='<path d="'+yol+'" fill="none" stroke="'+renk+'" stroke-width="2.5" stroke-linejoin="round"/>';
  if(v.length<=40){
    pts.forEach(function(p,i){
      s+='<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="3.5" fill="'+renk+'"><title>'+v[i].tarih+': '+fmt(v[i].kur)+'</title></circle>';
    });
  }
  s+='</svg>';
  graf.innerHTML=s;
  var y=d.degisim_yuzde,sm=d.birim==="USD"?"$":"₺";
  ozet.innerHTML='<b>'+turSel.options[turSel.selectedIndex].text+'</b>: '+fmt(d.baslangic_kur)+' → <b>'+fmt(d.son_kur)+' '+sm+'</b> <span style="color:'+renk+'">('+(y>=0?'+':'')+fmt(y)+'%)</span>';

  var kc=document.getElementById("a-kartlar");
  var mn2=Math.min.apply(null,k),mx2=Math.max.apply(null,k);
  var ort=k.reduce(function(a,b){return a+b;},0)/k.length;
  var rr=d.degisim>=0?"yesil":"kirmizi";
  function kart(e,x){return '<div class="kart"><small>'+e+'</small><b>'+sm+fmt(x)+'</b></div>';}
  kc.innerHTML='<div class="kart"><small>Güncel Fiyat</small><b>'+sm+fmt(d.son_kur)+'</b><div class="'+rr+'">'+(d.degisim>=0?'▲':'▼')+' %'+fmt(Math.abs(d.degisim_yuzde))+'</div></div>'
   +kart('Açılış (dönem başı)',d.baslangic_kur)+kart('Kapanış',d.son_kur)+kart('Ortalama',ort)+kart('En Yüksek',mx2)+kart('En Düşük',mn2);
}

function yukle(){
  renkle();
  var no=++istek;
  ozet.textContent="Yükleniyor...";
  graf.innerHTML="";
  document.getElementById("a-kartlar").innerHTML="";
  fetch("/api/altin/"+turSel.value+"/gecmis?periyot="+periyot)
    .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.detail||("Hata "+r.status));return j;});})
    .then(function(d){if(no===istek)ciz(d);})
    .catch(function(e){if(no===istek)ozet.textContent="Veri alınamadı: "+e.message;});
}

function goster(){
  var t=document.querySelector(".tab.on");
  var a=t&&t.getAttribute("data-t")==="altin";
  sec.style.display=a?"":"none";
  if(a)yukle();
}

btns.forEach(function(b){
  b.addEventListener("click",function(){periyot=b.getAttribute("data-p");yukle();});
});
turSel.addEventListener("change",yukle);
document.querySelectorAll(".tab").forEach(function(b){
  b.addEventListener("click",function(){setTimeout(goster,0);});
});
})();
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def ana_sayfa():
    return SAYFA


@app.get("/api/hisse/{sembol}")
def hisse_getir(sembol: str, donem: str = "1a"):
    try:
        ticker = yf.Ticker(f"{sembol.upper()}.IS")
        hist = ticker.history(period=PERIYOT.get(donem, "1mo")).dropna()

        if donem in SON_GUN:
            hist = hist.tail(SON_GUN[donem])

        if hist.empty:
            raise HTTPException(status_code=404, detail="Veri bulunamadi")

        guncel = float(hist["Close"].iloc[-1])
        acilis = float(hist["Open"].iloc[0])
        degisim = guncel - acilis

        tarihsel = [
            {
                "tarih": idx.strftime("%d.%m.%Y"),
                "acilis": round(float(r["Open"]), 2),
                "kapanis": round(float(r["Close"]), 2),
                "yuksek": round(float(r["High"]), 2),
                "dusuk": round(float(r["Low"]), 2),
            }
            for idx, r in hist.iterrows()
        ]

        return {
            "sembol": sembol.upper(),
            "guncel_fiyat": round(guncel, 2),
            "acilis": round(acilis, 2),
            "kapanis": round(guncel, 2),
            "ortalama": round(float(hist["Close"].mean()), 2),
            "en_yuksek": round(float(hist["High"].max()), 2),
            "en_dusuk": round(float(hist["Low"].min()), 2),
            "degisim": round(degisim, 2),
            "degisim_yuzde": round(degisim / acilis * 100, 2) if acilis else 0,
            "para_birimi": "TRY",
            "tarihsel_veri": tarihsel,
            "son_guncelleme": datetime.now().isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def usd_try_kuru():
    r = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=10)
    r.raise_for_status()
    return r.json()


@app.get("/api/doviz/{kod}")
def doviz_getir(kod: str):
    try:
        veri = usd_try_kuru()
        try_kur = veri["rates"].get("TRY")
        hedef = veri["rates"].get(kod.upper())

        if not try_kur or not hedef:
            raise HTTPException(status_code=404, detail="Para birimi bulunamadi")

        kur = try_kur if kod.upper() == "USD" else try_kur / hedef

        return {
            "kod": kod.upper(),
            "birim": f"{kod.upper()}/TRY",
            "kur": round(kur, 4),
            "son_guncelleme": veri.get("date"),
        }
    except HTTPException:
        raise
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.get("/api/altin/{tur}")
def altin_getir(tur: str):
    anahtar = os.getenv("GOLDAPI_KEY")
    if not anahtar:
        raise HTTPException(status_code=501, detail="GOLDAPI_KEY tanimli degil")

    try:
        r = requests.get(
            "https://www.goldapi.io/api/XAU/USD",
            headers={"x-access-token": anahtar},
            timeout=10,
        )
        r.raise_for_status()
        ons = r.json()["price"]
        usd_try = usd_try_kuru()["rates"]["TRY"]
        gram = ons / 31.1035 * usd_try

        fiyatlar = {
            "ons": (ons, "USD"),
            "gram": (gram, "TRY"),
            "ceyrek": (gram * 1.75, "TRY"),
            "yarim": (gram * 3.5, "TRY"),
            "tam": (gram * 7.0, "TRY"),
        }

        if tur.lower() not in fiyatlar:
            raise HTTPException(status_code=404, detail="Gecersiz tur")

        deger, birim = fiyatlar[tur.lower()]
        return {"tur": tur.lower(), "deger": round(deger, 2), "birim": birim}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


PERIYOTLAR = {"haftalik": 7, "aylik": 30, "yillik": 365}

@app.get("/api/doviz/{kod}/gecmis")
def doviz_gecmis(kod: str, periyot: str = "aylik"):
    gun = PERIYOTLAR.get(periyot)
    if not gun:
        raise HTTPException(status_code=400, detail="periyot: haftalik, aylik veya yillik")

    kod = kod.upper()
    bitis = date.today()
    baslangic = bitis - timedelta(days=gun)

    try:
        r = requests.get(
            f"https://api.frankfurter.app/{baslangic}..{bitis}",
            params={"from": kod, "to": "TRY"},
            timeout=10,
        )
        r.raise_for_status()
        rates = r.json()["rates"]
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=str(e))

    veri = [{"tarih": t, "kur": round(v["TRY"], 4)} for t, v in sorted(rates.items())]
    if not veri:
        raise HTTPException(status_code=404, detail="Veri bulunamadı")

    ilk, son = veri[0]["kur"], veri[-1]["kur"]
    return {
        "kod": kod,
        "periyot": periyot,
        "birim": f"{kod}/TRY",
        "baslangic_kur": ilk,
        "son_kur": son,
        "degisim": round(son - ilk, 4),
        "degisim_yuzde": round((son - ilk) / ilk * 100, 2),
        "veri": veri,
    }


ALTIN_CARPAN = {"gram": 1.0, "ceyrek": 1.75, "yarim": 3.5, "tam": 7.0}
ALTIN_PERIYOT = {"1g": 1, "1h": 7, "1a": 30, "3a": 90, "1y": 365}


def _kapanis(sembol: str, period: str):
    h = yf.Ticker(sembol).history(period=period)["Close"].dropna()
    h.index = [i.date() for i in h.index]
    return h[~h.index.duplicated(keep="last")]


def _gunici(sembol: str):
    h = yf.Ticker(sembol).history(period="5d", interval="15m")["Close"].dropna()
    h.index = h.index.tz_convert("Europe/Istanbul")
    return h[~h.index.duplicated(keep="last")]


@app.get("/api/altin/{tur}/gecmis")
def altin_gecmis(tur: str, periyot: str = "1a"):
    tur = tur.lower()
    gun = ALTIN_PERIYOT.get(periyot)
    if not gun:
        raise HTTPException(status_code=400, detail="periyot: 1g, 1h, 1a, 3a veya 1y")
    if tur != "ons" and tur not in ALTIN_CARPAN:
        raise HTTPException(status_code=404, detail="Gecersiz tur")

    gunici = periyot == "1g"
    baslangic = date.today() - timedelta(days=gun)
    period = "1y" if gun > 90 else "6mo"

    try:
        ons = _gunici("GC=F") if gunici else _kapanis("GC=F", period)
        if tur == "ons":
            seri, birim = ons, "USD"
        else:
            usd = _gunici("TRY=X") if gunici else _kapanis("TRY=X", period)
            df = pd.concat([ons, usd], axis=1, keys=["ons", "usd"]).sort_index().ffill().dropna()
            seri = df["ons"] / 31.1035 * df["usd"] * ALTIN_CARPAN[tur]
            birim = "TRY"
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    if seri.empty:
        raise HTTPException(status_code=404, detail="Veri bulunamadi")

    if gunici:
        son_gun = seri.index[-1].date()
        seri = seri[[d.date() == son_gun for d in seri.index]]
    else:
        seri = seri[[d >= baslangic for d in seri.index]]
    if seri.empty:
        raise HTTPException(status_code=404, detail="Veri bulunamadi")

    bicim = "%d.%m %H:%M" if gunici else "%d.%m.%Y"
    veri = [{"tarih": d.strftime(bicim), "kur": round(float(v), 2)} for d, v in seri.items()]
    ilk, son = veri[0]["kur"], veri[-1]["kur"]
    return {
        "tur": tur,
        "periyot": periyot,
        "birim": birim,
        "baslangic_kur": ilk,
        "son_kur": son,
        "degisim": round(son - ilk, 2),
        "degisim_yuzde": round((son - ilk) / ilk * 100, 2) if ilk else 0,
        "veri": veri,
    }
