from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    ContextTypes,
    filters,
    CommandHandler
)

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime

import json
import os

BOT_TOKEN = "8601361733:AAFb8NeuospTPEKqiYIZA9ldgiL1qDFRj08"

DATA_FILE = "daily_data.json"


# โหลดข้อมูล
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        daily_data = json.load(f)
else:
    daily_data = {}


# บันทึกข้อมูล

def save_data():

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(
            daily_data,
            f,
            ensure_ascii=False,
            indent=4
        )


# เริ่มต้นบอท
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "📋 ส่งข้อมูลแบบนี้ได้เลย\n\n"
        "ชื่อลูกค้า : สมชาย\n"
        "ชื่อหวย : หวยลาว\n"
        "ยอดซื้อ : 380\n"
        "ยอดถูก : 500\n"
        "หมายเหตุ : ลูกค้า VIP"
    )


# คำนวณข้อมูล
async def calculate(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    lines = text.split("\n")

    data = {}

    for line in lines:

        if ":" in line:

            key, value = line.split(":", 1)

            data[key.strip()] = value.strip()

    customer = data.get("ชื่อลูกค้า", "-")
    lotto = data.get("ชื่อหวย", "-")

    buy = int(data.get("ยอดซื้อ", "0"))
    win = int(data.get("ยอดถูก", "0"))

    note = data.get("หมายเหตุ", "-")

    profit = buy - win


    # เก็บ chat id
    chat_id = str(update.effective_chat.id)

    if chat_id not in daily_data:

        daily_data[chat_id] = {
            "profit": 0,
            "buy_total": 0,
            "win_total": 0,
            "records": []
        }


    # รวมยอด
    daily_data[chat_id]["profit"] += profit
    daily_data[chat_id]["buy_total"] += buy
    daily_data[chat_id]["win_total"] += win


    # เก็บรายการ
    daily_data[chat_id]["records"].append({
        "customer": customer,
        "lotto": lotto,
        "buy": buy,
        "win": win,
        "profit": profit,
        "note": note,
        "time": datetime.now().strftime("%H:%M:%S")
    })


    save_data()


    # สถานะกำไร/ขาดทุน
    if profit >= 0:
        status = f"📈 กำไร: {profit} บาท"
    else:
        status = f"📉 ขาดทุน: {abs(profit)} บาท"


    # ข้อความตอบกลับ
    result = (
        f"📋 สรุปรายการ\n\n"
        f"👤 ลูกค้า: {customer}\n"
        f"🎯 หวย: {lotto}\n\n"
        f"💵 ยอดซื้อ: {buy} บาท\n"
        f"🏆 ยอดถูก: {win} บาท\n\n"
        f"{status}\n\n"
        f"📝 หมายเหตุ:\n{note}"
    )


    await update.message.reply_text(result)

# สรุปรายวันเวลา 00:00
async def daily_summary(app):

    global daily_data

    for chat_id, data in daily_data.items():

        total_profit = data["profit"]
        total_buy = data["buy_total"]
        total_win = data["win_total"]

        if total_profit >= 0:
            status = f"📈 กำไรรวม: {total_profit} บาท"
        else:
            status = f"📉 ขาดทุนรวม: {abs(total_profit)} บาท"

        summary = (
            f"📅 สรุปยอดประจำวัน\n\n"
            f"💵 ยอดซื้อรวม: {total_buy} บาท\n"
            f"🏆 ยอดถูกรวม: {total_win} บาท\n\n"
            f"{status}\n\n"
            f"🕛 ระบบรีเซ็ตยอดแล้ว"
        )

        await app.bot.send_message(
            chat_id=int(chat_id),
            text=summary
        )


    # รีเซ็ตข้อมูลใหม่
    daily_data = {}

    save_data()


# สร้าง bot
app = ApplicationBuilder().token(BOT_TOKEN).build()


# เพิ่ม handler
app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        calculate
    )
)

# ตั้งเวลา 00:00
scheduler = AsyncIOScheduler()

scheduler.add_job(
    daily_summary,
    "cron",
    hour=0,
    minute=0,
    args=[app]
)


# เริ่ม scheduler ตอน bot เริ่ม
async def post_init(app):
    scheduler.start()


app.post_init = post_init


print("BOT RUNNING...")

app.run_polling()
