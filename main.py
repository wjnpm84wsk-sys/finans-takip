import os
from datetime import datetime

import requests
import yfinance as yf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Finans Takip API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

PERIYOT = {"1g": "5d", "1h": "1mo", "1a": "3mo", "3a": "6mo", "1y": "2y"}


@app.get("/")
def ana_sayfa():
    return {"mesaj": "Finans Takip API calisiyor", "dokuman": "/docs"}


@app.get("/api/hisse/{sembol}")
def hisse_getir(sembol: str, donem: str = "1a"):
    try:
        ticker = yf.Ticker(f"{sembol.upper()}.IS")
        hist = ticker.history(period=PERIYOT.get(donem, "3mo")).dropna()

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
