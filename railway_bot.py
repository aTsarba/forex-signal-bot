"""
MT5 Forex Signal Bot for Railway
"""

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify

# Telegram Bot Token
BOT_TOKEN = "8596128366:AAFlVI8XDcES1PG_FPfOakQP6T_b85AGC1U"

# Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Telegram imports
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Store latest data
latest_prices = {}
last_update = None

SUPPORTED_PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "XAUUSD", "XAGUSD"]

# ============================================
# API Endpoints (for MT5 sender)
# ============================================

@app.route('/price', methods=['POST'])
def receive_price():
    """Receive price from MT5 sender"""
    global last_update
    data = request.json
    symbol = data.get('symbol')
    if symbol:
        latest_prices[symbol] = data
        last_update = datetime.now()
        logger.info(f"✅ Received {symbol}: {data.get('bid')}")
    return jsonify({"status": "ok"})

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "prices": len(latest_prices),
        "time": datetime.now().isoformat()
    })

@app.route('/', methods=['GET'])
def home():
    """Home page"""
    return "🤖 MT5 Forex Signal Bot is running!"

# ============================================
# Telegram Bot Commands
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = f"""
🏦 *MT5 FOREX SIGNAL BOT* 🏦

Welcome {user.first_name}!

📡 *Status:* 🟢 LIVE
💰 *Source:* Your MT5 Terminal

*Commands:*
/price [pair] - Get latest price
/status - Bot connection status
/pairs - List all pairs
/help - Show help

*Example:* `/price EURUSD`
    """
    await update.message.reply_text(text, parse_mode='Markdown')

async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(f"Usage: /price EURUSD\n\nPairs: {', '.join(SUPPORTED_PAIRS)}")
        return
    
    symbol = context.args[0].upper()
    
    if symbol not in SUPPORTED_PAIRS:
        await update.message.reply_text(f"❌ Invalid pair.\nSupported: {', '.join(SUPPORTED_PAIRS)}")
        return
    
    if symbol in latest_prices:
        p = latest_prices[symbol]
        if symbol in ["XAUUSD", "XAGUSD"]:
            message = f"""
💰 *{symbol} LIVE PRICE*

📊 *Bid:* ${p['bid']:.2f}
📈 *Ask:* ${p['ask']:.2f}
📉 *Spread:* {(p['ask'] - p['bid']):.2f}

🕐 *Time:* {p.get('time', 'N/A')}
📡 *Source:* Your MT5 (Live)
            """
        else:
            message = f"""
💰 *{symbol} LIVE PRICE*

📊 *Bid:* {p['bid']:.5f}
📈 *Ask:* {p['ask']:.5f}
📉 *Spread:* {(p['ask'] - p['bid']) * 10000:.1f} pips

🕐 *Time:* {p.get('time', 'N/A')}
📡 *Source:* Your MT5 (Live)
            """
    else:
        message = f"⏳ No data for {symbol} yet.\nMake sure MT5 sender is running on your PC."
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global last_update
    status = "🟢 ACTIVE" if latest_prices else "🔴 WAITING"
    last = last_update.strftime('%H:%M:%S') if last_update else 'Never'
    
    message = f"""
📊 *BOT STATUS*

🤖 *Railway Bot:* 🟢 ONLINE
💻 *MT5 Connection:* {status}
📈 *Pairs Updated:* {len(latest_prices)}/8

🕐 *Last Update:* {last}

*Data flows from your PC to Railway!*
    """
    await update.message.reply_text(message, parse_mode='Markdown')

async def pairs_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = """
📊 *SUPPORTED PAIRS*

*Forex (6 pairs)*
• EURUSD - Euro/US Dollar
• GBPUSD - British Pound
• USDJPY - US Dollar/Yen
• AUDUSD - Australian Dollar
• USDCAD - US Dollar/CAD
• USDCHF - US Dollar/Franc

*Metals (2 pairs)*
• XAUUSD - Gold
• XAGUSD - Silver

*Usage:* `/price EURUSD`
    """
    await update.message.reply_text(message, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
📚 *COMMANDS*

/start - Welcome message
/price [pair] - Get live price
/status - Check connection
/pairs - List all pairs
/help - This help

*Examples:*
`/price EURUSD`
`/price XAUUSD`
`/status`

*Data Source:* Your MT5 Terminal (Live)
    """
    await update.message.reply_text(text, parse_mode='Markdown')

# Setup bot
application = Application.builder().token(BOT_TOKEN).build()
application.add_handler(CommandHandler("start", start))
application.add_handler(CommandHandler("help", help_command))
application.add_handler(CommandHandler("price", price_command))
application.add_handler(CommandHandler("status", status_command))
application.add_handler(CommandHandler("pairs", pairs_command))

# ============================================
# Run both servers
# ============================================

if __name__ == "__main__":
    import threading
    
    def run_telegram():
        print("🤖 Starting Telegram bot...")
        application.run_polling()
    
    # Start Telegram in background
    telegram_thread = threading.Thread(target=run_telegram)
    telegram_thread.start()
    
    # Start Flask for Railway
    port = int(os.environ.get("PORT", 8080))
    print(f"🌐 Starting Flask server on port {port}...")
    app.run(host='0.0.0.0', port=port)