import telebot
import re
from flask import Flask, request

# ==========================================
# ⚙️ PENGATURAN WAJIB (DATA ASLI LU)
# ==========================================
TOKEN = '8743414426:AAHyBNPiJizt1o7UT8AEXqsfPoG1h9P3cBw'
CHANNEL_ID = '@RekapGajiJ4stip' 
ADMIN_ID = 8447072898 
# ==========================================

bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Database memori sementara (Akan berjalan selama instance Vercel aktif)
rekap_realtime = {}

# ==================== VERCEL WEBHOOK ROUTING ====================

@app.route('/', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        return 'Forbidden', 403

# ==================== BOT CORE LOGIC ====================

@bot.message_handler(content_types=['text', 'photo'])
def deteksi_laporan_realtime_update(message):
    if message.chat.type == 'private' and message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Anda tidak memiliki akses.")
        return

    # Ambil teks dari pesan biasa, jika tidak ada (berarti kirim foto), ambil dari caption
    teks_mentah = message.text if message.text else message.caption
    
    # Jika dua-duanya kosong (misal cuma kirim foto tanpa tulisan), skip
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
                
            user_id = message.from_user.id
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

            # --- AKUMULASI DATA DI MEMORI ---
            if user_id not in rekap_realtime:
                rekap_realtime[user_id] = {
                    'name': username,
                    'ndp_depo': 0,
                    'ndp_gaji': 0,
                    'rdp_depo': 0,
                    'rdp_gaji': 0,
                    'msg_id': None
                }
            
            if kategori == "NDP":
                rekap_realtime[user_id]['ndp_depo'] += depo
                rekap_realtime[user_id]['ndp_gaji'] += gaji
            elif kategori == "RDP":
                rekap_realtime[user_id]['rdp_depo'] += depo
                rekap_realtime[user_id]['rdp_gaji'] += gaji

            data_karyawan = rekap_realtime[user_id]
            total_gaji = data_karyawan['ndp_gaji'] + data_karyawan['rdp_gaji']

            # --- FORMAT PESAN (TETAP SAMA PERSIS) ---
            pesan_laporan = f"👤{data_karyawan['name']}\n"
            pesan_laporan += f"💸NDP : {data_karyawan['ndp_depo']:,}\n"
            pesan_laporan += f"💸RDP : {data_karyawan['rdp_depo']:,}\n"
            pesan_laporan += f"💰TOTAL GAJI : {int(total_gaji):,}\n"
            pesan_laporan += "-------------------------"

            # --- PROSES KIRIM / EDIT PESAN DI CHANNEL ---
            try:
                if data_karyawan['msg_id'] is None:
                    msg = bot.send_message(CHANNEL_ID, pesan_laporan)
                    rekap_realtime[user_id]['msg_id'] = msg.message_id
                else:
                    bot.edit_message_text(
                        text=pesan_laporan,
                        chat_id=CHANNEL_ID,
                        message_id=data_karyawan['msg_id']
                    )
            except Exception as e:
                print(f"Gagal memproses ke channel: {e}")
                try:
                    msg = bot.send_message(CHANNEL_ID, pesan_laporan)
                    rekap_realtime[user_id]['msg_id'] = msg.message_id
                except Exception as e2:
                    print(f"Error fatal channel: {e2}")

@app.route('/', methods=['GET'])
def index():
    return "Bot Rekap Gaji Jastip Vercel Serverless Aktif!"
