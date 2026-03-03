import yfinance as yf
from curl_cffi.requests import Session

print("🚀 嘗試使用 yfinance 推薦的 curl_cffi 抓取...")

# 1. 建立 yfinance 要求的 curl_cffi Session
# impersonate="chrome" 會讓你的請求看起來完全就像真正的 Chrome 瀏覽器
session = Session(impersonate="chrome", verify=False)

try:
    # 2. 抓取台積電資料
    data = yf.download("2330.TW", session=session, period="5d")

    if not data.empty:
        print("--- ✅ 終於成功了！ ---")
        print(data)
    else:
        print("❌ 抓取成功但沒資料，可能是開盤時間或代碼問題。")

except Exception as e:
    print(f"❌ 發生錯誤：{e}")