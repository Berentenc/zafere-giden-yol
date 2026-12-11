import os
import json
import hashlib
import requests
import feedparser
import firebase_admin
from firebase_admin import credentials, firestore

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
FIREBASE_KEY = json.loads(os.environ["FIREBASE_KEY"])

GRUP_ID = -1005941009301
HABER_KONU_ID = 3

cred = credentials.Certificate(FIREBASE_KEY)
firebase_admin.initialize_app(cred)
db = firestore.client()

HOST_NEWS = "news" + ".google.com"
PATH_NEWS = "/rss/search?hl=tr&gl=TR&ceid=TR:tr&q="
RSS_KAYNAKLARI = [
    f"https://{HOST_NEWS}{PATH_NEWS}Zafer+Partisi",
    f"https://{HOST_NEWS}{PATH_NEWS}%C3%9Cmit+%C3%9Czda%C4%9F"
]

def haber_gonder(baslik, link):
    mesaj = (
        f"🔥 <b>ZAFERE GİDEN YOL | ANLIK HABER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📰 <b>{baslik}</b>\n\n"
        f"🔗 <a href='{link}'>Haberi ve Kaynağı Oku</a>\n"
        f"🏷 #ZaferPartisi #ZafereGidenYol"
    )
    tg_host = "api" + ".telegram.org"
    tg_api = f"https://{tg_host}/bot{BOT_TOKEN}/sendMessage"
    veri = {
        "chat_id": GRUP_ID,
        "message_thread_id": HABER_KONU_ID,
        "text": mesaj,
        "parse_mode": "HTML"
    }
    yanit = requests.post(tg_api, json=veri).json()
    print("Telegram Yanıtı:", yanit)
    return yanit.get("ok", False)

def main():
    for url in RSS_KAYNAKLARI:
        akis = feedparser.parse(url)
        print("Bulunan haber sayısı:", len(akis.entries))
        for haber in akis.entries[:5]:
            hid = hashlib.md5(haber.link.encode()).hexdigest()
            doc_ref = db.collection("haberler_v2").document(hid)
            if not doc_ref.get().exists:
                if haber_gonder(haber.title, haber.link):
                    doc_ref.set({
                        "baslik": haber.title,
                        "link": haber.link,
                        "tarih": firestore.SERVER_TIMESTAMP
                    })

if __name__ == "__main__":
    main()
