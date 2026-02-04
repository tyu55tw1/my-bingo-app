import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
from collections import Counter

# --- 1. 網頁設定 (手機版面優化) ---
st.set_page_config(
    page_title="賓果 AI 預測",
    page_icon="🎲",
    layout="centered"
)

# 自訂 CSS 讓按鈕更好看
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        background-color: #ff4b4b;
        color: white;
        height: 3em;
        font-size: 20px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. 標題區 ---
st.title("🎲 賓果 AI 操盤手")
st.write("手機版即時運算系統")

# --- 3. 側邊欄或上方選項 ---
limit_option = st.radio(
    "請選擇分析模式：",
    ("🚀 短線衝刺 (近 50 期)", "🐢 長線趨勢 (近 100 期)")
)

# 判斷使用者選了多少期
limit = 50 if "50" in limit_option else 100

# --- 4. 核心功能 (按下按鈕才執行) ---
if st.button("開始 AI 預測"):
    
    status_text = st.empty() # 建立一個空位用來顯示狀態
    status_text.info("⏳ 正在雲端抓取數據，請稍候...")

    try:
        url = "https://www.pilio.idv.tw/bingo/list.asp"
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'big5'
        
        soup = BeautifulSoup(response.text, "html.parser")
        rows = soup.find_all("tr")
        
        all_numbers_pool = []
        draw_count = 0

        # 暴力抓取邏輯
        for row in rows:
            row_text = row.get_text(separator=' ')
            if re.search(r'\b11[0-9]{7}\b', row_text):
                all_nums = re.findall(r'\b[0-9]{1,2}\b', row_text)
                bingo_nums = [int(n) for n in all_nums if 1 <= int(n) <= 80]
                
                if len(bingo_nums) >= 20:
                    all_numbers_pool.extend(bingo_nums[:20])
                    draw_count += 1
            
            if draw_count >= limit:
                break
        
        # --- 5. 顯示結果 ---
        if draw_count > 0:
            status_text.success(f"✅ 分析完成！樣本數：{draw_count} 期")
            
            freq = Counter(all_numbers_pool)
            hot_list = freq.most_common(10)
            
            cold_raw = []
            for num in range(1, 81):
                cold_raw.append((num, freq.get(num, 0)))
            cold_list = sorted(cold_raw, key=lambda x: x[1])[:10]

            # AI 黃金選號 (7熱 + 3冷)
            recommend_hot = [num for num, count in hot_list[:7]]
            recommend_cold = [num for num, count in cold_list[:3]]
            final_prediction = sorted(recommend_hot + recommend_cold)
            
            st.markdown("### 🏆 AI 綜合精選 10 碼")
            # 將列表轉為字串並美化
            pred_str = str(final_prediction).replace('[', '').replace(']', '')
            st.info(f"👉 **{pred_str}**")
            st.caption("包含 7 個強勢熱牌 + 3 個跌深反彈牌")

            st.divider()

            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔥 熱門前5")
                for i, (num, count) in enumerate(hot_list[:5]):
                    st.write(f"**{num:02d}** ({count}次)")
            
            with col2:
                st.subheader("🧊 冷門前5")
                for i, (num, count) in enumerate(cold_list[:5]):
                    st.write(f"**{num:02d}** ({count}次)")
                    
        else:
            status_text.error("❌ 抓取失敗，找不到數據。")

    except Exception as e:
        st.error(f"發生錯誤: {e}")