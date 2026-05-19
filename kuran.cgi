#!/usr/pkg/bin/python
# -*- coding: utf-8 -*-

import os
import sys
import json
import urllib.parse
import urllib.request
import cgi
import ssl

# Eski Python sürümlerinde patlamaması için alternatif UTF-8 ayarı
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# SSL sertifika doğrulamalarını küresel olarak kapatır (SDF/NetBSD CGI sorunlarını çözer)
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# AlQuran API Sürüm (Edition) Kodları - Türkçe Mealler Artırıldı
DIL_VE_MEALLER = {
    "tr": {
        "isim": "Türkçe",
        "mealler": {
            "diyanet": {"isim": "Diyanet İşleri", "edition": "tr.diyanet"},
            "elmalili": {"isim": "Elmalılı Hamdi Yazır", "edition": "tr.yazir"},
            "yasar_nuri": {"isim": "Yaşar Nuri Öztürk", "edition": "tr.ozturk"},
            "suleyman_ates": {"isim": "Süleyman Ateş", "edition": "tr.ates"},
            "ali_fikri": {"isim": "Ali Fikri Yavuz", "edition": "tr.yavuz"}
        }
    },
    "en": {
        "isim": "English",
        "mealler": {
            "sahih": {"isim": "Sahih International", "edition": "en.sahih"},
            "ahmed_ali": {"isim": "Ahmed Ali", "edition": "en.ahmedali"}
        }
    },
    "de": {
        "isim": "Deutsch",
        "mealler": {
            "bubenheim": {"isim": "Bubenheim & Elyas", "edition": "de.bubenheim"}
        }
    }
}

SURE_LISTESI = [
    {"tr": "Fâtiha", "ar": "سُورَةُ الْفَاتِحَةِ"},
    {"tr": "Bakara", "ar": "سُورَةُ الْبَقَرَةِ"},
    {"tr": "Âl-i İmrân", "ar": "سُورَةُ آلِ عِمْرَانَ"},
    {"tr": "Nisâ", "ar": "سُورَةُ النِّسَاءِ"},
    {"tr": "Mâide", "ar": "سُورَةُ الْمَائِدَةِ"},
    {"tr": "En'âm", "ar": "سُورَةُ الْأَنْعَامِ"},
    {"tr": "A'râf", "ar": "سُورَةُ الْأَعْلَافِ"},
    {"tr": "Enfâl", "ar": "سُورَةُ الْأَنْفَالِ"},
    {"tr": "Tevbe", "ar": "سُورَةُ التَّوْبَةِ"},
    {"tr": "Yûnus", "ar": "سُورَةُ يُونُسَ"},
    {"tr": "Hûd", "ar": "سُورَةُ هُودٍ"},
    {"tr": "Yûsuf", "ar": "سُورَةُ يُوسُفَ"},
    {"tr": "Ra'd", "ar": "سُورَةُ الرَّعْدِ"},
    {"tr": "İbrâhîm", "ar": "سُورَةُ إِبْرَاهِيمَ"},
    {"tr": "Hicr", "ar": "سُورَةُ الْحِجْرِ"},
    {"tr": "Nahl", "ar": "سُورَةُ النَّخْلِ"},
    {"tr": "İsrâ", "ar": "سُورَةُ الْإِسْرَاءِ"},
    {"tr": "Kehf", "ar": "سُورَةُ الْكَهْفِ"},
    {"tr": "Meryem", "ar": "سُورَةُ مَرْيَمَ"},
    {"tr": "Tâhâ", "ar": "سُورَةُ طه"},
    {"tr": "Enbiyâ", "ar": "سُورَةُ الْأَنْبِيَاءِ"},
    {"tr": "Hac", "ar": "سُورَةُ الْحَجِّ"},
    {"tr": "Mü'minûn", "ar": "سُورَةُ الْمُؤْمِنُونَ"},
    {"tr": "Nûr", "ar": "سُورَةُ النُّورِ"},
    {"tr": "Furkân", "ar": "سُورَةُ الْفُرْقَانِ"},
    {"tr": "Şuarâ", "ar": "سُورَةُ الشُّعَرَاءِ"},
    {"tr": "Neml", "ar": "سُورَةُ النَّمْلِ"},
    {"tr": "Kasas", "ar": "سُورَةُ الْقَصَصِ"},
    {"tr": "Ankebût", "ar": "سُورَةُ الْعَنْكَبُوتِ"},
    {"tr": "Rûm", "ar": "سُورَةُ الرُّومِ"},
    {"tr": "Lokmân", "ar": "سُورَةُ لُقْمَانَ"},
    {"tr": "Secde", "ar": "سُورَةُ السَّجْدَةِ"},
    {"tr": "Ahzâb", "ar": "سُورَةُ الْأَحْزَابِ"},
    {"tr": "Sebe'", "ar": "سُورَةُ سَبَإٍ"},
    {"tr": "Fâtır", "ar": "سُورَةُ فَاطِرٍ"},
    {"tr": "Yâsîn", "ar": "سُورَةُ يس"},
    {"tr": "Sâffât", "ar": "سُورَةُ الصَّافَّاتِ"},
    {"tr": "Sâd", "ar": "سُورَةُ ص"},
    {"tr": "Zümer", "ar": "سُورَةُ الزُّمَرِ"},
    {"tr": "Mü'min", "ar": "سُورَةُ غَافِرٍ"},
    {"tr": "Fussilet", "ar": "سُورَةُ فُصِّلَتْ"},
    {"tr": "Şûrâ", "ar": "سُورَةُ الشُّورَى"},
    {"tr": "Zuhruf", "ar": "سُورَةُ الزُّخْرُفِ"},
    {"tr": "Duhân", "ar": "سُورَةُ الدُّخَانِ"},
    {"tr": "Câsiye", "ar": "سُورَةُ الْجَاثِيَةِ"},
    {"tr": "Ahkâf", "ar": "سُورَةُ الْأَحْقَافِ"},
    {"tr": "Muhammed", "ar": "سُورَةُ مُحَمَّدٍ"},
    {"tr": "Fetih", "ar": "سُورَةُ الْفَتْحِ"},
    {"tr": "Hucurât", "ar": "سُورَةُ الْحُجُرَاتِ"},
    {"tr": "Kâf", "ar": "سُورَةُ ق"},
    {"tr": "Zâriyât", "ar": "سُورَةُ الذَّارِيَاتِ"},
    {"tr": "Tûr", "ar": "سُورَةُ الطُّورِ"},
    {"tr": "Necm", "ar": "سُورَةُ النَّجْمِ"},
    {"tr": "Kamer", "ar": "سُورَةُ الْقَمَرِ"},
    {"tr": "Rahmân", "ar": "سُورَةُ الرَّحْمَٰنِ"},
    {"tr": "Vâkıa", "ar": "سُورَةُ الْوَاقِعَةِ"},
    {"tr": "Hadîd", "ar": "سُورَةُ الْحَدِيدِ"},
    {"tr": "Mücâdele", "ar": "سُورَةُ الْمُجَADَلَةِ"},
    {"tr": "Haşr", "ar": "سُورَةُ الْحَشْرِ"},
    {"tr": "Mümtehine", "ar": "سُورَةُ الْمُمْتَحَنَةِ"},
    {"tr": "Saf", "ar": "سُورَةُ الصَّفِّ"},
    {"tr": "Cuma", "ar": "سُورَةُ الْجُمُعَةِ"},
    {"tr": "Munâfikûn", "ar": "سُورَةُ الْمُنَافِقُونَ"},
    {"tr": "Teğâbun", "ar": "سُورَةُ التَّغَابُنِ"},
    {"tr": "Talâk", "ar": "سُورَةُ الطَّلَاقِ"},
    {"tr": "Tahrîm", "ar": "سُورَةُ التَّحْرِيمِ"},
    {"tr": "Mülk", "ar": "سُورَةُ الْمُلْكِ"},
    {"tr": "Kalem", "ar": "سُورَةُ الْقَلَمِ"},
    {"tr": "Hâkka", "ar": "سُورَةُ الْحَاقَّةِ"},
    {"tr": "Meâric", "ar": "سُورَةُ الْمَعَARِجِ"},
    {"tr": "Nûh", "ar": "سُورَةُ نُوحٍ"},
    {"tr": "Cin", "ar": "سُورَةُ الْجِنِّ"},
    {"tr": "Müzzemmil", "ar": "سُورَةُ الْمُزَّمِّلِ"},
    {"tr": "Müddessir", "ar": "سُورَةُ الْمُدَّثِّرِ"},
    {"tr": "Kıyâme", "ar": "سُورَةُ الْقِيَامَةِ"},
    {"tr": "İnsân", "ar": "سُورَةُ الْإِنْسَانِ"},
    {"tr": "Mürselât", "ar": "سُورَةُ الْمُرْسَلَاتِ"},
    {"tr": "Nebe'", "ar": "سُورَةُ النَّبَإِ"},
    {"tr": "Nâziât", "ar": "سُورَةُ النَّازِعَاتِ"},
    {"tr": "Abese", "ar": "سُورَةُ عَبَسَ"},
    {"tr": "Tekvîr", "ar": "سُورَةُ التَّكْوِيرِ"},
    {"tr": "İnfitâr", "ar": "سُورَةُ الْإِنْفِطَARِ"},
    {"tr": "Mutaffifîn", "ar": "سُورَةُ الْمُطَفِّفِينَ"},
    {"tr": "İnşikâk", "ar": "سُورَةُ الْإِنْشِقَاقِ"},
    {"tr": "Burûc", "ar": "سُورَةُ الْبُرُوجِ"},
    {"tr": "Târık", "ar": "سُورَةُ الطَّارِقِ"},
    {"tr": "A'lâ", "ar": "سُورَةُ الْأَعْلَى"},
    {"tr": "Gâşiye", "ar": "سُورَةُ الْغَاشِيَةِ"},
    {"tr": "Fecr", "ar": "سُورَةُ الْفَجْرِ"},
    {"tr": "Beled", "ar": "سُورَةُ الْبَلَدِ"},
    {"tr": "Şems", "ar": "سُورَةُ Şَّمْسِ"},
    {"tr": "Leyl", "ar": "سُورَةُ اللَّيْلِ"},
    {"tr": "Duha", "ar": "سُورَةُ الضُّحَى"},
    {"tr": "İnşirâh", "ar": "سُورَةُ الشَّرْحِ"},
    {"tr": "Tîn", "ar": "سُورَةُ التِّينِ"},
    {"tr": "Alak", "ar": "سُورَةُ الْعَلَقِ"},
    {"tr": "Kadr", "ar": "سُورَةُ الْقَدْرِ"},
    {"tr": "Beyyine", "ar": "سُورَةُ الْبَيِّنَةِ"},
    {"tr": "Zilzâl", "ar": "سُورَةُ الزَّلْزَلَةِ"},
    {"tr": "Âdiyât", "ar": "سُورَةُ الْعَادِيَاتِ"},
    {"tr": "Kâria", "ar": "سُورَةُ الْقَارِعَةِ"},
    {"tr": "Tekâsür", "ar": "سُورَةُ التَّكَاثُرِ"},
    {"tr": "Asr", "ar": "سُورَةُ الْعَصْرِ"},
    {"tr": "Hümeze", "ar": "سُورَةُ الْهُمَزَةِ"},
    {"tr": "Fîl", "ar": "سُورَةُ الْفِيلِ"},
    {"tr": "Kureyş", "ar": "سُورَةُ قُرَيْشٍ"},
    {"tr": "Mâûn", "ar": "سُورَةُ الْمَاعُونِ"},
    {"tr": "Kevser", "ar": "سُورَةُ الْكَوْثَرِ"},
    {"tr": "Kâfirûn", "ar": "سُورَةُ الْكَAFِرُونَ"},
    {"tr": "Nasr", "ar": "سُورَةُ النَّصْرِ"},
    {"tr": "Mesed", "ar": "سُورَةُ الْمَسَدِ"},
    {"tr": "İhlâs", "ar": "سُورَةُ الْإِخْلَاصِ"},
    {"tr": "Felak", "ar": "سُورَةُ الْفَلَقِ"},
    {"tr": "Nâs", "ar": "سُورَةُ النَّاسِ"}
]

def api_sure_getir(sure_no, edition):
    url = f"https://api.alquran.cloud/v1/surah/{sure_no}/{edition}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(req, context=context, timeout=15) as response:
            veri = response.read().decode('utf-8')
            js = json.loads(veri)
            if js.get("code") == 200:
                return js["data"]["ayahs"]
            else:
                raise Exception(f"API Hatası: {js.get('status')}")
    except Exception as e:
        raise RuntimeError(f"AlQuran API Hatası: {str(e)}")

def arayuzu_bas():
    print("Content-Type: text/html; charset=utf-8\n")
    html_icerik = """<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kur'an-ı Kerim</title>
    
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Amiri:ital,wght@0,400;0,700;1,400&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    
    <style>
        /* Yerel yazı tipi tanımlamaları kaldırıldı. Amiri & Inter fontları Google Fonts üzerinden yükleniyor. */

        * { box-sizing: border-box; margin: 0; padding: 0; }
        
        body { 
            font-family: 'Inter', -apple-system, sans-serif; 
            background-color: #f4f1ea; 
            color: #2b2b2b;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
            -webkit-font-smoothing: antialiased;
        }
        
        .ust-menu {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 60px;
            background: #ffffff;
            border-bottom: 1px solid #e5e0d4;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 0 20px;
            z-index: 1000;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
        }
        
        .sag-kontroller {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
        }
        
        .menu-grup {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .menu-grup label {
            font-size: 11px;
            color: #8a8a8a;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            white-space: nowrap;
        }
        
        select { 
            padding: 6px 28px 6px 12px; 
            border-radius: 6px; 
            border: 1px solid #dcd7cc; 
            background: #fafaf8 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath fill='%23666' d='M0 0l5 5 5-5z'/%3E%3C/svg%3E") no-repeat right 10px center;
            background-size: 8px;
            color: #114b3d;
            font-size: 13px; 
            font-weight: 500;
            font-family: 'Inter', sans-serif;
            outline: none; 
            cursor: pointer;
            transition: all 0.15s ease-in-out;
            -webkit-appearance: none;
            -moz-appearance: none;
            appearance: none;
            min-width: 125px;
        }
        select:hover, select:focus { 
            border-color: #b89b5e; 
            background-color: #ffffff; 
            box-shadow: 0 0 0 2px rgba(184, 155, 94, 0.1);
        }
        
        #sure { min-width: 155px; }
        #okuyucu { min-width: 175px; }
        
        .kuresel-oynat-btn { 
            background: #114b3d; 
            color: #ffffff;
            border: none; 
            width: 36px; 
            height: 36px; 
            border-radius: 50%; 
            cursor: pointer; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            transition: all 0.2s ease;
            margin-left: 5px;
            flex-shrink: 0;
        }
        .kuresel-oynat-btn.caliyor { background: #d9534f; }
        .kuresel-oynat-btn:hover { transform: scale(1.04); opacity: 0.95; }
        .kuresel-oynat-btn svg { width: 14px; height: 14px; fill: currentColor; }
        
        /* ── İÇERİK ALANI ── */
        .icerik { 
            flex: 1; 
            margin-top: 60px; 
            padding: 40px 20px; 
            display: flex; 
            flex-direction: column; 
            align-items: center; 
        }
        
        .mushaf-sayfasi {
            background-color: #fffdf9;
            max-width: 850px; 
            width: 100%;
            padding: 50px 60px;
            border-radius: 8px;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.02);
            border: 1px solid #ebdcc5;
        }
        
        .baslik-alani { 
            border-bottom: 1px solid #eedec7;
            padding-bottom: 25px; 
            margin-bottom: 40px; 
            text-align: center; 
            display: flex; 
            flex-direction: column; 
            align-items: center; 
            gap: 6px;
        }
        
        #sureArapcaBaslik {
            font-family: 'Amiri', serif;
            font-size: 38px; 
            color: #114b3d;
            direction: rtl;
            font-weight: normal;
            line-height: 1.2;
        }
        
        #sayfaBasligi { 
            font-size: 20px; 
            color: #7d725c; 
            font-family: 'Inter', sans-serif; 
            font-weight: 500; 
            margin-top: 2px;
        }
        .alt-bilgi-metni { font-size: 12px; color: #a09580; font-style: italic; font-weight: 400; }
        
        .ayet-liste { display: flex; flex-direction: column; gap: 0; }
        
        /* ── AYET KART YAPISI ── */
        .ayet-kart { 
            background: transparent; 
            padding: 24px 0; 
            border-bottom: 1px dashed #eadecc;
            display: flex; 
            flex-direction: column; 
            cursor: pointer; 
            transition: all 0.2s ease;
        }
        .ayet-kart:last-child { border-bottom: none; }
        .ayet-kart:hover { background: #faf8f0; }
        
        .ayet-kart.aktif-oynatilan { 
            background: #f4f6f1; 
            padding-left: 15px;
            padding-right: 15px; 
            border-right: 4px solid #114b3d; 
        }
        
        .arapca-metin { 
            direction: rtl; 
            font-family: 'Amiri', serif; 
            font-size: 36px; 
            line-height: 2.3; 
            width: 100%; 
            text-align: right; 
            color: #111111;
            word-wrap: break-word;
        }
        
        .ayet-glyph { 
            font-family: 'Amiri', serif; 
            color: #b89b5e; 
            font-size: 32px; 
            margin-right: 12px; 
            display: inline-block; 
            vertical-align: middle; 
            user-select: none;
        }
        
        /* ── SATIRİÇİ (INLINE) MEAL KUTUSU TASARIMI ── */
        .satirici-meal-kutusu {
            display: none; 
            width: 100%;
            background: #ffffff;
            border: 1px solid #eadecc;
            border-radius: 8px;
            padding: 16px 45px 16px 20px; 
            margin-top: 15px;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.02), 0 2px 8px rgba(0,0,0,0.04);
            animation: fadeIn 0.25s ease-out;
            position: relative;
        }
        
        .meal-baslik {
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            color: #114b3d;
            margin-bottom: 6px;
            border-bottom: 1px solid #f5f2eb;
            padding-bottom: 4px;
        }
        
        .meal-metni {
            font-size: 15px;
            line-height: 1.6;
            color: #3d3d3d;
            text-align: left;
            direction: ltr;
        }

        .meal-kapat-btn {
            position: absolute;
            top: 12px;
            right: 12px;
            background: transparent;
            border: none;
            width: 24px;
            height: 24px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            border-radius: 50%;
            color: #a09580;
            transition: all 0.2s ease;
        }
        .meal-kapat-btn:hover {
            background-color: rgba(231, 76, 60, 0.1); 
            color: #e74c3c; 
        }
        .meal-kapat-btn svg {
            width: 14px;
            height: 14px;
            fill: currentColor;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(-5px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .hata-kutu { background: #fdf0f0; border: 1px solid #e74c3c; border-radius: 4px; padding: 15px; color: #c0392b; font-size: 13px; font-family: monospace; white-space: pre-wrap; }
    </style>
</head>
<body>

    <div class="ust-menu">
        <div class="sag-kontroller">
            <div class="menu-grup">
                <label for="sure">Sure</label>
                <select id="sure" onchange="verileriYukle()"><option>Yükleniyor...</option></select>
            </div>
            <div class="menu-grup">
                <label for="dil">Dil</label>
                <select id="dil" onchange="dilDegisti()"></select>
            </div>
            <div class="menu-grup" id="mealGrupAlani">
                <label for="meal">Meal</label>
                <select id="meal" onchange="verileriYukle()"></select>
            </div>
            <div class="menu-grup">
                <label for="okuyucu">Okuyucu</label>
                <select id="okuyucu" onchange="verileriYukle()">
                    <option value="Abu%20Bakr%20Ash-Shaatree_128kbps">Abu Bakr Ash-Shaatree</option>
                    <option value="Alafasy_128kbps">Mishary Rashid Alafasy</option>
                    <option value="Hussary_128kbps">Mahmoud Khalil Al-Hussary</option>
                    <option value="Ghamadi_2bits-64kbps">Saad Al-Ghamdi</option>
                    <option value="MaherAlMuaiqly128kbps">Maher Al-Muaiqly</option>
                    <option value="Abdul_Basit_Murattal_192kbps">Abdul Basit Murattal</option>
                </select>
            </div>
            
            <button id="anaOynatBtn" class="kuresel-oynat-btn" onclick="kureselOynatTiklandi()">
                <svg id="butonIkonu" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
            </button>
        </div>
    </div>
    
    <div class="icerik">
        <div class="mushaf-sayfasi">
            <div class="baslik-alani">
                <div id="sureArapcaBaslik"></div>
                <h2 id="sayfaBasligi">Yükleniyor...</h2>
                <p class="alt-bilgi-metni">Ayet mealini hemen altında görmek için üzerine dokunabilirsiniz.</p>
            </div>
            <div id="ayetlerAlani" class="ayet-liste"></div>
        </div>
    </div>

<script>
let globalDilHaritasi = {};
let mevcutArapcaAyetler = [];
let tumSureVerisi = [];
let suAnkiAyetIndex = -1;
let mevcutSes = null;
let caliyorMu = false;

function rakamiArapcayaCevir(sayi) {
    const arapcaRakamlar = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
    return String(sayi).split('').map(rakam => arapcaRakamlar[parseInt(rakam)]).join('');
}

window.onload = function() {
    const sureFormData = new FormData(); sureFormData.append('aksiyon', 'sureler');
    const dilFormData = new FormData(); dilFormData.append('aksiyon', 'diller');

    Promise.all([
        fetch('kuran.cgi', { method: 'POST', body: sureFormData }).then(r => r.json()),
        fetch('kuran.cgi', { method: 'POST', body: dilFormData }).then(r => r.json())
    ]).then(([sureler, diller]) => {
        globalDilHaritasi = diller;
        const sureSelect = document.getElementById("sure"); sureSelect.innerHTML = "";
        sureler.forEach(s => {
            const opt = document.createElement("option"); opt.value = s.no; 
            opt.dataset.arabic = s.arapca;
            opt.innerText = `${s.no}. ${s.tr}`;
            if(s.no === 1) opt.selected = true;
            sureSelect.appendChild(opt);
        });
        const dilSelect = document.getElementById("dil"); dilSelect.innerHTML = '';
        for (const [kod, detay] of Object.entries(diller)) {
            const opt = document.createElement("option");
            opt.value = kod; opt.innerText = detay.isim;
            if(kod === 'tr') opt.selected = true;
            dilSelect.appendChild(opt);
        }
        dilDegisti();
    }).catch(err => {
        document.getElementById("sayfaBasligi").innerText = "Bağlantı Hatası";
        document.getElementById("ayetlerAlani").innerHTML =
            `<div class="hata-kutu">Yükleme hatası: ${err}</div>`;
    });
};

function dilDegisti() {
    const dil = document.getElementById("dil").value;
    const mealSelect = document.getElementById("meal");
    const mealler = globalDilHaritasi[dil]["mealler"];
    mealSelect.innerHTML = "";
    for (const [anahtar, detay] of Object.entries(mealler)) {
        const opt = document.createElement("option");
        opt.value = anahtar; opt.innerText = detay.isim;
        mealSelect.appendChild(opt);
    }
    verileriYukle();
}

function verileriYukle() {
    oynatmayiDurdur();
    const sure = document.getElementById("sure").value;
    const dil = document.getElementById("dil").value;
    const meal = document.getElementById("meal").value;
    const okuyucu = document.getElementById("okuyucu").value;
    if(!sure) return;
    
    const sureSelect = document.getElementById("sure");
    const seciliOpt = sureSelect.options[sureSelect.selectedIndex];
    const sureAdi = seciliOpt.text;
    const arapcaAdi = seciliOpt.dataset.arabic; 
    
    document.getElementById("sureArapcaBaslik").innerText = arapcaAdi; 
    document.getElementById("sayfaBasligi").innerText = sureAdi + " Suresi";
    
    const alan = document.getElementById("ayetlerAlani");
    alan.innerHTML = "<p style='text-align:center; color:#95a5a6; font-size:14px;'>Yükleniyor...</p>";

    const arapcaForm = new FormData();
    arapcaForm.append('aksiyon', 'getir');
    arapcaForm.append('sure', sure);
    arapcaForm.append('dil', 'arapca');
    arapcaForm.append('meal', 'quran');   
    arapcaForm.append('okuyucu', okuyucu);
    fetch('kuran.cgi', { method: 'POST', body: arapcaForm })
    .then(r => r.json())
    .then(arapcaData => {
        if (arapcaData.hata) {
            alan.innerHTML = `<div class="hata-kutu">${arapcaData.hata}</div>`;
            return Promise.reject("sunucu_hatasi");
        }
        mevcutArapcaAyetler = arapcaData;

        const mealForm = new FormData();
        mealForm.append('aksiyon', 'getir');
        mealForm.append('sure', sure);
        mealForm.append('dil', dil);
        mealForm.append('meal', meal);
        mealForm.append('okuyucu', okuyucu);
        return fetch('kuran.cgi', { method: 'POST', body: mealForm });
    })
    .then(r => r.json())
    .then(mealData => {
        if (mealData && mealData.hata) {
            alan.innerHTML = `<div class="hata-kutu">${mealData.hata}</div>`;
            return;
        }
        alan.innerHTML = ""; tumSureVerisi = [];
        mevcutArapcaAyetler.forEach((ayet, index) => {
            const mealAyet = mealData[index];
            const mealMetni = mealAyet ? mealAyet.metin : "";
            tumSureVerisi.push({ index: index, ayet_no: ayet.ayet_no, sure_adi: sureAdi, arapca: ayet.metin, meal: mealMetni, ses: ayet.ses });
            
            const arapcaRakam = rakamiArapcayaCevir(ayet.ayet_no);
            const ayetSonuMuhuhr = `<span class="ayet-glyph">﴿${arapcaRakam}﴾</span>`;
            
            const kart = document.createElement("div"); kart.className = "ayet-kart"; kart.id = `ayet-kart-${index}`;
            
            kart.onclick = (e) => {
                if (e.target.closest('.meal-kapat-btn') || e.target.closest('.satirici-meal-kutusu')) return;
                toggleMealKutusu(index);
            };
            
            kart.innerHTML = `
                <div class="arapca-metin">${ayet.metin} ${ayetSonuMuhuhr}</div>
                <div class="satirici-meal-kutusu" id="meal-kutu-${index}">
                    <div class="meal-baslik">${sureAdi} - ${ayet.ayet_no}. Ayet Meali</div>
                    <div class="meal-metni">${mealMetni}</div>
                    <button class="meal-kapat-btn" onclick="kapatMealKutusu(event, ${index})" title="Kapat">
                        <svg viewBox="0 0 24 24"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>
                    </button>
                </div>
            `;
            alan.appendChild(kart);
        });
    })
    .catch(err => {
        if (err !== "sunucu_hatasi") {
            alan.innerHTML = `<div class="hata-kutu">Veri yüklenirken hata oluştu.</div>`;
        }
    });
}

function toggleMealKutusu(index) {
    const kutu = document.getElementById(`meal-kutu-${index}`);
    if (!kutu) return;
    
    const gorunurMu = kutu.style.display === "block";
    
    if (gorunurMu) {
        kutu.style.display = "none";
    } else {
        kutu.style.display = "block";
        document.getElementById(`ayet-kart-${index}`).scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function kapatMealKutusu(event, index) {
    if (event) event.stopPropagation(); 
    const kutu = document.getElementById(`meal-kutu-${index}`);
    if (kutu) {
        kutu.style.display = "none";
    }
}

function kureselOynatTiklandi() {
    const defense_click = document.getElementById("anaOynatBtn"); const ikon = document.getElementById("butonIkonu");
    if (caliyorMu) { oynatmayiDurdur();
    } else {
        caliyorMu = true; defense_click.classList.add("caliyor");
        ikon.innerHTML = '<path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>';
        if (suAnkiAyetIndex === -1 || suAnkiAyetIndex >= tumSureVerisi.length) suAnkiAyetIndex = 0;
        siradakiAyetiCal();
    }
}

function siradakiAyetiCal() {
    if (!caliyorMu || suAnkiAyetIndex >= tumSureVerisi.length) { oynatmayiDurdur(); return;
    }
    
    document.querySelectorAll('.ayet-kart').forEach(k => k.classList.remove('aktif-oynatilan'));
    const aktifKart = document.getElementById(`ayet-kart-${suAnkiAyetIndex}`);
    if (aktifKart) { 
        aktifKart.classList.add('aktif-oynatilan');
        aktifKart.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    
    const ayetVerisi = tumSureVerisi[suAnkiAyetIndex];
    if (mevcutSes) { mevcutSes.pause(); }
    mevcutSes = new Audio(ayetVerisi.ses); mevcutSes.play();
    mevcutSes.onended = function() { suAnkiAyetIndex++; siradakiAyetiCal(); };
}

function oynatmayiDurdur() {
    caliyorMu = false; if (mevcutSes) { mevcutSes.pause(); }
    const buton = document.getElementById("anaOynatBtn"); const ikon = document.getElementById("butonIkonu");
    if(buton && ikon) { buton.classList.remove("caliyor");
    ikon.innerHTML = '<path d="M8 5v14l11-7z"/>'; }
    document.querySelectorAll('.ayet-kart').forEach(k => k.classList.remove('aktif-oynatilan'));
    document.querySelectorAll('.satirici-meal-kutusu').forEach(k => k.style.display = "none");
}
</script>
</body>
</html>"""
    print(html_icerik)

def form_verisi_oku():
    method = os.environ.get('REQUEST_METHOD', 'GET').upper()
    params = {}

    if method == 'POST':
        content_length = os.environ.get('CONTENT_LENGTH', '').strip()
        content_type = os.environ.get('CONTENT_TYPE', '')

        if content_length and content_length.isdigit():
            raw = sys.stdin.buffer.read(int(content_length)).decode('utf-8', errors='replace')
        elif 'multipart/form-data' in content_type:
            fs = cgi.FieldStorage()
            return {k: fs.getvalue(k, '') for k in fs.keys()}
        else:
            try:
                raw = sys.stdin.read()
            except Exception:
                raw = ''

        if 'multipart/form-data' in content_type:
            import io
            environ = os.environ.copy()
            environ['CONTENT_LENGTH'] = str(len(raw.encode('utf-8')))
            fs = cgi.FieldStorage(fp=io.BytesIO(raw.encode('utf-8')), environ=environ)
            return {k: fs.getvalue(k, '') for k in fs.keys()}

        for part in raw.split('&'):
            if '=' in part:
                k, v = part.split('=', 1)
                params[urllib.parse.unquote_plus(k)] = urllib.parse.unquote_plus(v)

    elif method == 'GET':
        qs = os.environ.get('QUERY_STRING', '')
        for part in qs.split('&'):
            if '=' in part:
                k, v = part.split('=', 1)
                params[urllib.parse.unquote_plus(k)] = urllib.parse.unquote_plus(v)

    return params

def main():
    try:
        method = os.environ.get('REQUEST_METHOD', 'GET').upper()

        if method == 'GET':
            arayuzu_bas()
            return

        params = form_verisi_oku()
        aksiyon = params.get('aksiyon', '')

        if not aksiyon:
            arayuzu_bas()
            return

        print("Content-Type: application/json; charset=utf-8\n")

        if aksiyon == "sureler":
            liste = [{"no": i+1, "tr": s["tr"], "arapca": s["ar"]} for i, s in enumerate(SURE_LISTESI)]
            print(json.dumps(liste, ensure_ascii=False))

        elif aksiyon == "diller":
            print(json.dumps(DIL_VE_MEALLER, ensure_ascii=False))

        elif aksiyon == "getir":
            try:
                sure_no = int(params.get('sure', '1'))
                dil = params.get('dil', 'tr')
                meal = params.get('meal', 'diyanet')
                okuyucu = params.get('okuyucu', 'Abu%20Bakr%20Ash-Shaatree_128kbps')

                if dil == "arapca":
                    edition = "quran-uthmani"
                else:
                    if dil not in DIL_VE_MEALLER or meal not in DIL_VE_MEALLER[dil]["mealler"]:
                        raise ValueError(f"Geçersiz seçim: {dil}/{meal}")
                    edition = DIL_VE_MEALLER[dil]["mealler"][meal]["edition"]

                ayahs = api_sure_getir(sure_no, edition)

                cevap = []
                for ayah in ayahs:
                    ayet_no = ayah["numberInSurah"]
                    metin = ayah["text"]
                    ses_url = f"https://everyayah.com/data/{okuyucu}/{sure_no:03d}{ayet_no:03d}.mp3"
                    cevap.append({
                        "ayet_no": ayet_no,
                        "metin": metin,
                        "ses": ses_url
                    })
                print(json.dumps(cevap, ensure_ascii=False))

            except Exception as e:
                print(json.dumps({"hata": str(e)}, ensure_ascii=False))

    except Exception as e:
        print("Content-Type: text/plain; charset=utf-8\n")
        print("Kritik CGI Hatası:")
        print(str(e))

if __name__ == "__main__":
    main()
