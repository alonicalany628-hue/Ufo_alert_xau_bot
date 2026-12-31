import os, requests, threading, time
import telebot

bot = telebot.TeleBot(os.environ["BOT_TOKEN"])
GROUP_ID = -1004472412247
alerts = []  # list isinya dict per alert

def harga_xau():
    try:
        # feed broker MT5, pake bid biar sama kayak chart TradingView
        r = requests.get("https://biquote.io/api/XAUUSD", timeout=5)
        return float(r.json()["bid"])
    except Exception as e:
        print("biquote gagal, fallback Binance:", e)
        r = requests.get(
            "https://fapi.binance.com/fapi/v1/premiumIndex",
            params={"symbol": "XAUUSDT"}, timeout=5,
        )
        return float(r.json()["indexPrice"])

def tag(user_id, nama):
    return f'<a href="tg://user?id={user_id}">{nama}</a>'

def grup_ku(m):
    return m.chat.id == GROUP_ID

@bot.message_handler(commands=["start", "xau"])
def cek_xau(m):
    if not grup_ku(m):
        return
    bot.reply_to(m, f"Harga XAU sekarang: ${harga_xau():,.2f}\n\n/alertabove 3027\n/alertbelow 3000\n/myalerts\n/hapusalert")

@bot.message_handler(commands=["alertabove", "alertbelow"])
def set_alert(m):
    if not grup_ku(m):
        return
    try:
        harga = float(m.text.split()[1])
    except:
        bot.reply_to(m, f"Formatnya: /{m.text.split()[0][1:]} 3027")
        return

    tipe = "above" if m.text.startswith("/alertabove") else "below"
    alerts.append({
        "chat_id": m.chat.id,
        "user_id": m.from_user.id,
        "nama": m.from_user.first_name or "Bro",
        "tipe": tipe,
        "harga": harga,
    })
    arah = "tembus ke atas" if tipe == "above" else "turun ke bawah"
    bot.reply_to(m, f"Siap, gue tag lu kalo XAU {arah} ${harga:,.2f} 🔔")

@bot.message_handler(commands=["myalerts"])
def my_alerts(m):
    if not grup_ku(m):
        return
    punyaku = [a for a in alerts if a["user_id"] == m.from_user.id]
    if not punyaku:
        bot.reply_to(m, "Lu belum punya alert. Set pake /alertabove atau /alertbelow ya.")
        return
    teks = "Alert lu:\n" + "\n".join(
        f"{'⬆️' if a['tipe'] == 'above' else '⬇️'} ${a['harga']:,.2f}" for a in punyaku
    )
    bot.reply_to(m, teks)

@bot.message_handler(commands=["hapusalert"])
def hapus_alert(m):
    if not grup_ku(m):
        return
    global alerts
    sebelum = len(alerts)
    alerts = [a for a in alerts if a["user_id"] != m.from_user.id]
    bot.reply_to(m, f"Beres, {sebelum - len(alerts)} alert lu udah dihapus.")

def pantau():
    while True:
        try:
            if alerts:
                h = harga_xau()
                for a in alerts[:]:  # copy list biar aman pas dihapus
                    kena = (a["tipe"] == "above" and h >= a["harga"]) or \
                           (a["tipe"] == "below" and h <= a["harga"])
                    if kena:
                        arah = "TEMBUS KE ATAS" if a["tipe"] == "above" else "TURUN KE BAWAH"
                        bot.send_message(
                            a["chat_id"],
                            f"🚨 {tag(a['user_id'], a['nama'])} XAU {arah} ${a['harga']:,.2f}!\nHarga sekarang: ${h:,.2f}",
                            parse_mode="HTML",
                        )
                        alerts.remove(a)  # udah kena, hapus biar ga spam
        except Exception as e:
            print("Error pantau:", e)
        time.sleep(3)

threading.Thread(target=pantau, daemon=True).start()
print("Bot XAU jalan...")
bot.infinity_polling()
