"""
MT5 Data Sender - Run on your Windows PC
Sends real MT5 data to Railway
"""

import MetaTrader5 as mt5
import requests
import time
from datetime import datetime

# ⚠️ CHANGE THIS TO YOUR RAILWAY URL (after deployment)
RAILWAY_URL = "https://YOUR-APP-NAME.railway.app"

print("=" * 50)
print("MT5 DATA SENDER")
print("=" * 50)

# Connect to MT5
print("\n🔌 Connecting to MT5...")
if not mt5.initialize():
    print("❌ Failed to connect to MT5!")
    print("Make sure MT5 is running and logged in")
    exit(1)

account = mt5.account_info()
if account:
    print(f"✅ Connected to MT5!")
    print(f"💰 Balance: ${account.balance:.2f}")
    print(f"📊 Account: {account.login}")
else:
    print("❌ No account found")
    exit(1)

# Supported pairs
PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "XAUUSD", "XAGUSD"]

def get_price(symbol):
    """Get real-time price from MT5"""
    mt5.symbol_select(symbol, True)
    tick = mt5.symbol_info_tick(symbol)
    
    if tick:
        return {
            'symbol': symbol,
            'bid': tick.bid,
            'ask': tick.ask,
            'time': datetime.now().isoformat()
        }
    return None

def send_to_railway(price):
    """Send price to Railway"""
    try:
        response = requests.post(
            f"{RAILWAY_URL}/price",
            json=price,
            timeout=3
        )
        return response.status_code == 200
    except Exception as e:
        return False

print(f"\n📡 Target: {RAILWAY_URL}")
print("🔄 Sending prices every 5 seconds...")
print("Press Ctrl+C to stop\n")

# Main loop
while True:
    for pair in PAIRS:
        price = get_price(pair)
        if price:
            success = send_to_railway(price)
            if success:
                print(f"✅ {pair}: Bid={price['bid']}, Ask={price['ask']}")
            else:
                print(f"❌ Failed to send {pair}")
        else:
            print(f"⚠️ Cannot get {pair} price")
        
        time.sleep(0.5)  # Small delay between pairs
    
    time.sleep(5)  # Wait 5 seconds before next round