<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Zafere Giden Yol | İstanbul Teşkilat Portalı</title>
  <script src="https://telegram.org"></script>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 16px; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 16px; margin-bottom: 14px; }
    h1 { font-size: 20px; color: #ef4444; margin: 0 0 6px; }
    p { font-size: 13px; color: #94a3b8; margin: 0 0 12px; }
    .tabs { display: flex; gap: 8px; margin-bottom: 14px; }
    .tab { flex: 1; padding: 10px; border-radius: 10px; border: 1px solid #475569; background: #0f172a; color: #cbd5e1; font-weight: 600; font-size: 13px; cursor: pointer; text-align: center; }
    .tab.active { background: #dc2626; border-color: #dc2626; color: #fff; }
    input, select, textarea { width: 100%; box-sizing: border-box; padding: 12px; margin-bottom: 10px; border-radius: 10px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 14px; }
    button.submit { width: 100%; padding: 14px; border: none; border-radius: 10px; background: #dc2626; color: #fff; font-weight: 700; font-size: 15px; cursor: pointer; }
    .badge { display: inline-block; background: #dc262622; color: #f87171; padding: 4px 10px; border-radius: 99px; font-size: 12px; font-weight: 600; margin-bottom: 8px; }
    .hidden { display: none; }
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">İSTANBUL 39 İLÇE & MAHALLE KOORDİNASYON</span>
    <h1>ZAFERE GİDEN YOL</h1>
    <p id="hosgeldin">İstanbul İl, İlçe ve Mahalle Teşkilat Sistemi</p>
  </div>

  <div class="tabs">
    <div class="tab active" id="tab1" onclick="sekmeSec(1)">🇹🇷 Üye / Görevli Ekle</div>
    <div class="tab" id="tab2" onclick="sekmeSec(2)">📍 Mahalle Saha Ekle</div>
  </div>

  <div class="card" id="form1">
    <h3 style="margin-top:0;font-size:16px;">İlçe & Mahalle Teşkilat Kaydı</h3>
    <input type="text" id="adSoyad" placeholder="Adınız Soyadınız" />
    <select id="ilce1"></select>
    <input type="text" id="mahalle1" placeholder="Mahalle Adı (Örn: Adnan Kahveci Mah.)" />
    <select id="birim">
      <option value="Mahalle Sorumlusu / Temsilcisi">Mahalle Sorumlusu / Temsilcisi</option>
      <option value="Sandık Güvenliği & Müşahit">Sandık Güvenliği & Müşahit</option>
      <option value="Saha & Stand Çalışması">Saha & Stand Çalışması</option>
      <option value="Sosyal Medya & Dijital Ekip">Sosyal Medya & Dijital Ekip</option>
      <option value="Gençlik Kolları">Gençlik Kolları</option>
    </select>
    <button class="submit" onclick="kayitGonder('uye_kayit')">Teşkilat Kaydını Gönder</button>
  </div>

  <div class="card hidden" id="form2">
    <h3 style="margin-top:0;font-size:16px;">Mahalle Faaliyet / Saha Bildirimi</h3>
    <select id="ilce2"></select>
    <input type="text" id="mahalle2" placeholder="Mahalle Adı" />
    <textarea id="sahaNotu" rows="3" placeholder="Mahalledeki çalışma, etkinlik, stand veya ihtiyaç bilgisini yazın..."></textarea>
    <button class="submit" onclick="kayitGonder('saha_ekleme')">Mahalle Verisini Sisteme Ekle</button>
  </div>

  <script>
    const ilceler = [
      "Adalar","Arnavutköy","Ataşehir","Avcılar","Bağcılar","Bahçelievler","Bakırköy",
      "Başakşehir","Bayrampaşa","Beşiktaş","Beykoz","Beylikdüzü","Beyoğlu","Büyükçekmece",
      "Çatalca","Çekmeköy","Esenler","Esenyurt","Eyüpsultan","Fatih","Gaziosmanpaşa",
      "Güngören","Kadıköy","Kağıthane","Kartal","Küçükçekmece","Maltepe","Pendik",
      "Sancaktepe","Sarıyer","Silivri","Sultanbeyli","Sultangazi","Şile","Şişli",
      "Tuzla","Ümraniye","Üsküdar","Zeytinburnu"
    ];

    ["ilce1", "ilce2"].forEach(id => {
      const sel = document.getElementById(id);
      ilceler.forEach(ilce => {
        const opt = document.createElement("option");
        opt.value = ilce;
        opt.text = "İstanbul / " + ilce;
        if (ilce === "Beylikdüzü") opt.selected = true;
        sel.appendChild(opt);
      });
    });

    function sekmeSec(no) {
      document.getElementById("tab1").classList.toggle("active", no === 1);
      document.getElementById("tab2").classList.toggle("active", no === 2);
      document.getElementById("form1").classList.toggle("hidden", no !== 1);
      document.getElementById("form2").classList.toggle("hidden", no !== 2);
    }

    const tg = window.Telegram.WebApp;
    tg.expand();
    if (tg.initDataUnsafe && tg.initDataUnsafe.user) {
      document.getElementById("hosgeldin").innerText = "Hoş geldin, " + tg.initDataUnsafe.user.first_name;
    }

    function kayitGonder(tip) {
      if (tip === "uye_kayit") {
        const ad = document.getElementById("adSoyad").value.trim();
        const ilce = document.getElementById("ilce1").value;
        const mahalle = document.getElementById("mahalle1").value.trim();
        const birim = document.getElementById("birim").value;
        if (!ad || !mahalle) { alert("Lütfen ad soyad ve mahalle alanlarını doldurun."); return; }
        tg.sendData(JSON.stringify({ tip, ad, ilce, mahalle, birim }));
      } else {
        const ilce = document.getElementById("ilce2").value;
        const mahalle = document.getElementById("mahalle2").value.trim();
        const not = document.getElementById("sahaNotu").value.trim();
        if (!mahalle || !not) { alert("Lütfen mahalle adı ve saha notunu doldurun."); return; }
        tg.sendData(JSON.stringify({ tip, ilce, mahalle, not }));
      }
      tg.close();
    }
  </script>
</body>
</html>
