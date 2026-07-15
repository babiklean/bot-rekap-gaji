import telebot
import re
from flask import Flask, request

# ==========================================
# ⚙️ CONFIGURATION DATA ASLI LU
# ==========================================
TOKEN = '8743414426:AAHyBNPiJizt1o7UT8AEXqsfPoG1h9P3cBw'
CHANNEL_ID = '@RekapGajiJ4stip' 
ADMIN_ID = 8447072898
# ==========================================

bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Route Webhook Utama (Sama kayak struktur bot OTP lu yang berhasil)
@app.route('/', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        return 'Forbidden', 403

@bot.message_handler(content_types=['text', 'photo'])
def deteksi_laporan_realtime(message):
    if message.chat.type == 'private' and message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Anda tidak memiliki akses.")
        return

    teks_mentah = message.text if message.text else message.caption
    if teks_mentah is None:
        return

    teks = teks_mentah.lower()
    
    if 'ndp' in teks or 'rdp' in teks:
        match = re.search(r'(ndp|rdp)\s*(\d+)\s*(k|\b)', teks)
        
        if match:
            kategori = match.group(1).upper()
            nominal_str = match.group(2)
            satuan_k = match.group(3)
            
            depo = int(nominal_str)
            if satuan_k == 'k':
                depo = depo * 1000
                
            first_name = message.from_user.first_name
            username = f"@{message.from_user.username}" if message.from_user.username else first_name

            if depo < 50000:
                return
            
            gaji = 0
            if kategori == "NDP":
                if depo >= 100000:
                    gaji = depo * 0.90
                elif depo >= 50000:
                    gaji = depo * 0.80
            elif kategori == "RDP":
                gaji = depo * 0.80

            ndp_tampil = f"{depo:,}" if kategori == "NDP" else "0"
            rdp_tampil = f"{depo:,}" if kategori == "RDP" else "0"

            pesan_laporan = f"👤{username}\n"
            pesan_laporan += f"💸NDP : {ndp_tampil}\n"
            pesan_laporan += f"💸RDP : {rdp_tampil}\n"
            pesan_laporan += f"💰TOTAL GAJI : {int(gaji):,}\n"
            pesan_laporan += "-------------------------"

            try:
                bot.send_message(CHANNEL_ID, pesan_laporan)
            except:
                pass

@app.route('/', methods=['GET'])
def index():
    return "Bot Rekap Gaji Jastip Online!"
