import telebot
from telebot import types
import requests
import json
import sqlite3
import os
import re
import html
import time
import threading
import csv
import uuid
from io import BytesIO, StringIO
from gtts import gTTS
from threading import Thread
from flask import Flask, render_template_string

# ==================== 🌐 24/7 KEEP ALIVE & MINI APP WEB SERVER ====================
app = Flask('')
BOT_START_TIME = time.time()

# 🌐 इन-मेमोरी वेब रिपोर्ट स्टोरेज (Zero-Error Full Reports)
web_reports = {}

@app.route('/')
def home():
    return "⚡ Sandesh Ultra-VIP AI & Lookup Bot is Running 24/7!"

@app.route('/report/<report_id>')
def view_report(report_id):
    report = web_reports.get(report_id)
    if not report:
        return """
        <!DOCTYPE html>
        <html>
        <head><meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>body{background:#0b0f19;color:#fff;font-family:sans-serif;text-align:center;padding:50px;}</style>
        </head><body><h2>⏳ Report Expired or Not Found</h2><p>कृपया बॉट में जाकर दोबारा सर्च करें।</p></body></html>
        """, 404
    html_template = """
    <!DOCTYPE html>
    <html lang="hi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{{ service_name }} - VIP Report</title>
        <script src="https://telegram.org/js/telegram-web-app.js"></script>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { background: #0a0e17; color: #e2e8f0; font-family: 'Segoe UI', sans-serif; padding: 16px; }
            .card { background: #111827; border: 1px solid #00f2ff44; border-radius: 16px; padding: 18px; max-width: 720px; margin: 0 auto; box-shadow: 0 0 24px rgba(0,242,255,0.12); }
            .header { text-align: center; border-bottom: 1px solid #1f2937; padding-bottom: 12px; margin-bottom: 16px; }
            .header h2 { color: #00f2ff; font-size: 20px; letter-spacing: 1px; }
            .meta { font-size: 13px; color: #94a3b8; margin-top: 6px; }
            pre { background: #070a10; color: #38bdf8; padding: 14px; border-radius: 10px; overflow-x: auto; font-size: 13px; line-height: 1.5; border: 1px solid #1e293b; white-space: pre-wrap; word-wrap: break-word; }
            .btn { display: block; width: 100%; margin-top: 14px; padding: 12px; border: none; border-radius: 10px; background: linear-gradient(90deg, #00f2ff, #2563eb); color: #000; font-weight: bold; font-size: 15px; cursor: pointer; }
            .footer { text-align: center; margin-top: 14px; font-size: 12px; color: #64748b; }
        </style>
    </head>
    <body>
        <div class="card">
            <div class="header">
                <h2>⚡ {{ service_name }} REPORT</h2>
                <div class="meta">Query: <b>{{ query }}</b> | By: <b>{{ user_name }}</b></div>
            </div>
            <pre id="rawData">{{ data }}</pre>
            <button class="btn" onclick="copyData()">📋 1-CLICK COPY FULL REPORT</button>
            <div class="footer">👑 ADMIN: {{ admin_name }} ({{ admin_tag }})</div>
        </div>
        <script>
            if (window.Telegram && window.Telegram.WebApp) {
                window.Telegram.WebApp.ready();
                window.Telegram.WebApp.expand();
            }
            function copyData() {
                const txt = document.getElementById('rawData').innerText;
                navigator.clipboard.writeText(txt).then(() => {
                    alert('✅ Report Copied Successfully!');
                });
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(
        html_template,
        service_name=report['service_name'],
        query=report['query'],
        user_name=report['user_name'],
        data=report['data'],
        admin_name=DEVELOPER_NAME,
        admin_tag=DEVELOPER_TAG
    )

@app.route('/status')
def live_status():
    rows = []
    for key, val in API_CONFIG.items():
        state = "ONLINE" if is_api_active(key) else "OFFLINE (Admin Disabled)"
        color = "#22c55e" if is_api_active(key) else "#ef4444"
        rows.append(f"<tr><td>{val['name']}</td><td style='color:{color};font-weight:bold'>{state}</td></tr>")
    return f"""
    <html><head><meta name='viewport' content='width=device-width,initial-scale=1'>
    <style>body{{background:#0a0e17;color:#fff;font-family:sans-serif;padding:20px}}
    table{{width:100%;max-width:600px;margin:auto;border-collapse:collapse;background:#111827;border-radius:10px;overflow:hidden}}
    th,td{{padding:10px;border-bottom:1px solid #1f2937;text-align:left}}</style></head>
    <body><h2 style='text-align:center;color:#00f2ff'>⚡ LIVE API STATUS</h2>
    <table><tr><th>Service</th><th>Status</th></tr>{''.join(rows)}</table></body></html>
    """

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.daemon = True
    t.start()

keep_alive()

# ==================== ⚙️ CONFIGURATION ====================
BOT_TOKEN = "8852300357:AAHHfKP6qsbdJcNXhZP0UWIqTWrAWgSA2n4"
GEMINI_API_KEY = "AIzaSyBGHMiYdpiIgYKjtiMUlsPC9Iv8AylaSls"
ADMIN_ID = 1752541652

DEVELOPER_NAME = "SANDESH SINGH"
DEVELOPER_TAG = "@SANDESH870"
ADMIN_PROFILE_URL = "https://t.me/SANDESH870"

# Render/Public URL (Telegram Mini App के लिए)
PUBLIC_BASE_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")

AUTO_DELETE_SECONDS = 15

user_chat_history = {}
ai_disabled_users = set()
admin_reply_map = {}

# 🖼️ Ultra-HD 3D Neon & Cyberpunk Banner Images
WELCOME_3D_PHOTO = "https://images.unsplash.com/photo-1634017839464-5c339ebe3cb4?auto=format&fit=crop&w=1000&q=90"
RESULT_3D_PHOTO = "https://images.unsplash.com/photo-1618005198919-d3d4b5a92ead?auto=format&fit=crop&w=1000&q=90"
LOCK_3D_PHOTO = "https://images.unsplash.com/photo-1639322537228-f710d846310a?auto=format&fit=crop&w=1000&q=90"

# 📢 3 Channels List
CHANNELS = [
    {
        "name": "🔥 JOIN CHANNEL 1 ↗",
        "url": "https://t.me/Dracula_injector_selller",
        "id": -1002649665421
    },
    {
        "name": "⚡ JOIN CHANNEL 2 ↗",
        "url": "https://t.me/+NJstT20iTmozYjc1",
        "id": -1003280242572
    },
    {
        "name": "💎 JOIN CHANNEL 3 ↗",
        "url": "https://t.me/SANDESH_VIP_MOD02",
        "id": -1002589313551
    }
]
CHANNEL_IDS = {ch["id"] for ch in CHANNELS}

# ✨ ULTRA PREMIUM CUSTOM EMOJI IDS
PREMIUM_EMOJIS = {
    "user": ("5368324170671202286", "👤"),
    "lock": ("5440621591387980068", "🔐"),
    "join": ("5372981976804366741", "📢"),
    "verify": ("5206607081334906820", "✅"),
    "crown": ("5217822164362739968", "👑"),
    "bolt": ("5456140674028019486", "⚡"),
    "search": ("5188311512791393083", "🔍"),
    "fire": ("5424972470023104089", "🔥"),
    "star": ("5334882760735598374", "🌟"),
    "mic": ("5350452584119279096", "🎙️"),
    "rocket": ("5445284980978621387", "🚀"),
    "shield": ("5397782960512444700", "🛡️")
}

def em(key, use_premium=True):
    eid, fallback = PREMIUM_EMOJIS.get(key, ("", "✨"))
    if use_premium and eid:
        return f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>'
    return fallback

def admin_footer(use_premium=True):
    return (
        f"\n━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{em('crown', use_premium)} <b>ADMIN :</b> <a href='{ADMIN_PROFILE_URL}'><b>{DEVELOPER_NAME}</b></a> ({DEVELOPER_TAG})"
    )

# ⏳ स्मार्ट ऑटो-डिलीट टाइमर (सिर्फ़ आम यूज़र्स के लिए, एडमिन का डेटा सुरक्षित रहेगा)
def auto_delete_msg(chat_id, message_id, delay_seconds=None):
    if chat_id == ADMIN_ID:
        return
    if delay_seconds is None:
        delay_seconds = get_auto_delete_seconds()
    if delay_seconds <= 0:
        return
    def delete_job():
        time.sleep(delay_seconds)
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass
    threading.Thread(target=delete_job, daemon=True).start()

# 🔗 All 20 API Endpoints Mapped
API_CONFIG = {
    "rc": {"url": "https://vehicle-to-full-detils-api.dohfyogisyidydydz.workers.dev/?vehicle={query}", "name": "🚗 Vehicle RC", "example": "WB26AW3880"},
    "rc2": {"url": "https://leakinfo.pro/api/vehicle_v2.php?key=DARKded60c37&vehicle={query}", "name": "🚘 RC v2", "example": "WB26AW3880"},
    "smcv1": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=smcv1&query={query}", "name": "🚙 SMC v1", "example": "WB26AW3880"},
    "vehiclenum": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=vehiclenum&query={query}", "name": "🔢 Vehicle Num", "example": "WB26AW3880"},
    "v2n": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=v2n&query={query}", "name": "📲 V2N Lookup", "example": "WB26AW3880"},
    "number": {"url": "https://dark-info.site/test/api.php?key=Dark-info%3F008&num={query}", "name": "📱 Number Info", "example": "9093614290"},
    "numberv2": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=numberv2&query={query}", "name": "📞 Number v2", "example": "9093614290"},
    "numtoupi": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=numtoupi&query={query}", "name": "💳 Num to UPI", "example": "6296362230"},
    "pan": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=pan&query={query}", "name": "🪪 PAN Info", "example": "CFXPV5799D"},
    "pan2": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=pan2&query={query}", "name": "🆔 PAN v2", "example": "CFXPV5799D"},
    "hp": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=hp&query={query}", "name": "⛽ HP Gas Info", "example": "7074578844"},
    "family": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=family&query={query}", "name": "👨‍👩‍👧‍👦 Family Info", "example": "[12-Digit Number]"},
    "ration": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=ration&query={query}", "name": "🌾 Ration Info", "example": "[12-Digit Number]"},
    "lpg": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=lpg&query={query}", "name": "🔥 LPG Info", "example": "1234567890"},
    "ip": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=ip&query={query}", "name": "🌐 IP Info", "example": "122.183.39.132"},
    "vehiclechallan": {"url": "https://api.allprinthub.in/api?=challan&key=Ronak_api&v={query}", "name": "🚨 Vehicle Challan", "example": "HR26EV0001"},
    "tgid": {"url": "https://dark-info.site/tgi/api.php?key=%3F%3F%3F827%21%29%2B%2B%26%26&num={query}", "name": "🤖 TG ID Info", "example": "8269316828"},
    "tgusername": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=tgusername&query={query}", "name": "👤 TG Username", "example": "username likhiye"},
    "aadhar": {"url": "{query}", "name": "🆔 Aadhaar Info", "example": "[12-Digit Number]"},
    "all": {"url": "https://admin.gbssystems.com/public/gateway/apiv1/api.php?key=9NXZC&cmd=all&query={query}", "name": "⚡ All Info", "example": "9093614290"}
}

bot = telebot.TeleBot(BOT_TOKEN)
user_states = {}
voice_enabled_users = set()

# ==================== 🧠 GEMINI CONVERSATIONAL AI ENGINE ====================
def ask_sandesh_ai(user_id, user_name, user_query):
    history = user_chat_history.get(user_id, [])
    history_text = "\n".join(history[-6:])

    system_prompt = (
        f"तुम 'SANDESH VIP AI' हो, जिसे {DEVELOPER_NAME} ({DEVELOPER_TAG}) ने बनाया है। "
        f"तुम बिल्कुल एक स्मार्ट, दोस्ताना और समझदार AI असिस्टेंट की तरह बात करते हो। "
        f"यूज़र का नाम {user_name} है। यूज़र जिस भाषा (हिंदी, हिंग्लिश या इंग्लिश) में बात करे, उसी अंदाज़ में सटीक, साफ़ और मददगार जवाब दो। "
        f"जवाब बहुत लंबा न रखें (अधिकतम 150-200 शब्दों में रखें) ताकि टेलीग्राम पर पढ़ने में अच्छा लगे।\n\n"
        f"पिछली बातचीत:\n{history_text}\n"
        f"यूज़र ({user_name}): {user_query}\n"
        f"SANDESH VIP AI:"
    )

    try:
        api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": GEMINI_API_KEY
        }
        payload = {
            "contents": [{"parts": [{"text": system_prompt}]}]
        }
        res = requests.post(api_url, headers=headers, json=payload, timeout=20)
        data = res.json()
        reply_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        history.append(f"User: {user_query}")
        history.append(f"AI: {reply_text}")
        user_chat_history[user_id] = history[-8:]
        return html.escape(reply_text)
    except Exception as e:
        print(f"[Gemini AI Error]: {e}")
        return "भाई अभी AI सर्वर पर थोड़ा लोड है, कृपया कुछ सेकंड बाद फिर से पूछें या नीचे दिए गए मेनू से कोई सर्विस चुनें!"

# ==================== 🎙️ VOICE ASSISTANT ENGINE ====================
def send_voice_summary(chat_id, text_to_speak, caption="🎙️ AI Voice Information Assistant"):
    try:
        clean_speech = re.sub(r'<[^>]+>', '', text_to_speak)[:450]
        tts = gTTS(text=clean_speech, lang='hi', slow=False)
        audio_fp = BytesIO()
        tts.write_to_fp(audio_fp)
        audio_fp.seek(0)
        audio_fp.name = "assistant_report.ogg"
        return bot.send_voice(
            chat_id=chat_id,
            voice=audio_fp,
            caption=f"{caption}\n👑 <b>Admin:</b> {DEVELOPER_NAME} ({DEVELOPER_TAG})",
            parse_mode='HTML'
        )
    except Exception as e:
        print(f"[Voice Assistant Error]: {e}")
        return None

def extract_summary_for_voice(service_name, query, raw_data):
    clean_service = re.sub(r'[^\w\s]', '', service_name).strip()
    if isinstance(raw_data, dict):
        important_keys = ['name', 'full_name', 'owner_name', 'operator', 'circle', 'address', 'state', 'status', 'rc_status', 'model', 'maker_model']
        spoken_parts = []
        def find_fields(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if any(ik in str(k).lower() for ik in important_keys) and v and not isinstance(v, (dict, list)):
                        spoken_parts.append(f"{k}: {v}")
                    elif isinstance(v, (dict, list)):
                        find_fields(v)
            elif isinstance(obj, list):
                for item in obj[:2]:
                    find_fields(item)
        find_fields(raw_data)
        if spoken_parts:
            details_text = ", ".join(spoken_parts[:4])
            return f"नमस्ते! {clean_service} की रिपोर्ट तैयार है। क्वेरी {query} के लिए मुख्य जानकारी यह है: {details_text}।"
    return f"नमस्ते! {clean_service} की रिपोर्ट तैयार है। आपकी क्वेरी {query} का पूरा डेटा स्क्रीन पर भेज दिया गया है।"

# 🛡️ स्मार्ट प्रीमियम सेंडर (Zero Caption-Length Error Protection)
def send_vip_photo(chat_id, photo_url, caption_builder, reply_to_id=None, markup=None):
    try:
        cap = caption_builder(True)
        if len(cap) > 1000:
            cap = caption_builder(False)[:980]
        return bot.send_photo(
            chat_id=chat_id,
            photo=photo_url,
            caption=cap,
            reply_to_message_id=reply_to_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    except Exception:
        cap_fb = caption_builder(False)
        if len(cap_fb) > 1000:
            cap_fb = cap_fb[:980]
        return bot.send_photo(
            chat_id=chat_id,
            photo=photo_url,
            caption=cap_fb,
            reply_to_message_id=reply_to_id,
            reply_markup=markup,
            parse_mode='HTML'
        )

def send_vip_message(chat_id, text_builder, reply_to_id=None, markup=None):
    try:
        txt = text_builder(True)
        return bot.send_message(
            chat_id=chat_id,
            text=txt,
            reply_to_message_id=reply_to_id,
            reply_markup=markup,
            parse_mode='HTML',
            disable_web_page_preview=True
        )
    except Exception:
        return bot.send_message(
            chat_id=chat_id,
            text=text_builder(False),
            reply_to_message_id=reply_to_id,
            reply_markup=markup,
            parse_mode='HTML',
            disable_web_page_preview=True
        )

# ==================== 🗄️ DATABASE SETUP ====================
conn = sqlite3.connect("bot_users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS stats (id INTEGER PRIMARY KEY, total_searches INTEGER DEFAULT 0)")
cursor.execute("INSERT OR IGNORE INTO stats (id, total_searches) VALUES (1, 0)")
cursor.execute("CREATE TABLE IF NOT EXISTS bot_settings (setting TEXT PRIMARY KEY, value TEXT NOT NULL)")
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('maintenance', '0')")
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('auto_delete', ?)", (str(AUTO_DELETE_SECONDS),))
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('coin_system', '1')")
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('referral_system', '1')")
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('ads_enabled', '0')")
cursor.execute("INSERT OR IGNORE INTO bot_settings (setting, value) VALUES ('ad_text', '🔥 Sponsored: Join @SANDESH_VIP_MOD02 for VIP tools!')")
cursor.execute("CREATE TABLE IF NOT EXISTS api_status (api_key TEXT PRIMARY KEY, is_active INTEGER DEFAULT 1)")
cursor.execute("CREATE TABLE IF NOT EXISTS search_cache (service_key TEXT, query TEXT, result TEXT, PRIMARY KEY (service_key, query))")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS redeem_keys (
        code TEXT PRIMARY KEY,
        coins INTEGER NOT NULL,
        is_used INTEGER DEFAULT 0,
        used_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
conn.commit()

# Safely add new economy/referral columns to existing users table
for col_sql in [
    "ALTER TABLE users ADD COLUMN coins INTEGER DEFAULT 10",
    "ALTER TABLE users ADD COLUMN referred_by INTEGER",
    "ALTER TABLE users ADD COLUMN ref_rewarded INTEGER DEFAULT 0",
    "ALTER TABLE users ADD COLUMN is_penalized INTEGER DEFAULT 0",
    "ALTER TABLE users ADD COLUMN total_searches INTEGER DEFAULT 0",
]:
    try:
        cursor.execute(col_sql)
    except Exception:
        pass
conn.commit()

def init_api_status():
    for key in API_CONFIG.keys():
        cursor.execute("INSERT OR IGNORE INTO api_status (api_key, is_active) VALUES (?, 1)", (key,))
    conn.commit()

init_api_status()

def get_setting(name, default="0"):
    cursor.execute("SELECT value FROM bot_settings WHERE setting = ?", (name,))
    row = cursor.fetchone()
    return row[0] if row else default

def set_setting(name, value):
    cursor.execute("INSERT OR REPLACE INTO bot_settings (setting, value) VALUES (?, ?)", (name, str(value)))
    conn.commit()

def get_auto_delete_seconds():
    try:
        return int(get_setting('auto_delete', str(AUTO_DELETE_SECONDS)))
    except Exception:
        return AUTO_DELETE_SECONDS

def set_auto_delete_seconds(sec):
    set_setting('auto_delete', str(sec))

def coin_system_enabled():
    return get_setting('coin_system', '1') == '1'

def referral_system_enabled():
    return get_setting('referral_system', '1') == '1'

def ads_enabled():
    return get_setting('ads_enabled', '0') == '1'

def get_ad_text():
    return get_setting('ad_text', '🔥 Sponsored: Join @SANDESH_VIP_MOD02 for VIP tools!')

def is_api_active(api_key):
    cursor.execute("SELECT is_active FROM api_status WHERE api_key = ?", (api_key,))
    row = cursor.fetchone()
    return bool(row[0]) if row else True

def toggle_api_status(api_key):
    cursor.execute("SELECT is_active FROM api_status WHERE api_key = ?", (api_key,))
    row = cursor.fetchone()
    new_state = 0 if (row and row[0] == 1) else 1
    cursor.execute("INSERT OR REPLACE INTO api_status (api_key, is_active) VALUES (?, ?)", (api_key, new_state))
    conn.commit()
    return new_state

def get_cached_result(service_key, query):
    cursor.execute("SELECT result FROM search_cache WHERE service_key = ? AND query = ?", (service_key, query.lower()))
    row = cursor.fetchone()
    return row[0] if row else None

def save_cached_result(service_key, query, result_text):
    cursor.execute("INSERT OR REPLACE INTO search_cache (service_key, query, result) VALUES (?, ?, ?)", (service_key, query.lower(), result_text))
    conn.commit()

def maintenance_enabled():
    return get_setting('maintenance', '0') == '1'

def set_maintenance(enabled):
    set_setting('maintenance', '1' if enabled else '0')

def add_user(user_id, username, first_name, referred_by=None):
    cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    exists = cursor.fetchone()
    if not exists:
        ref_val = referred_by if (referred_by and referred_by != user_id) else None
        cursor.execute(
            "INSERT INTO users (user_id, username, first_name, coins, referred_by, ref_rewarded, is_penalized, total_searches) VALUES (?, ?, ?, 10, ?, 0, 0, 0)",
            (user_id, username or "None", first_name or "User", ref_val)
        )
    else:
        cursor.execute("UPDATE users SET username = ?, first_name = ? WHERE user_id = ?",
                       (username or "None", first_name or "User", user_id))
    conn.commit()

def get_user_data(user_id):
    cursor.execute("SELECT user_id, username, first_name, coins, referred_by, ref_rewarded, is_penalized, total_searches FROM users WHERE user_id = ?", (user_id,))
    return cursor.fetchone()

def update_coins(user_id, delta):
    cursor.execute("UPDATE users SET coins = COALESCE(coins, 0) + ? WHERE user_id = ?", (delta, user_id))
    conn.commit()

def get_all_users():
    cursor.execute("SELECT user_id FROM users")
    return [row[0] for row in cursor.fetchall()]

def increment_search(user_id=None):
    cursor.execute("UPDATE stats SET total_searches = total_searches + 1 WHERE id = 1")
    if user_id:
        cursor.execute("UPDATE users SET total_searches = COALESCE(total_searches, 0) + 1 WHERE user_id = ?", (user_id,))
    conn.commit()

def get_stats():
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT total_searches FROM stats WHERE id = 1")
    total_searches = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM search_cache")
    cached_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM redeem_keys WHERE is_used = 0")
    unused_keys = cursor.fetchone()[0]
    uptime_sec = int(time.time() - BOT_START_TIME)
    hours, rem = divmod(uptime_sec, 3600)
    minutes, seconds = divmod(rem, 60)
    uptime_str = f"{hours}h {minutes}m {seconds}s"
    return total_users, total_searches, cached_count, unused_keys, uptime_str

# ==================== 🛡️ STRICT FORCE JOIN & ANTI-CHEAT ====================
def check_all_joined(user_id, force_check_admin=False):
    if user_id == ADMIN_ID and not force_check_admin:
        return True
    for ch in CHANNELS:
        try:
            member = bot.get_chat_member(ch["id"], user_id)
            if member.status in ['left', 'kicked']:
                return False
        except Exception as e:
            print(f"[Force-Join Check Warning] {ch['name']} ({ch['id']}): {e}")
            return False
    return True

def reward_referrer_if_eligible(user_id):
    user = get_user_data(user_id)
    if not user:
        return
    referred_by, ref_rewarded = user[4], user[5]
    if referred_by and ref_rewarded == 0 and referral_system_enabled():
        cursor.execute("UPDATE users SET ref_rewarded = 1, is_penalized = 0 WHERE user_id = ?", (user_id,))
        conn.commit()
        update_coins(referred_by, 10)
        try:
            bot.send_message(
                referred_by,
                f"<blockquote>🎉 <b>+10 COINS EARNED!</b>\nAapke referral ne sabhi 3 channels join kar liye hain.{admin_footer(False)}</blockquote>",
                parse_mode='HTML',
                disable_web_page_preview=True
            )
        except Exception:
            pass

# 🚨 ANTI-CHEAT: Track channel leave across all 3 channels (-10 coins to referrer, can go negative)
@bot.chat_member_handler()
def handle_channel_leave(update: types.ChatMemberUpdated):
    try:
        if update.chat.id not in CHANNEL_IDS:
            return
        user_id = update.new_chat_member.user.id
        old_status = update.old_chat_member.status
        new_status = update.new_chat_member.status

        user = get_user_data(user_id)
        if not user:
            return
        referred_by, ref_rewarded, is_penalized = user[4], user[5], user[6]

        if old_status in ('member', 'administrator', 'creator') and new_status in ('left', 'kicked'):
            if referred_by and ref_rewarded == 1 and is_penalized == 0:
                cursor.execute("UPDATE users SET is_penalized = 1, ref_rewarded = 0 WHERE user_id = ?", (user_id,))
                conn.commit()
                update_coins(referred_by, -10)
                try:
                    bot.send_message(
                        referred_by,
                        f"<blockquote>⚠️ <b>-10 COINS PENALTY!</b>\nAapke refer kiye hue ek user ne channel leave kar diya hai.{admin_footer(False)}</blockquote>",
                        parse_mode='HTML',
                        disable_web_page_preview=True
                    )
                except Exception:
                    pass
    except Exception as e:
        print(f"[Chat Member Leave Error]: {e}")

def make_btn(text, callback_data=None, url=None, style=None):
    try:
        if url:
            return types.InlineKeyboardButton(text=text, url=url, style=style)
        return types.InlineKeyboardButton(text=text, callback_data=callback_data, style=style)
    except TypeError:
        if url:
            return types.InlineKeyboardButton(text=text, url=url)
        return types.InlineKeyboardButton(text=text, callback_data=callback_data)

def force_join_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    b1 = make_btn("JOIN 1 ↗", url=CHANNELS[0]["url"], style="primary")
    b2 = make_btn("JOIN 2 ↗", url=CHANNELS[1]["url"], style="primary")
    b3 = make_btn("JOIN 3 ↗", url=CHANNELS[2]["url"], style="primary")
    v_btn = make_btn("🛡️ VERIFY ACCESS", callback_data="verify_channels", style="success")
    c_btn = make_btn(f"👑 ADMIN ({DEVELOPER_TAG})", url=ADMIN_PROFILE_URL, style="primary")
    markup.add(b1, b2)
    markup.add(b3)
    markup.add(v_btn)
    markup.add(c_btn)
    return markup

def send_force_join_screen(chat_id, first_name, reply_to_id=None):
    def build_join_box(p):
        return (
            f"<blockquote>"
            f"╔══════════════════════╗\n"
            f"   {em('lock', p)} <b>ACCESS RESTRICTED</b> {em('lock', p)}\n"
            f"╚══════════════════════╝\n\n"
            f"{em('user', p)} <b>HELLO, {html.escape(first_name)}!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{em('fire', p)} <b>TO UNLOCK ALL 20 VIP LOOKUP TOOLS &amp; AI CHAT, JOIN ALL 3 CHANNELS BELOW:</b>\n\n"
            f"{em('join', p)} <b>1.</b> <a href='{CHANNELS[0]['url']}'><b>VIP CHANNEL 01</b></a>\n"
            f"{em('join', p)} <b>2.</b> <a href='{CHANNELS[1]['url']}'><b>VIP PRIVATE HUB 02</b></a>\n"
            f"{em('join', p)} <b>3.</b> <a href='{CHANNELS[2]['url']}'><b>VIP MODS &amp; TOOLS 03</b></a>\n\n"
            f"{em('bolt', p)} <b>AFTER JOINING ALL 3, TAP</b> <b>[VERIFY ACCESS]</b> {em('verify', p)}"
            f"{admin_footer(p)}"
            f"</blockquote>"
        )
    send_vip_photo(chat_id, LOCK_3D_PHOTO, build_join_box, reply_to_id=reply_to_id, markup=force_join_markup())

def user_main_markup(user_id=None):
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = []
    for key, val in API_CONFIG.items():
        status_dot = "" if is_api_active(key) else " 🔴"
        buttons.append(make_btn(f"{val['name']}{status_dot}", callback_data=f"svc_{key}", style="primary"))
    for i in range(0, len(buttons), 2):
        if i + 1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])

    # Economy & Referral buttons
    b_coins = make_btn("💰 MY COINS", callback_data="my_coins", style="success")
    b_redeem = make_btn("🎁 REDEEM KEY", callback_data="redeem_key", style="primary")
    b_ref = make_btn("🔗 REFERRAL LINK", callback_data="my_referral", style="primary")

    ai_status = "🤖 AI CHAT: ON" if (user_id not in ai_disabled_users) else "🤖 AI CHAT: OFF"
    voice_status = "🎙️ VOICE: ON" if (user_id in voice_enabled_users) else "🎙️ VOICE: OFF"
    b_ai = make_btn(ai_status, callback_data="toggle_ai", style="success")
    b_voice = make_btn(voice_status, callback_data="toggle_voice", style="success")
    b_support = make_btn("💬 MESSAGE ADMIN (DIRECT)", callback_data="msg_admin", style="success")
    b_contact = make_btn(f"👑 ADMIN ({DEVELOPER_TAG})", url=ADMIN_PROFILE_URL, style="primary")
    b_chan = make_btn("📢 OFFICIAL CHANNEL", url=CHANNELS[0]["url"], style="primary")
    markup.add(b_coins, b_redeem)
    markup.add(b_ref)
    markup.add(b_ai, b_voice)
    markup.add(b_support)
    markup.add(b_contact, b_chan)
    return markup

def admin_panel_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    b1 = types.InlineKeyboardButton("📊 STATS", callback_data="admin_stats")
    b2 = types.InlineKeyboardButton("📢 BROADCAST", callback_data="admin_broadcast")
    coin_text = "🪙 COINS: ON" if coin_system_enabled() else "🪙 COINS: OFF"
    ref_text = "🔗 REF: ON" if referral_system_enabled() else "🔗 REF: OFF"
    b_coin = types.InlineKeyboardButton(coin_text, callback_data="admin_toggle_coin")
    b_ref = types.InlineKeyboardButton(ref_text, callback_data="admin_toggle_ref")
    b_addc = types.InlineKeyboardButton("➕ ADD COINS", callback_data="admin_add_coins")
    b_genk = types.InlineKeyboardButton("🔑 GEN KEY", callback_data="admin_gen_key")
    ads_text = "📢 ADS: ON" if ads_enabled() else "📢 ADS: OFF"
    b_ads = types.InlineKeyboardButton(ads_text, callback_data="admin_toggle_ads")
    b_setad = types.InlineKeyboardButton("📝 SET AD", callback_data="admin_set_ad")
    status_text = "🔴 MAINT: ON" if maintenance_enabled() else "🟢 MAINT: OFF"
    b3 = types.InlineKeyboardButton(status_text, callback_data="admin_toggle_maint")
    b4 = types.InlineKeyboardButton("⚡ MANAGE APIS", callback_data="admin_manage_apis")
    b5 = types.InlineKeyboardButton("👥 USER LIST", callback_data="admin_users")
    b6 = types.InlineKeyboardButton("📤 EXPORT CSV", callback_data="admin_export_csv")
    t_sec = get_auto_delete_seconds()
    t_label = f"⏳ TIMER: {t_sec}s" if t_sec > 0 else "⏳ TIMER: OFF"
    b7 = types.InlineKeyboardButton(t_label, callback_data="admin_cycle_timer")
    b8 = types.InlineKeyboardButton("📡 API PING", callback_data="admin_api_ping")
    b9 = types.InlineKeyboardButton("🔒 TEST JOIN UI", callback_data="admin_test_join")
    b10 = types.InlineKeyboardButton("❌ CLOSE", callback_data="close_panel")
    markup.add(b1, b2)
    markup.add(b_coin, b_ref)
    markup.add(b_addc, b_genk)
    markup.add(b_ads, b_setad)
    markup.add(b3, b4)
    markup.add(b5, b6)
    markup.add(b7, b8)
    markup.add(b9, b10)
    return markup

def api_manager_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = []
    for key, val in API_CONFIG.items():
        active = is_api_active(key)
        status_label = "🟢 ON" if active else "🔴 OFF"
        btns.append(types.InlineKeyboardButton(f"{val['name']} ({status_label})", callback_data=f"toggle_api_{key}"))
    for i in range(0, len(btns), 2):
        if i + 1 < len(btns):
            markup.add(btns[i], btns[i+1])
        else:
            markup.add(btns[i])
    markup.add(types.InlineKeyboardButton("🔙 BACK TO ADMIN PANEL", callback_data="admin_back"))
    return markup

# ==================== 🚀 COMMAND HANDLERS ====================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    first_name = (message.from_user.first_name or "USER").upper()
    args = message.text.split()
    referred_by = None
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            ref_id = int(args[1].replace("ref_", ""))
            if ref_id != user_id:
                referred_by = ref_id
        except ValueError:
            pass

    add_user(user_id, message.from_user.username, first_name, referred_by)

    if maintenance_enabled() and user_id != ADMIN_ID:
        send_vip_message(
            message.chat.id,
            lambda p: f"<blockquote>{em('lock', p)} <b>BOT UNDER MAINTENANCE</b>\n━━━━━━━━━━━━━━━━━━━━━━\nPLEASE TRY AGAIN LATER.{admin_footer(p)}</blockquote>",
            reply_to_id=message.message_id
        )
        return

    if not check_all_joined(user_id):
        send_force_join_screen(message.chat.id, first_name, reply_to_id=message.message_id)
        return

    reward_referrer_if_eligible(user_id)
    user_states.pop(user_id, None)
    t_sec = get_auto_delete_seconds()
    def build_welcome_caption(p):
        t_l = f"{em('shield', p)} <b>AUTO-CLEAN :</b> {t_sec}s\n" if t_sec > 0 else ""
        return (
            f"<blockquote>"
            f"╔══════════════════════╗\n"
            f"   {em('rocket', p)} <b>VIP INTELLIGENCE &amp; AI HUB</b> {em('rocket', p)}\n"
            f"╚══════════════════════╝\n\n"
            f"{em('star', p)} <b>WELCOME, <a href='tg://user?id={user_id}'>{html.escape(first_name)}</a>!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{em('bolt', p)} <b>20+ ULTRA-FAST LOOKUP APIS UNLOCKED</b>\n"
            f"🪙 <b>COIN RULE :</b> 10 COINS = 10 SEARCHES\n"
            f"🤖 <b>SMART AI CHAT :</b> DIRECT MESSAGE KAREIN\n"
            f"{em('mic', p)} <b>AI VOICE ASSISTANT :</b> AUDIO REPORTS\n"
            f"{t_l}"
            f"{em('verify', p)} <b>STATUS :</b> <b>ONLINE &amp; READY</b>"
            f"{admin_footer(p)}"
            f"</blockquote>"
        )
    send_vip_photo(message.chat.id, WELCOME_3D_PHOTO, build_welcome_caption, reply_to_id=message.message_id, markup=user_main_markup(user_id))

@bot.message_handler(commands=['help'])
def send_help(message):
    send_vip_message(
        message.chat.id,
        lambda p: (
            f"<blockquote>"
            f"{em('star', p)} <b>VIP BOT COMMANDS &amp; HELP</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"• <b>/start</b> — मेन मेनू और सभी टूल्स खोलें\n"
            f"• <b>/support</b> — सीधे एडमिन ({DEVELOPER_TAG}) को मैसेज भेजें\n"
            f"• <b>/clear</b> — AI चैट की पुरानी मेमोरी साफ करें\n"
            f"• <b>/help</b> — यह हेल्प गाइड देखें"
            f"{admin_footer(p)}"
            f"</blockquote>"
        ),
        reply_to_id=message.message_id
    )

@bot.message_handler(commands=['support'])
def support_command(message):
    user_id = message.from_user.id
    user_states[user_id] = "waiting_admin_msg"
    send_vip_message(
        message.chat.id,
        lambda p: (
            f"<blockquote>"
            f"{em('user', p)} <b>DIRECT MESSAGE TO ADMIN</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"अपना मैसेज अभी नीचे लिखें। वह सीधे एडमिन ({DEVELOPER_TAG}) के पास पहुँच जाएगा।\n"
            f"<i>(रद्द करने के लिए /cancel लिखें)</i>"
            f"{admin_footer(p)}"
            f"</blockquote>"
        ),
        reply_to_id=message.message_id
    )

@bot.message_handler(commands=['clear'])
def clear_ai_memory(message):
    user_chat_history.pop(message.from_user.id, None)
    bot.reply_to(message, "🧹 <b>AI Chat Memory Cleared!</b> अब आप नई बातचीत शुरू कर सकते हैं।", parse_mode='HTML')

@bot.message_handler(commands=['testjoin'])
def test_join_preview(message):
    first_name = (message.from_user.first_name or "USER").upper()
    send_force_join_screen(message.chat.id, first_name, reply_to_id=message.message_id)

@bot.message_handler(commands=['users'])
def list_users_cmd(message):
    if message.from_user.id != ADMIN_ID:
        return
    send_users_list(message.chat.id)

def send_users_list(chat_id):
    cursor.execute("SELECT first_name, username, user_id FROM users")
    rows = cursor.fetchall()
    total = len(rows)
    if total == 0:
        bot.send_message(chat_id, "⚠️ अभी कोई यूज़र रजिस्टर्ड नहीं है।")
        return
    text_block = f"<blockquote>👥 <b>TOTAL REGISTERED USERS: {total}</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    for idx, (fname, uname, uid) in enumerate(rows, 1):
        c_name = html.escape(fname or "USER")
        c_user = f"@{uname}" if uname and uname != "None" else "No Username"
        text_block += f"{idx}. <b>{c_name}</b> | {c_user} (<code>{uid}</code>)\n"
        if idx % 40 == 0:
            bot.send_message(chat_id, text_block + "</blockquote>", parse_mode='HTML', disable_web_page_preview=True)
            text_block = "<blockquote>"
    if text_block != "<blockquote>":
        bot.send_message(chat_id, text_block + admin_footer(False) + "</blockquote>", parse_mode='HTML', disable_web_page_preview=True)

def export_users_csv(chat_id):
    cursor.execute("SELECT user_id, username, first_name, coins, total_searches FROM users")
    rows = cursor.fetchall()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["User ID", "Username", "First Name", "Coins", "Total Searches"])
    for r in rows:
        writer.writerow(r)
    bio = BytesIO(output.getvalue().encode('utf-8'))
    bio.name = "bot_users_export.csv"
    bot.send_document(chat_id, bio, caption=f"📤 <b>Total Users Exported:</b> <code>{len(rows)}</code>", parse_mode='HTML')

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(
            message,
            f"<blockquote>❌ <b>ACCESS DENIED!</b>\nYour Telegram ID: <code>{message.from_user.id}</code>{admin_footer(False)}</blockquote>",
            parse_mode='HTML'
        )
        return
    bot.send_message(
        chat_id=message.chat.id,
        text=(
            f"<blockquote>"
            f"╔══════════════════════╗\n"
            f"   👑 <b>ADMIN CONTROL PANEL</b>\n"
            f"╚══════════════════════╝\n\n"
            f"⚡ <b>MANAGE COINS, REFERRALS, ADS, APIS &amp; BROADCASTS:</b>"
            f"{admin_footer(False)}"
            f"</blockquote>"
        ),
        reply_to_message_id=message.message_id,
        reply_markup=admin_panel_markup(),
        parse_mode='HTML',
        disable_web_page_preview=True
    )

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if message.from_user.id != ADMIN_ID:
        return
    msg = bot.reply_to(message, f"<blockquote>📢 <b>SEND BROADCAST MESSAGE:</b>\n(Type /cancel to abort){admin_footer(False)}</blockquote>", parse_mode='HTML', disable_web_page_preview=True)
    bot.register_next_step_handler(msg, process_broadcast)

def process_broadcast(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ Broadcast cancelled.")
        return
    users = get_all_users()
    total = len(users)
    if total == 0:
        bot.reply_to(message, "⚠️ No users found in database.")
        return
    success, failed = 0, 0
    status_msg = bot.reply_to(message, f"⏳ Broadcasting to {total} users...")
    for uid in users:
        try:
            bot.copy_message(chat_id=uid, from_chat_id=message.chat.id, message_id=message.message_id)
            success += 1
        except Exception:
            failed += 1
    bot.edit_message_text(
        f"<blockquote>✅ <b>BROADCAST COMPLETED</b>\n━━━━━━━━━━━━━━━━━━━━━━\n👥 Total: <code>{total}</code>\n🟢 Sent: <code>{success}</code>\n🔴 Failed: <code>{failed}</code>{admin_footer(False)}</blockquote>",
        chat_id=message.chat.id,
        message_id=status_msg.message_id,
        parse_mode='HTML',
        disable_web_page_preview=True
    )

def process_admin_add_coins(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ Cancelled.")
        return
    try:
        parts = message.text.strip().split()
        target_id = int(parts[0])
        amount = int(parts[1])
        add_user(target_id, "None", "User")
        update_coins(target_id, amount)
        bot.reply_to(message, f"✅ User <code>{target_id}</code> ko <b>{amount} coins</b> add kar diye gaye.", parse_mode='HTML')
        try:
            bot.send_message(target_id, f"🎉 Admin ne aapke account mein <b>{amount} coins</b> credit kiye hain!", parse_mode='HTML')
        except Exception:
            pass
    except Exception:
        bot.reply_to(message, "❌ Galat format! Sahi format: <code>USER_ID AMOUNT</code> (e.g. <code>123456789 50</code>)", parse_mode='HTML')

def process_admin_gen_key(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ Cancelled.")
        return
    try:
        coins = int(message.text.strip())
        code = "KEY-" + uuid.uuid4().hex[:8].upper()
        cursor.execute("INSERT INTO redeem_keys (code, coins, is_used) VALUES (?, ?, 0)", (code, coins))
        conn.commit()
        bot.reply_to(
            message,
            f"✅ <b>Redeem Key Generated!</b>\n🔑 Key: <code>{code}</code>\n🪙 Value: <b>{coins} Coins</b>",
            parse_mode='HTML'
        )
    except Exception:
        bot.reply_to(message, "❌ Sirf number dalein (Example: <code>10</code>).", parse_mode='HTML')

def process_admin_set_ad(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ Cancelled.")
        return
    set_setting("ad_text", message.text.strip())
    bot.reply_to(message, f"✅ <b>Ad Text Updated!</b>\n\n{html.escape(message.text.strip())}", parse_mode='HTML')

def process_redeem_key(message):
    if message.text == "/cancel":
        bot.reply_to(message, "❌ Cancelled.")
        return
    code = message.text.strip().upper()
    cursor.execute("SELECT coins, is_used FROM redeem_keys WHERE code = ?", (code,))
    row = cursor.fetchone()
    if not row:
        bot.reply_to(message, "❌ Invalid Redeem Key.")
        return
    coins, is_used = row
    if is_used:
        bot.reply_to(message, "❌ Yeh key pehle hi use ho chuki hai.")
        return
    cursor.execute("UPDATE redeem_keys SET is_used = 1, used_by = ? WHERE code = ?", (message.from_user.id, code))
    conn.commit()
    add_user(message.from_user.id, message.from_user.username, (message.from_user.first_name or "USER").upper())
    update_coins(message.from_user.id, coins)
    bot.reply_to(message, f"✅ Key redeemed! Aapke balance mein <b>+{coins} coins</b> add ho gaye.", parse_mode='HTML')

# ==================== 🔘 CALLBACK HANDLERS ====================
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    first_name = (call.from_user.first_name or "USER").upper()

    if call.data == "verify_channels":
        if check_all_joined(user_id):
            reward_referrer_if_eligible(user_id)
            bot.answer_callback_query(call.id, "✅ VERIFICATION SUCCESSFUL! ACCESS GRANTED.")
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except Exception:
                pass
            def build_verified_box(p):
                return (
                    f"<blockquote>"
                    f"╔══════════════════════╗\n"
                    f"   {em('verify', p)} <b>VERIFICATION PASSED</b> {em('verify', p)}\n"
                    f"╚══════════════════════╝\n\n"
                    f"{em('star', p)} <b>WELCOME TO VIP PANEL, <a href='tg://user?id={user_id}'>{html.escape(first_name)}</a>!</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"{em('bolt', p)} <b>CHOOSE ANY SERVICE OR ASK AI ANYTHING:</b>"
                    f"{admin_footer(p)}"
                    f"</blockquote>"
                )
            send_vip_photo(call.message.chat.id, WELCOME_3D_PHOTO, build_verified_box, markup=user_main_markup(user_id))
        else:
            bot.answer_callback_query(call.id, "❌ ACCESS DENIED! PEHLE TEENO CHANNELS JOIN KAREIN!", show_alert=True)

    elif call.data == "my_coins":
        add_user(user_id, call.from_user.username, first_name)
        u = get_user_data(user_id)
        coins = u[3] if u and u[3] is not None else 0
        searches = u[7] if u and u[7] is not None else 0
        c_status = "ON" if coin_system_enabled() else "OFF (FREE)"
        bot.answer_callback_query(call.id)
        send_vip_message(
            call.message.chat.id,
            lambda p: (
                f"<blockquote>"
                f"{em('star', p)} <b>MY WALLET</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{em('user', p)} <b>USER ID :</b> <code>{user_id}</code>\n"
                f"🪙 <b>COINS :</b> <b>{coins}</b>\n"
                f"{em('search', p)} <b>MY SEARCHES :</b> <b>{searches}</b>\n"
                f"⚙️ <b>COIN SYSTEM :</b> <b>{c_status}</b>"
                f"{admin_footer(p)}"
                f"</blockquote>"
            )
        )

    elif call.data == "redeem_key":
        bot.answer_callback_query(call.id)
        msg = bot.send_message(call.message.chat.id, "🎁 Apni <b>Redeem Key</b> bhejein (Type /cancel to abort):", parse_mode='HTML')
        bot.register_next_step_handler(msg, process_redeem_key)

    elif call.data == "my_referral":
        if not referral_system_enabled():
            bot.answer_callback_query(call.id, "⚠️ Referral system abhi OFF hai.", show_alert=True)
            return
        me = bot.get_me()
        ref_link = f"https://t.me/{me.username}?start=ref_{user_id}"
        bot.answer_callback_query(call.id)
        send_vip_message(
            call.message.chat.id,
            lambda p: (
                f"<blockquote>"
                f"{em('rocket', p)} <b>YOUR REFERRAL LINK</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"<code>{ref_link}</code>\n\n"
                f"• Friend teeno channels join karega = <b>+10 Coins</b>\n"
                f"• Friend channel leave karega = <b>-10 Coins</b>"
                f"{admin_footer(p)}"
                f"</blockquote>"
            )
        )

    elif call.data == "admin_toggle_coin":
        if user_id != ADMIN_ID: return
        set_setting("coin_system", "0" if coin_system_enabled() else "1")
        bot.answer_callback_query(call.id, f"Coin System {'ON' if coin_system_enabled() else 'OFF'}")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=admin_panel_markup())
        except Exception: pass

    elif call.data == "admin_toggle_ref":
        if user_id != ADMIN_ID: return
        set_setting("referral_system", "0" if referral_system_enabled() else "1")
        bot.answer_callback_query(call.id, f"Referral System {'ON' if referral_system_enabled() else 'OFF'}")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=admin_panel_markup())
        except Exception: pass

    elif call.data == "admin_toggle_ads":
        if user_id != ADMIN_ID: return
        set_setting("ads_enabled", "0" if ads_enabled() else "1")
        bot.answer_callback_query(call.id, f"Ads System {'ON' if ads_enabled() else 'OFF'}")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=admin_panel_markup())
        except Exception: pass

    elif call.data == "admin_set_ad":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(call.message.chat.id, "📝 Apna Sponsored Ad text/link bhejein (Type /cancel to abort):")
        bot.register_next_step_handler(msg, process_admin_set_ad)

    elif call.data == "admin_add_coins":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(call.message.chat.id, "Send <code>USER_ID AMOUNT</code> (e.g. <code>123456789 50</code>) or /cancel:", parse_mode='HTML')
        bot.register_next_step_handler(msg, process_admin_add_coins)

    elif call.data == "admin_gen_key":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(call.message.chat.id, "Kitne coins ki Redeem Key banani hai? Sirf number bhejein (e.g. <code>20</code>) or /cancel:", parse_mode='HTML')
        bot.register_next_step_handler(msg, process_admin_gen_key)

    elif call.data == "admin_test_join":
        bot.answer_callback_query(call.id, "Showing Force-Join Preview...")
        send_force_join_screen(call.message.chat.id, first_name)

    elif call.data == "admin_manage_apis":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        bot.edit_message_text(
            f"<blockquote>⚡ <b>API MANAGER PANEL</b>\n━━━━━━━━━━━━━━━━━━━━━━\nयहाँ से किसी भी API को तुरंत 🟢 ON या 🔴 OFF करें:{admin_footer(False)}</blockquote>",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=api_manager_markup(),
            parse_mode='HTML',
            disable_web_page_preview=True
        )

    elif call.data.startswith("toggle_api_"):
        if user_id != ADMIN_ID: return
        api_key = call.data.replace("toggle_api_", "")
        new_state = toggle_api_status(api_key)
        status_str = "🟢 ON" if new_state == 1 else "🔴 OFF"
        bot.answer_callback_query(call.id, f"{API_CONFIG[api_key]['name']} is now {status_str}")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=api_manager_markup())
        except Exception: pass

    elif call.data == "admin_cycle_timer":
        if user_id != ADMIN_ID: return
        options = [15, 30, 60, 0]
        cur = get_auto_delete_seconds()
        nxt = options[(options.index(cur) + 1) % len(options)] if cur in options else 15
        set_auto_delete_seconds(nxt)
        lbl = f"{nxt}s" if nxt > 0 else "OFF"
        bot.answer_callback_query(call.id, f"Auto-Delete Timer set to: {lbl}")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=admin_panel_markup())
        except Exception: pass

    elif call.data == "admin_export_csv":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id, "Generating CSV...")
        export_users_csv(call.message.chat.id)

    elif call.data == "admin_api_ping":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id, "Checking APIs...")
        lines = ["<blockquote>📡 <b>LIVE API PING REPORT</b>\n━━━━━━━━━━━━━━━━━━━━━━"]
        for key, val in API_CONFIG.items():
            raw_url = val.get("url", "")
            if not raw_url or "{query}" == raw_url:
                lines.append(f"• {val['name']}: ⚪ Not Configured")
                continue
            try:
                t0 = time.time()
                requests.get(raw_url.format(query=val.get("example", "test")), timeout=4)
                ms = int((time.time() - t0) * 1000)
                lines.append(f"• {val['name']}: 🟢 <code>{ms}ms</code>")
            except Exception:
                lines.append(f"• {val['name']}: 🔴 DOWN/TIMEOUT")
        lines.append(admin_footer(False) + "</blockquote>")
        bot.send_message(call.message.chat.id, "\n".join(lines), parse_mode='HTML', disable_web_page_preview=True)

    elif call.data == "admin_back":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        bot.edit_message_text(
            f"<blockquote>╔══════════════════════╗\n   👑 <b>ADMIN CONTROL PANEL</b>\n╚══════════════════════╝\n\n⚡ <b>MANAGE COINS, REFERRALS, ADS, APIS &amp; BROADCASTS:</b>{admin_footer(False)}</blockquote>",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=admin_panel_markup(),
            parse_mode='HTML',
            disable_web_page_preview=True
        )

    elif call.data == "admin_users":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id, "Fetching user list...")
        send_users_list(call.message.chat.id)

    elif call.data == "msg_admin":
        user_states[user_id] = "waiting_admin_msg"
        bot.answer_callback_query(call.id)
        send_vip_message(
            call.message.chat.id,
            lambda p: (
                f"<blockquote>"
                f"{em('user', p)} <b>DIRECT MESSAGE TO ADMIN</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"अपना मैसेज लिखें—वह सीधे एडमिन ({DEVELOPER_TAG}) के पास पहुँच जाएगा।\n"
                f"<i>(रद्द करने के लिए /cancel लिखें)</i>"
                f"{admin_footer(p)}"
                f"</blockquote>"
            )
        )

    elif call.data == "toggle_ai":
        if user_id in ai_disabled_users:
            ai_disabled_users.remove(user_id)
            bot.answer_callback_query(call.id, "🤖 AI Chat Mode ON!")
        else:
            ai_disabled_users.add(user_id)
            bot.answer_callback_query(call.id, "💤 AI Chat Mode OFF.")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=user_main_markup(user_id))
        except Exception: pass

    elif call.data == "toggle_voice":
        if user_id in voice_enabled_users:
            voice_enabled_users.remove(user_id)
            bot.answer_callback_query(call.id, "🔇 Voice Assistant OFF.")
        else:
            voice_enabled_users.add(user_id)
            bot.answer_callback_query(call.id, "🎙️ Voice Assistant ON!")
            send_voice_summary(call.message.chat.id, f"नमस्ते {first_name}! आपका वॉयस असिस्टेंट सक्रिय हो गया है।", caption="🎙️ <b>Voice Information Assistant Active</b>")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=user_main_markup(user_id))
        except Exception: pass

    elif call.data == "admin_broadcast":
        if user_id != ADMIN_ID: return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(call.message.chat.id, f"<blockquote>📢 <b>SEND BROADCAST MESSAGE:</b>\n(Type /cancel to stop){admin_footer(False)}</blockquote>", parse_mode='HTML', disable_web_page_preview=True)
        bot.register_next_step_handler(msg, process_broadcast)

    elif call.data.startswith("svc_"):
        if not check_all_joined(user_id):
            bot.answer_callback_query(call.id, "❌ Pehle teeno channels join karein!", show_alert=True)
            send_force_join_screen(call.message.chat.id, first_name)
            return

        service_key = call.data.replace("svc_", "")
        if not is_api_active(service_key) and user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ यह सर्विस अभी एडमिन द्वारा अस्थाई रूप से बंद (OFF) है।", show_alert=True)
            return

        if service_key in API_CONFIG:
            user_states[user_id] = f"waiting_{service_key}"
            bot.answer_callback_query(call.id)
            svc_info = API_CONFIG[service_key]
            send_vip_message(
                call.message.chat.id,
                lambda p: (
                    f"<blockquote>"
                    f"╔══════════════════════╗\n"
                    f"   {em('search', p)} <b>{svc_info['name'].upper()}</b>\n"
                    f"╚══════════════════════╝\n\n"
                    f"{em('bolt', p)} <b>ENTER YOUR QUERY BELOW:</b>\n"
                    f"🔹 <b>EXAMPLE :</b> <code>{svc_info['example']}</code>"
                    f"{admin_footer(p)}"
                    f"</blockquote>"
                )
            )
            if user_id in voice_enabled_users:
                clean_name = re.sub(r'[^\w\s]', '', svc_info['name']).strip()
                send_voice_summary(call.message.chat.id, f"कृपया {clean_name} के लिए अपना नंबर या आईडी दर्ज करें।", caption=f"🎙️ Voice Prompt: {clean_name}")

    elif call.data == "admin_stats":
        if user_id != ADMIN_ID: return
        u_count, s_count, c_count, k_count, uptime_str = get_stats()
        bot.answer_callback_query(call.id)
        send_vip_message(
            call.message.chat.id,
            lambda p: (
                f"<blockquote>{em('bolt', p)} <b>BOT LIVE STATS</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"👥 <b>TOTAL USERS :</b> <code>{u_count}</code>\n"
                f"🔍 <b>TOTAL SEARCHES :</b> <code>{s_count}</code>\n"
                f"⚡ <b>CACHED RECORDS :</b> <code>{c_count}</code>\n"
                f"🔑 <b>UNUSED KEYS :</b> <code>{k_count}</code>\n"
                f"⏱️ <b>SERVER UPTIME :</b> <code>{uptime_str}</code>"
                f"{admin_footer(p)}</blockquote>"
            )
        )

    elif call.data == "admin_toggle_maint":
        if user_id != ADMIN_ID: return
        set_maintenance(not maintenance_enabled())
        bot.answer_callback_query(call.id, "Maintenance status updated!")
        try: bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=admin_panel_markup())
        except Exception: pass

    elif call.data == "close_panel":
        bot.delete_message(call.message.chat.id, call.message.message_id)

# ==================== 📨 TEXT, AI CHAT, ADMIN CHAT & API EXECUTION HANDLER ====================
@bot.message_handler(func=lambda message: True)
def handle_text_inputs(message):
    user_id = message.from_user.id
    first_name = (message.from_user.first_name or "USER").upper()
    username = f"@{message.from_user.username}" if message.from_user.username else "No Username"
    add_user(user_id, message.from_user.username, first_name)

    if user_id == ADMIN_ID and message.reply_to_message:
        target_uid = admin_reply_map.get(message.reply_to_message.message_id)
        if target_uid:
            try:
                bot.send_message(
                    target_uid,
                    f"<blockquote>{em('crown', False)} <b>ADMIN REPLY ({DEVELOPER_TAG}):</b>\n━━━━━━━━━━━━━━━━━━━━━━\n{html.escape(message.text)}{admin_footer(False)}</blockquote>",
                    parse_mode='HTML',
                    disable_web_page_preview=True
                )
                bot.reply_to(message, "✅ <b>जवाब यूज़र को भेज दिया गया!</b>", parse_mode='HTML')
            except Exception as e:
                bot.reply_to(message, f"❌ भेजने में त्रुटि: {e}")
            return

    if maintenance_enabled() and user_id != ADMIN_ID:
        send_vip_message(
            message.chat.id,
            lambda p: f"<blockquote>{em('lock', p)} <b>BOT MAINTENANCE MODE</b>{admin_footer(p)}</blockquote>",
            reply_to_id=message.message_id
        )
        return

    if not check_all_joined(user_id):
        send_force_join_screen(message.chat.id, first_name, reply_to_id=message.message_id)
        return

    text_input = message.text.strip()
    state = user_states.get(user_id)

    if text_input.lower() == "/cancel" and state:
        user_states.pop(user_id, None)
        bot.reply_to(message, "❌ Action cancelled.")
        return

    if state == "waiting_admin_msg":
        user_states.pop(user_id, None)
        try:
            fwd = bot.send_message(
                ADMIN_ID,
                (
                    f"<blockquote>"
                    f"📩 <b>NEW MESSAGE FROM MEMBER</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"👤 <b>NAME :</b> <a href='tg://user?id={user_id}'><b>{html.escape(first_name)}</b></a>\n"
                    f"🔗 <b>USER :</b> {username} (<code>{user_id}</code>)\n"
                    f"💬 <b>MSG :</b> {html.escape(text_input)}\n\n"
                    f"<i>(इस मैसेज पर Reply करके सीधे यूज़र को जवाब दें)</i>"
                    f"</blockquote>"
                ),
                parse_mode='HTML',
                disable_web_page_preview=True
            )
            admin_reply_map[fwd.message_id] = user_id
            bot.reply_to(message, "✅ <b>आपका मैसेज एडमिन को भेज दिया गया है!</b> जल्द ही रिप्लाई मिलेगा।", parse_mode='HTML')
        except Exception as e:
            bot.reply_to(message, f"❌ Error sending message: {e}")
        return

    if not state:
        if user_id not in ai_disabled_users:
            bot.send_chat_action(message.chat.id, 'typing')
            ai_reply = ask_sandesh_ai(user_id, first_name, text_input)
            send_vip_message(
                message.chat.id,
                lambda p: f"<blockquote>{em('rocket', p)} <b>SANDESH VIP AI</b>\n━━━━━━━━━━━━━━━━━━━━━━\n{ai_reply}{admin_footer(p)}</blockquote>",
                reply_to_id=message.message_id,
                markup=user_main_markup(user_id)
            )
            if user_id in voice_enabled_users:
                send_voice_summary(message.chat.id, ai_reply, caption="🎙️ <b>AI Voice Reply</b>")
        else:
            send_vip_message(
                message.chat.id,
                lambda p: f"<blockquote>{em('bolt', p)} <b>PLEASE SELECT A SERVICE FROM MENU BELOW (OR TURN ON AI CHAT):</b>{admin_footer(p)}</blockquote>",
                reply_to_id=message.message_id,
                markup=user_main_markup(user_id)
            )
        return

    # 🪙 Coin deduction check (10 Coins = 10 Searches)
    if coin_system_enabled() and user_id != ADMIN_ID:
        u = get_user_data(user_id)
        coins = u[3] if u and u[3] is not None else 0
        if coins < 1:
            user_states.pop(user_id, None)
            bot.reply_to(
                message,
                f"<blockquote>❌ <b>INSUFFICIENT COINS!</b>\nBalance: <b>{coins}</b> Coins (1 Search = 1 Coin).\nRefer karein ya Redeem Key use karein.{admin_footer(False)}</blockquote>",
                parse_mode='HTML',
                disable_web_page_preview=True
            )
            return
        update_coins(user_id, -1)

    service_key = state.replace("waiting_", "")
    user_states.pop(user_id, None)
    increment_search(user_id)

    svc_data = API_CONFIG.get(service_key, {})
    service_name = svc_data.get("name", service_key)

    loading_msg = send_vip_message(
        message.chat.id,
        lambda p: f"<blockquote>{em('search', p)} <b>FETCHING {service_name.upper()} DETAILS...</b> ⏳{admin_footer(p)}</blockquote>",
        reply_to_id=message.message_id
    )

    if ADMIN_ID:
        try:
            bot.send_message(
                ADMIN_ID,
                (
                    f"<blockquote>"
                    f"🚨 <b>NEW {service_name.upper()} QUERY</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"👤 <b>USER :</b> <a href='tg://user?id={user_id}'><b>{html.escape(first_name)}</b></a>\n"
                    f"🆔 <b>USER ID :</b> <code>{user_id}</code>\n"
                    f"🔗 <b>USERNAME :</b> {username}\n"
                    f"🔎 <b>INPUT :</b> <code>{html.escape(text_input)}</code>"
                    f"{admin_footer(False)}"
                    f"</blockquote>"
                ),
                parse_mode='HTML',
                disable_web_page_preview=True
            )
        except Exception:
            pass

    target_api = svc_data.get("url", "")
    if not target_api:
        bot.edit_message_text(
            f"<blockquote>⚙️ <b>{service_name} API URL</b> not configured.{admin_footer(False)}</blockquote>",
            chat_id=message.chat.id,
            message_id=loading_msg.message_id,
            parse_mode='HTML',
            disable_web_page_preview=True
        )
        return

    try:
        cached_data = get_cached_result(service_key, text_input)
        parsed_json = None
        if cached_data:
            result_display = cached_data
            try:
                parsed_json = json.loads(cached_data)
            except Exception:
                pass
        else:
            url = target_api.format(query=text_input)
            response = requests.get(url, timeout=15)
            try:
                parsed_json = response.json()
                result_display = json.dumps(parsed_json, indent=2, ensure_ascii=False)
            except Exception:
                result_display = response.text
            save_cached_result(service_key, text_input, result_display)

        # 🌐 वेब रिपोर्ट जनरेट करें (Telegram Mini App के लिए)
        report_id = str(uuid.uuid4())[:8]
        web_reports[report_id] = {
            "service_name": service_name,
            "query": text_input,
            "user_name": first_name,
            "data": result_display
        }

        t_sec = get_auto_delete_seconds()
        timer_note = f"\n⏳ <i>Auto-deletes in {t_sec}s</i>" if (user_id != ADMIN_ID and t_sec > 0) else ""
        ad_block = f"\n\n📢 <b>SPONSORED AD:</b>\n{html.escape(get_ad_text())}" if ads_enabled() else ""

        def build_header_caption(p):
            return (
                f"<blockquote>"
                f"╔══════════════════════╗\n"
                f"   {em('verify', p)} <b>{service_name.upper()} REPORT</b>\n"
                f"╚══════════════════════╝\n\n"
                f"{em('user', p)} <b>QUERIED BY :</b> <a href='tg://user?id={user_id}'><b>{html.escape(first_name[:20])}</b></a>\n"
                f"{em('search', p)} <b>INPUT :</b> <code>{html.escape(text_input)}</code>{timer_note}"
                f"{admin_footer(p)}"
                f"</blockquote>"
            )

        # Mini App button directly below the search details (separate from main menu)
        report_btn_markup = None
        if PUBLIC_BASE_URL:
            try:
                report_btn_markup = types.InlineKeyboardMarkup()
                report_btn_markup.add(
                    types.InlineKeyboardButton(
                        text="🌐 OPEN FULL REPORT (MINI APP)",
                        web_app=types.WebAppInfo(url=f"{PUBLIC_BASE_URL}/report/{report_id}")
                    )
                )
            except Exception:
                pass

        sent_photo = send_vip_photo(message.chat.id, RESULT_3D_PHOTO, build_header_caption, reply_to_id=message.message_id)

        chunk_size = 3200
        chunks = [result_display[i:i+chunk_size] for i in range(0, len(result_display), chunk_size)] or ["No data found."]
        sent_msgs = []
        for idx, chunk in enumerate(chunks):
            safe_chunk = html.escape(chunk)
            is_last = (idx == len(chunks) - 1)
            msg_markup = report_btn_markup if is_last else None
            extra_ad = ad_block if is_last else ""
            m = send_vip_message(
                message.chat.id,
                lambda p, sc=safe_chunk, ea=extra_ad: f"<blockquote><pre>{sc}</pre>{timer_note}{ea}{admin_footer(p)}</blockquote>",
                reply_to_id=message.message_id,
                markup=msg_markup
            )
            if m:
                sent_msgs.append(m)

        if user_id != ADMIN_ID and t_sec > 0:
            if sent_photo:
                auto_delete_msg(sent_photo.chat.id, sent_photo.message_id, t_sec)
            for sm in sent_msgs:
                auto_delete_msg(sm.chat.id, sm.message_id, t_sec)
            auto_delete_msg(message.chat.id, message.message_id, t_sec)

        if user_id in voice_enabled_users:
            spoken_report = extract_summary_for_voice(service_name, text_input, parsed_json)
            v_msg = send_voice_summary(message.chat.id, spoken_report, caption=f"🎙️ <b>Voice Assistant Report:</b> {service_name}")
            if v_msg and user_id != ADMIN_ID and t_sec > 0:
                auto_delete_msg(v_msg.chat.id, v_msg.message_id, t_sec)

        try:
            bot.delete_message(chat_id=message.chat.id, message_id=loading_msg.message_id)
        except Exception:
            pass

    except Exception as e:
        print(f"[Lookup Error Hidden from User]: {e}")
        try:
            bot.delete_message(chat_id=message.chat.id, message_id=loading_msg.message_id)
        except Exception:
            pass

if __name__ == "__main__":
    try:
        bot.remove_webhook()
    except Exception:
        pass
    print("Ultra-VIP Bot is starting...")
    bot.infinity_polling(
        none_stop=True,
        skip_pending=True,
        allowed_updates=["message", "callback_query", "chat_member"]
    )
