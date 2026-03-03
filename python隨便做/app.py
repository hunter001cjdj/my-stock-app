import streamlit as st
import yfinance as yf
from curl_cffi.requests import Session
import plotly.graph_objects as go
from plotly.subplots import make_subplots  # 用於製作子圖
import pandas as pd
import urllib3

# 1. 基本設定與標頭
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
st.set_page_config(page_title="台股專業看盤 App", layout="wide")
st.title("📊 台股專業進階分析儀表板")

# --- 側邊欄控制項 ---
st.sidebar.header("搜尋參數")
stock_id = st.sidebar.text_input("請輸入台股代碼", value="0050")
period = st.sidebar.selectbox("選擇時間範圍", ["1mo", "3mo", "6mo", "1y", "max"], index=1)

target_id = f"{stock_id}.TW" if ".TW" not in stock_id.upper() else stock_id

# --- 核心抓取函式 ---
@st.cache_data
def fetch_data(symbol, time_period):
    session = Session(impersonate="chrome", verify=False)
    data = yf.download(symbol, session=session, period=time_period)
    
    # 修復多層索引問題
    if not data.empty and isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data

try:
    with st.spinner('專業數據載入中...'):
        df = fetch_data(target_id, period)

    if not df.empty:
        # 計算技術指標：5日均線 (週線) 與 20日均線 (月線)
        df['MA5'] = df['Close'].rolling(window=5).mean()
        df['MA20'] = df['Close'].rolling(window=20).mean()

        # 2. 建立子圖架構 (2行1列，高度比例為 7:2)
        fig = make_subplots(
            rows=2, cols=1, 
            shared_xaxes=True, 
            vertical_spacing=0.05, 
            subplot_titles=(f'{target_id} K線與均線', '成交量'), 
            row_width=[0.2, 0.7]
        )

        # 3. 繪製 K 線圖 (第一行)
        fig.add_trace(go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'],
            low=df['Low'], close=df['Close'], name="K線",
            increasing_line_color='red', decreasing_line_color='green'
        ), row=1, col=1)

        # 4. 繪製均線 (第一行)
        fig.add_trace(go.Scatter(x=df.index, y=df['MA5'], name="5MA", line=dict(color='orange', width=1.5)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['MA20'], name="20MA", line=dict(color='blue', width=1.5)), row=1, col=1)

        # 5. 繪製成交量柱狀圖 (第二行)
        # 根據漲跌自動設定顏色
        colors = ['red' if df['Close'].iloc[i] >= df['Open'].iloc[i] else 'green' for i in range(len(df))]
        fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name="成交量", marker_color=colors), row=2, col=1)

        # 6. 圖表美化設定
        fig.update_layout(
            xaxis_rangeslider_visible=False, 
            height=800, 
            template="plotly_dark", # 使用深色主題更專業
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)

        # 顯示數值明細
        st.subheader("📊 數據詳細清單 (最後五筆)")
        st.dataframe(df.tail(5).style.format("{:.2f}"))

    else:
        st.error("❌ 找不到該股票資料，請檢查代碼。")

except Exception as e:
    st.error(f"⚠️ 系統異常: {e}")