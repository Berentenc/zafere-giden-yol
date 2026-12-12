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

cred = credentials.Certificate(FIREBASE_KEY)
firebase_admin.initialize_app(cred)
db = firestore.client()

HOST_NEWS = "news" + ".google.com"
PATH_NEWS = "/rss/search?hl=tr&gl=TR&ceid=TR:tr&q="
RSS_KAYNAKLARI = [
    f"https://{HOST_NEWS}{PATH_NEWS}Zafer+Partisi",
    f"https://{HOST_NEWS}{PATH_NEWS}%C3%9Cmit+%C3%9Czda%C4%9F"
]

def konu_id_al():
    ref = db.collection("ayarlar").document("konular")
    doc = ref.get()
    if doc.exists and "haber_konu_id" in doc.to_dict():
        return doc.to_dict()["haber_konu_id"]
    
    tg_host = "api" + ".telegram.org"
    url = f"https://{tg_host}/bot{BOT_TOKEN}/createForumTopic"
    yanit = requests.post(url, json={
        "chat_id": GRUP_ID,
        "name": "🔴 Canlı Haber & Medya (Otomatik)"
    }).json()
    
    if yanit.get("ok"):
        tid = yanit["result"]["message_thread_id"]
        ref.set({"haber_konu_id": tid})
        return tid
    return None

def haber_gonder(baslik, link, konu_id):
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
        "text": mesaj,
        "parse_mode": "HTML"
    }
    if konu_id:
        veri["message_thread_id"] = konu_id
        
    yanit = requests.post(tg_api, json=veri).json()
    print("Telegram Yanıtı:", yanit)
    return yanit.get("ok", False)

def main():
    konu_id = konu_id_al()
    print("Kullanılan Konu ID:", konu_id)
    for url in RSS_KAYNAKLARI:
        akis = feedparser.parse(url)
        for haber in akis.entries[:5]:
            hid = hashlib.md5(haber.link.encode()).hexdigest()
            doc_ref = db.collection("haberler_v3").document(hid)
            if not doc_ref.get().exists:
                if haber_gonder(haber.title, haber.link, konu_id):
                    doc_ref.set({
                        "baslik": haber.title,
                        "link": haber.link,
                        "tarih": firestore.SERVER_TIMESTAMP
                    })

if __name__ == "__main__":
    main()
