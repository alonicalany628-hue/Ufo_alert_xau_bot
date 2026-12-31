import os, requests, threading, time
import telebot

bot = telebot.TeleBot(os.environ["BOT_TOKEN"])
alert = {"above": None, "below": None, "sent_above": False, "sent_below": False}
chat_id_alert = None

def harga_xau():
    r = requests.get("https://api.gold-api.com/price/XAU", timeout=10)
    return float(r.json()["price"])

@bot.message_handler(commands=["start", "xau"])
def cek_xau(m):
    global chat_id_alert
    chat_id_alert = m.chat.id
    bot.reply_to(m, f"Harga XAU sekarang: ${harga_xau():,.2f}\n\n/alertabove 3027\n/alertbelow 3000")

@bot.message_handler(commands=["alertabove"])
def set_above(m):
    global chat_id_alert
    chat_id_alert = m.chat.id
    try:
        alert["above"] = float(m.text.split()[1])
        alert["sent_above"] = False
        bot.reply_to(m, f"Siap, alert kalo XAU tembus ke atas ${alert['above']:,.2f}")
    except:
        bot.reply_to(m, "Formatnya: /alertabove 3027")

@bot.message_handler(commands=["alertbelow"])
def set_below(m):
    global chat_id_alert
    chat_id_alert = m.chat.id
    try:
        alert["below"] = float(m.text.split()[1])
        alert["sent_below"] = False
        bot.reply_to(m, f"Siap, alert kalo XAU turun ke bawah ${alert['below']:,.2f}")
    except:
        bot.reply_to(m, "Formatnya: /alertbelow 3000")

def pantau():
    while True:
        try:
            if chat_id_alert:
                h = harga_xau()
                if alert["above"] and h >= alert["above"] and not alert["sent_above"]:
                    bot.send_message(chat_id_alert, f"🚨 XAU TEMBUS KE ATAS!\nHarga: ${h:,.2f}")
                    alert["sent_above"] = True
                if alert["below"] and h <= alert["below"] and not alert["sent_below"]:
                    bot.send_message(chat_id_alert, f"🚨 XAU TURUN KE BAWAH!\nHarga: ${h:,.2f}")
                    alert["sent_below"] = True
        except Exception as e:
            print("Error pantau:", e)
        time.sleep(60)

threading.Thread(target=pantau, daemon=True).start()
print("Bot XAU jalan...")
bot.infinity_polling()
