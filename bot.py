import os, json, html, urllib.request
import xml.etree.ElementTree as ET

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
HISTORY_FILE = "son_haberler.json"

TG_URL = "https://api." + "telegram." + "org/bot" + str(BOT_TOKEN) + "/sendMessage"
RSS_HOST = "https://news." + "google." + "com/rss/search"

def load_hist():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_hist(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data[-60:], f, ensure_ascii=False)

def send_tg(text):
    payload = json.dumps({
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }).encode("utf-8")
    req = urllib.request.Request(TG_URL, data=payload, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=15)

def main():
    hist = load_hist()
    sorgular = ["Zafer+Partisi+when:1d", "%C3%9Cmit+%C3%96zda%C4%9F+when:1d"]
    yeni = 0

    for q in sorgular:
        rss = f"{RSS_HOST}?q={q}&hl=tr&gl=TR&ceid=TR:tr"
        req = urllib.request.Request(rss, headers={"User-Agent": "Mozilla/5.0"})
        xml_data = urllib.request.urlopen(req, timeout=15).read()
        items = ET.fromstring(xml_data).findall(".//item")[:5]

        for item in reversed(items):
            title = item.find("title").text or ""
            link = item.find("link").text or ""
            baslik_oz = title.split(" - ")[0].strip()

            if link in hist or baslik_oz in hist:
                continue

            msg = (
                f"🔥 <b>ZAFERE GİDEN YOL | ANLIK HABER</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n\n"
                f"📰 <b>{html.escape(title)}</b>\n\n"
                f"🔗 <a href='{link}'>Haberi ve Kaynağı Oku</a>\n"
                f"#ZaferPartisi #ZafereGidenYol"
            )
            send_tg(msg)
            hist.extend([link, baslik_oz])
            yeni += 1

    if yeni > 0:
        save_hist(hist)

if __name__ == "__main__":
    main()
