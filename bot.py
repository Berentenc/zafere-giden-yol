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
DUYURU_KONU_ID = 4
GOREV_KONU_ID = 6

cred = credentials.Certificate(FIREBASE_KEY)
firebase_admin.initialize_app(cred)
db = firestore.client()

TG_HOST = "api" + ".telegram.org"
TG_BASE = f"https://{TG_HOST}/bot{BOT_TOKEN}"

HOST_NEWS = "news" + ".google.com"
PATH_NEWS = "/rss/search?hl=tr&gl=TR&ceid=TR:tr&q="
HOST_YT = "www" + ".youtube.com"

KAYNAKLAR = [
    ("HABER", f"https://{HOST_NEWS}{PATH_NEWS}Zafer+Partisi"),
    ("HABER", f"https://{HOST_NEWS}{PATH_NEWS}%C3%9Cmit+%C3%9Czda%C4%9F"),
    ("VIDEO", f"https://{HOST_YT}/feeds/videos.xml?channel_id=UC5V_B3yrvJyHVjfJFefXIyw")
]

def tg_istek(metod, veri):
    return requests.post(f"{TG_BASE}/{metod}", json=veri).json()

def konu_id_al():
    ref = db.collection("ayarlar").document("konular")
    doc = ref.get()
    if doc.exists and "haber_konu_id" in doc.to_dict():
        return doc.to_dict()["haber_konu_id"]
    yanit = tg_istek("createForumTopic", {
        "chat_id": GRUP_ID,
        "name": "🔴 Canlı Haber & Medya (Otomatik)"
    })
    if yanit.get("ok"):
        tid = yanit["result"]["message_thread_id"]
        ref.set({"haber_konu_id": tid})
        return tid
    return None

def haber_ve_medya_tara(konu_id):
    for tur, url in KAYNAKLAR:
        akis = feedparser.parse(url)
        for oge in akis.entries[:5]:
            hid = hashlib.md5(oge.link.encode()).hexdigest()
            doc_ref = db.collection("haberler_v3").document(hid)
            if not doc_ref.get().exists:
                etiket_baslik = "🎥 <b>RESMİ VİDEO & YAYIN</b>" if tur == "VIDEO" else "🔥 <b>ZAFERE GİDEN YOL | ANLIK HABER</b>"
                mesaj = (
                    f"{etiket_baslik}\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"📰 <b>{oge.title}</b>\n\n"
                    f"🔗 <a href='{oge.link}'>İçeriği ve Kaynağı Aç</a>\n"
                    f"🏷 #ZaferPartisi #ZafereGidenYol"
                )
                veri = {"chat_id": GRUP_ID, "text": mesaj, "parse_mode": "HTML"}
                if konu_id:
                    veri["message_thread_id"] = konu_id
                if tg_istek("sendMessage", veri).get("ok"):
                    doc_ref.set({
                        "tur": tur,
                        "baslik": oge.title,
                        "link": oge.link,
                        "tarih": firestore.SERVER_TIMESTAMP
                    })

def gelen_mesajlari_isle():
    ayar_ref = db.collection("ayarlar").document("telegram_offset")
    son_id = ayar_ref.get().to_dict().get("offset", 0) if ayar_ref.exists else 0
    yanit = tg_istek("getUpdates", {"offset": son_id + 1, "timeout": 5})
    if not yanit.get("ok"):
        return

    yeni_son_id = son_id
    for guncelleme in yanit.get("result", []):
        yeni_son_id = max(yeni_son_id, guncelleme["update_id"])
        msj = guncelleme.get("message", {})
        metin = msj.get("text", "")
        chat_id = msj.get("chat", {}).get("id")
        user_id = msj.get("from", {}).get("id")
        gonderen = msj.get("from", {}).get("first_name", "Üye")

        # 1. Mini App'ten Gelen İstanbul İlçe/Mahalle Kayıtları
        web_data = msj.get("web_app_data", {}).get("data")
        if web_data:
            veri = json.loads(web_data)
            ilce = veri.get("ilce", "Belirtilmedi")
            mahalle = veri.get("mahalle", "Belirtilmedi")
            if veri.get("tip") == "uye_kayit":
                db.collection("istanbul_teskilat").document(ilce).collection("uyeler").add({
                    "ad": veri.get("ad"),
                    "mahalle": mahalle,
                    "birim": veri.get("birim"),
                    "telegram_id": user_id,
                    "tarih": firestore.SERVER_TIMESTAMP
                })
                bilgi = (
                    f"🇹🇷 <b>YENİ TEŞKİLAT KAYDI (İSTANBUL)</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"📍 <b>İlçe / Mahalle:</b> {ilce} / {mahalle}\n"
                    f"👤 <b>Ad Soyad:</b> {veri.get('ad')}\n"
                    f"🛡 <b>Görev:</b> {veri.get('birim')}"
                )
                tg_istek("sendMessage", {"chat_id": GRUP_ID, "text": bilgi, "parse_mode": "HTML"})
            elif veri.get("tip") == "saha_ekleme":
                db.collection("istanbul_teskilat").document(ilce).collection("saha_raporlari").add({
                    "mahalle": mahalle,
                    "not": veri.get("not"),
                    "ekleyen": gonderen,
                    "tarih": firestore.SERVER_TIMESTAMP
                })
                bilgi = (
                    f"📍 <b>MAHALLE SAHA BİLDİRİMİ</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"🏙 <b>İlçe / Mahalle:</b> {ilce} / {mahalle}\n"
                    f"📝 <b>Not:</b> {veri.get('not')}\n"
                    f"👤 <b>Bildiren:</b> {gonderen}"
                )
                tg_istek("sendMessage", {"chat_id": GRUP_ID, "text": bilgi, "parse_mode": "HTML"})
            continue

        # 2. Grup İçi Yönetici Komutları
        if chat_id != GRUP_ID or not metin.startswith(("/toplanti", "/gorev")):
            continue

        uye = tg_istek("getChatMember", {"chat_id": GRUP_ID, "user_id": user_id})
        if uye.get("result", {}).get("status") not in ["creator", "administrator"]:
            continue

        if metin.startswith("/toplanti "):
            icerik = metin.replace("/toplanti ", "", 1)
            duyuru = (
                f"📢 <b>RESMİ TOPLANTI & KURUL ÇAĞRISI</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"📌 {icerik}\n\n"
                f"✅ <i>Tüm teşkilat mensuplarımızın katılımı önemle rica olunur.</i>"
            )
            res = tg_istek("sendMessage", {
                "chat_id": GRUP_ID,
                "message_thread_id": DUYURU_KONU_ID,
                "text": duyuru,
                "parse_mode": "HTML"
            })
            if res.get("ok"):
                tg_istek("pinChatMessage", {
                    "chat_id": GRUP_ID,
                    "message_id": res["result"]["message_id"]
                })
                db.collection("duyurular").add({"metin": icerik, "tarih": firestore.SERVER_TIMESTAMP})

        elif metin.startswith("/gorev "):
            icerik = metin.replace("/gorev ", "", 1)
            gorev_msj = (
                f"🚀 <b>DİJİTAL SEFERBERLİK & ETİKET GÖREVİ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🎯 {icerik}\n\n"
                f"⚡ <i>Beğen, Retweetle, Yorum Yap ve Gruba Bildir!</i>"
            )
            tg_istek("sendMessage", {
                "chat_id": GRUP_ID,
                "message_thread_id": GOREV_KONU_ID,
                "text": gorev_msj,
                "parse_mode": "HTML"
            })
            db.collection("gorevler").add({"metin": icerik, "tarih": firestore.SERVER_TIMESTAMP})

    if yeni_son_id > son_id:
        ayar_ref.set({"offset": yeni_son_id})

def main():
    konu_id = konu_id_al()
    haber_ve_medya_tara(konu_id)
    gelen_mesajlari_isle()

if __name__ == "__main__":
    main()
