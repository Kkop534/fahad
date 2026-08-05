from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.enums import ParseMode
import sqlite3
import os
import uuid

app = FastAPI()
BOT_TOKEN = os.getenv("BOT_TOKEN", "ضع_توكن_البوت_هنا")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL", "https://your-app.onrender.com")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ========== DATABASE ==========
def init_db():
    conn = sqlite3.connect("links.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS links (
        id TEXT PRIMARY KEY,
        text TEXT,
        style TEXT
    )""")
    conn.commit()
    conn.close()

def save_link(text: str, style: str) -> str:
    link_id = str(uuid.uuid4())[:10]
    conn = sqlite3.connect("links.db")
    c = conn.cursor()
    c.execute("INSERT INTO links (id, text, style) VALUES (?, ?, ?)", (link_id, text, style))
    conn.commit()
    conn.close()
    return link_id

def get_link(link_id: str):
    conn = sqlite3.connect("links.db")
    c = conn.cursor()
    c.execute("SELECT text, style FROM links WHERE id = ?", (link_id,))
    result = c.fetchone()
    conn.close()
    return result

init_db()

# ========== HTML TEMPLATES ==========
STYLE1_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>رسالة</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    background: #000;
    color: #0f0;
    font-family: 'Courier New', monospace;
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    overflow: hidden;
    position: relative;
}
.scanline {
    position: fixed;
    top: -10%;
    left: 0;
    width: 100%;
    height: 25px;
    background: linear-gradient(to bottom, transparent, rgba(0,255,0,0.4), rgba(0,255,0,0.2), transparent);
    animation: scan 2.5s linear infinite;
    pointer-events: none;
    z-index: 10;
    box-shadow: 0 0 15px rgba(0,255,0,0.3);
}
@keyframes scan {
    0% { top: -10%; }
    100% { top: 110%; }
}
.container {
    text-align: center;
    z-index: 5;
    padding: 20px;
}
.text-display {
    font-size: 3.5rem;
    font-weight: bold;
    text-shadow: 0 0 10px #0f0, 0 0 30px #0f0, 0 0 60px #0f0;
    animation: glow 2s ease-in-out infinite alternate;
    min-height: 100px;
    line-height: 1.4;
}
@keyframes glow {
    from { opacity: 0.75; text-shadow: 0 0 10px #0f0, 0 0 20px #0f0; }
    to { opacity: 1; text-shadow: 0 0 25px #0f0, 0 0 50px #0f0, 0 0 80px #0f0; }
}
.cursor {
    display: inline-block;
    width: 3px;
    height: 1em;
    background: #0f0;
    animation: blink 0.8s infinite;
    vertical-align: middle;
    margin-right: 2px;
}
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}
</style>
</head>
<body>
<div class="scanline"></div>
<div class="container">
    <div class="text-display"><span id="text"></span><span class="cursor"></span></div>
</div>
<script>
const text = "{{TEXT}}";
const el = document.getElementById("text");
let i = 0;
function type() {
    if (i < text.length) {
        el.textContent += text.charAt(i);
        i++;
        setTimeout(type, 120);
    }
}
type();
</script>
</body>
</html>"""

STYLE2_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>رسالة</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    background: #000;
    color: #0f0;
    font-family: 'Courier New', monospace;
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    overflow: hidden;
    position: relative;
}
.scanline {
    position: fixed;
    top: -10%;
    left: 0;
    width: 100%;
    height: 35px;
    background: linear-gradient(to bottom, transparent, rgba(0,255,0,0.3), rgba(0,255,0,0.6), rgba(0,255,0,0.3), transparent);
    animation: scan 2s linear infinite;
    pointer-events: none;
    z-index: 10;
    box-shadow: 0 0 25px rgba(0,255,0,0.4);
}
@keyframes scan {
    0% { top: -10%; }
    100% { top: 110%; }
}
.container {
    text-align: center;
    z-index: 5;
    padding: 50px 40px;
    border: 2px solid #0f0;
    box-shadow: 0 0 20px rgba(0,255,0,0.5), inset 0 0 30px rgba(0,255,0,0.1);
    background: rgba(0,20,0,0.3);
    position: relative;
    max-width: 90%;
}
.container::before, .container::after {
    content: "◆";
    position: absolute;
    color: #0f0;
    font-size: 1.5rem;
    text-shadow: 0 0 10px #0f0;
}
.container::before { top: 12px; left: 12px; }
.container::after { bottom: 12px; right: 12px; }
.warning-top, .warning-bottom {
    font-size: 1.4rem;
    font-weight: bold;
    letter-spacing: 4px;
    margin: 15px 0;
    text-shadow: 0 0 15px #0f0, 0 0 30px #0f0;
    animation: flicker 2s infinite;
}
.warning-top { margin-bottom: 30px; }
.warning-bottom { margin-top: 30px; }
.text-display {
    font-size: 3rem;
    font-weight: bold;
    text-shadow: 0 0 15px #0f0, 0 0 40px #0f0;
    animation: pulse 3s infinite;
    min-height: 80px;
    line-height: 1.4;
}
@keyframes pulse {
    0%, 100% { opacity: 0.8; text-shadow: 0 0 15px #0f0, 0 0 30px #0f0; }
    50% { opacity: 1; text-shadow: 0 0 30px #0f0, 0 0 60px #0f0, 0 0 90px #0f0; }
}
@keyframes flicker {
    0%, 100% { opacity: 1; }
    10% { opacity: 0.8; }
    20% { opacity: 1; }
    30% { opacity: 0.85; }
    40% { opacity: 1; }
    50% { opacity: 0.9; }
    60% { opacity: 1; }
    70% { opacity: 0.95; }
    80% { opacity: 1; }
    90% { opacity: 0.9; }
}
.cursor {
    display: inline-block;
    width: 3px;
    height: 1em;
    background: #0f0;
    animation: blink 0.5s infinite;
    vertical-align: middle;
    margin-right: 2px;
}
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}
</style>
</head>
<body>
<div class="scanline"></div>
<div class="container">
    <div class="warning-top">⚠ WARNING ⚠</div>
    <div class="text-display"><span id="text"></span><span class="cursor"></span></div>
    <div class="warning-bottom">⚠ WARNING ⚠</div>
</div>
<script>
const text = "{{TEXT}}";
const el = document.getElementById("text");
let i = 0;
function type() {
    if (i < text.length) {
        el.textContent += text.charAt(i);
        i++;
        setTimeout(type, 100);
    }
}
type();
</script>
</body>
</html>"""

# ========== BOT HANDLERS ==========
user_states = {}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="إنشاء رابط 🔗", callback_data="create_link")]
    ])
    await message.answer("اختر أحد الخيارات:", reply_markup=kb)

@dp.callback_query(F.data == "create_link")
async def process_create_link(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="ستايل 1 ✨", callback_data="style_1"),
            InlineKeyboardButton(text="ستايل 2 ⚡", callback_data="style_2")
        ]
    ])
    await callback.message.edit_text("اختر الستايل:", reply_markup=kb)

@dp.callback_query(F.data.startswith("style_"))
async def process_style(callback: types.CallbackQuery):
    style = callback.data.split("_")[1]
    user_states[callback.from_user.id] = {"style": style}
    await callback.message.edit_text("اكتب النص اللي تبيه:")

@dp.message(F.text)
async def process_text(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_states:
        return

    state = user_states[user_id]
    text = message.text
    style = state["style"]
    link_id = save_link(text, style)

    link = f"{WEBHOOK_URL}/s{style}/{link_id}"

    await message.answer(f"✅ تم إنشاء الرابط:

{link}")
    del user_states[user_id]

# ========== WEB ROUTES ==========
@app.get("/s1/{link_id}", response_class=HTMLResponse)
async def show_style1(link_id: str):
    result = get_link(link_id)
    if not result:
        return "<h1 style='color:#0f0;background:#000;text-align:center;padding-top:40vh;'>الرابط غير موجود</h1>"
    text, _ = result
    return STYLE1_HTML.replace("{{TEXT}}", text)

@app.get("/s2/{link_id}", response_class=HTMLResponse)
async def show_style2(link_id: str):
    result = get_link(link_id)
    if not result:
        return "<h1 style='color:#0f0;background:#000;text-align:center;padding-top:40vh;'>الرابط غير موجود</h1>"
    text, _ = result
    return STYLE2_HTML.replace("{{TEXT}}", text)

@app.post("/")
async def webhook(request: Request):
    data = await request.json()
    update = types.Update.model_validate(data)
    await dp.feed_update(bot, update)
    return {"ok": True}

@app.get("/")
async def root():
    return {"status": "Bot is running!"}

@app.get("/set-webhook")
async def set_webhook():
    url = f"{WEBHOOK_URL}/"
    await bot.set_webhook(url)
    return {"webhook_set": url}
