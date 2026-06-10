import streamlit as st
import csv
import os
from datetime import datetime, timedelta

# ページの基本設定（超今風のすっきりデザイン）
st.set_page_config(page_title="Study Forest Online", page_icon="⚡", layout="centered")

CSV_FILE = "study_log.csv"

def get_streak_info():
    if not os.path.exists(CSV_FILE): return 0, "🐣 伝説の始まり"
    dates = []
    with open(CSV_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[1] != "SHOP_BUY":
                try:
                    d = datetime.strptime(f"{datetime.now().year}/{row[0].split()[0]}", "%Y/%m/%d").date()
                    dates.append(d)
                except: pass
    if not dates: return 0, "🐣 伝説の始まり"
    unique_dates = sorted(list(set(dates)), reverse=True)
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    if unique_dates[0] < yesterday: return 0, "🐣 伝説の始まり"
    streak = 0
    check_date = unique_dates[0]
    for d in unique_dates:
        if d == check_date:
            streak += 1
            check_date -= timedelta(days=1)
        else: break
    title = "👑 神祖の大魔導士" if streak >= 30 else "💎 努力の絶対王者" if streak >= 14 else "🔥 爆速の超星" if streak >= 7 else "✨ 期待の超新星" if streak >= 3 else "🌱 はじまりの冒険者"
    return streak, title

def load_stats_and_logs():
    if not os.path.exists(CSV_FILE): return 0, 0, []
    total_exp, total_earned_gold, total_spent_gold, logs = 0, 0, 0, []
    with open(CSV_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                if row[1] == "SHOP_BUY":
                    try:
                        total_spent_gold += int(row[2])
                        total_exp += int(row[3])
                    except: pass
                else:
                    logs.insert(0, row)
                    try:
                        minutes = int(row[2])
                        total_exp += minutes
                        total_earned_gold += minutes
                    except: pass
    current_gold = max(0, total_earned_gold - total_spent_gold)
    return total_exp, current_gold, logs[:3]

# データの読み込み
total_exp, current_gold, logs = load_stats_and_logs()
streak, title = get_streak_info()

# 木のステータス決定
if total_exp >= 300: tree_icon, tree_name = "✨🌲✨", "世界樹 -Yggdrasil-"
elif total_exp >= 180: tree_icon, tree_name = "🌳", "生命の大樹"
elif total_exp >= 120: tree_icon, tree_name = "🌿", "すすくすく成木"
elif total_exp >= 60: tree_icon, tree_name = "🌱", "わくわく若葉"
elif total_exp >= 15: tree_icon, tree_name = "🍃", "ちいさな双葉"
else: tree_icon, tree_name = "🟫", "いにしえの聖地（土）"

# --- 🎨 画面の表示 ---
st.title("⚡ Study Forest Online ⚡")

# 🏆 ステータスヘッダー
col1, col2 = st.columns(2)
with col1:
    st.metric(label="現在の称号", value=title)
with col2:
    st.metric(label="🔥 連続ログイン", value=f"{streak} 日")

st.info(f"💰 所持魔貨: {current_gold} G")

# 🌲 世界樹の育成エリア
st.markdown(f"### <div style='text-align: center;'>{tree_name}</div>", unsafe_allow_html=True)
st.markdown(f"<div style='text-align: center; font-size: 100px; padding: 20px;'>{tree_icon}</div>", unsafe_allow_html=True)

# ゲージ表示
progress_percent = min(1.0, total_exp / 300)
st.progress(progress_percent, text=f"総魔力: {total_exp} / 300 EXP")

# 🧙‍♂️ 魔法ショップ
st.markdown("---")
st.markdown("### 🧙‍♂️ 秘密の魔法ショップ")
s_col1, s_col2 = st.columns(2)

with s_col1:
    st.markdown("**💧 聖なる涙** (木の魔力 +30 EXP)")
    if st.button("50 G で購入", key="buy_tear"):
        if current_gold >= 50:
            with open(CSV_FILE, "a", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow([datetime.now().strftime("%m/%d"), "SHOP_BUY", "50", "30"])
            st.success("💧 聖なる涙を購入しました！木が成長します！")
            st.rerun()
        else: st.error("ゴールドが足りません！")

with s_col2:
    st.markdown("**✨ 世界樹の肥料** (木の魔力 +100 EXP)")
    if st.button("120 G で購入", key="buy_fert"):
        if current_gold >= 120:
            with open(CSV_FILE, "a", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow([datetime.now().strftime("%m/%d"), "SHOP_BUY", "120", "100"])
            st.success("✨ 世界樹の肥料を購入しました！大成長します！")
            st.rerun()
        else: st.error("ゴールドが足りません！")

# 📝 本日の修練記録入力
st.markdown("---")
st.markdown("### 📝 本日の修行ログ")
with st.form("study_form"):
    subject = st.text_input("修得したスキル (例: Python)")
    time = st.number_input("瞑想した時間 (分)", min_value=1, max_value=300, value=30)
    submit = st.form_submit_button("修行を記録（1分=1G獲得）")
    
    if submit and subject:
        with open(CSV_FILE, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([datetime.now().strftime("%m/%d"), subject, str(time)])
        st.success(f"✨ {subject}を{time}分記録し、{time}G獲得しました！")
        st.rerun()

# 📜 履歴
st.markdown("### 📜 最近の修練記録")
for log in logs:
    st.text(f"【{log[0]}】 {log[1]} ➡️ +{log[2]}分")
