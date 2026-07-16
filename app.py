import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
import json
import os

# --- 1. System & Premium UI Configuration (iOS Premium Silver Glassmorphism) ---
st.set_page_config(
    page_title="Wealth OS | Institutional Portfolio Terminal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS for High-Contrast iOS Silver Glassmorphic Feel
st.markdown("""
    <style>
    /* 全局背景與字型 - 蘋果系統高對比淺色設計 */
    .stApp {
        background: linear-gradient(135deg, #f5f5f7 0%, #e3e6ed 100%) !important;
        color: #1d1d1f !important;
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", sans-serif !important;
    }
    
    /* 調整主版面邊距，防止內容溢出 */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }
    
    /* iOS 奢華銀半透明毛玻璃卡片樣式 */
    div[data-testid="metric-container"], .glass-card, div[data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.6) !important;
        backdrop-filter: blur(20px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(190%) !important;
        border: 1px solid rgba(255, 255, 255, 0.5) !important;
        border-radius: 18px !important;
        box-shadow: 0 10px 30px 0 rgba(31, 38, 135, 0.06) !important;
        padding: 18px !important;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    
    /* 懸停動態效果 */
    div[data-testid="metric-container"]:hover, div[data-testid="stExpander"]:hover {
        border: 1px solid rgba(0, 122, 255, 0.3) !important;
        box-shadow: 0 12px 35px 0 rgba(0, 122, 255, 0.1) !important;
        transform: translateY(-2px);
    }
    
    /* 指標卡標題與數值高對比優化 */
    div[data-testid="metric-container"] label {
        color: #6e6e73 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 1.2px !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #1d1d1f !important;
        font-size: 30px !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
    }
    
    /* 調整 Metric 趨勢標籤字型 */
    div[data-testid="stMetricDelta"] {
        font-weight: 600 !important;
    }
    
    /* iOS 經典湛藍圓角按鈕 */
    .stButton > button {
        background: linear-gradient(135deg, #007AFF 0%, #0051FF 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 8px 20px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 12px rgba(0, 122, 255, 0.2) !important;
        width: 100%;
    }
    .stButton > button:hover {
        transform: scale(1.01) !important;
        box-shadow: 0 6px 16px rgba(0, 122, 255, 0.35) !important;
    }
    
    /* 側邊欄 iOS 風格淺色優化 */
    section[data-testid="stSidebar"] {
        background-color: rgba(245, 245, 247, 0.9) !important;
        backdrop-filter: blur(25px) !important;
        border-right: 1px solid rgba(0, 0, 0, 0.08) !important;
    }
    
    /* 隱藏預設 Streamlit 標記 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# --- 2. Portfolio Database Storage & Memory Engine ---
DB_FILE = "portfolio_db.json"

def load_db():
    # 預設數據庫架構 (頂級私銀模擬組合)
    initial_portfolio = [
        {'id': 1, 'name': 'Tencent Holdings (0700.HK)', 'category': 'Equities', 'risk': 'High', 'currency': 'HKD', 'cost_orig': 150000.0, 'current_orig': 190000.0},
        {'id': 2, 'name': 'US Treasury 10Y Note', 'category': 'Fixed Income', 'risk': 'Low', 'currency': 'USD', 'cost_orig': 10000.0, 'current_orig': 10350.0},
        {'id': 3, 'name': 'BNP Gold-Linked Structured Note', 'category': 'Structured Products', 'risk': 'Medium', 'currency': 'USD', 'cost_orig': 50000.0, 'current_orig': 52100.0},
        {'id': 4, 'name': 'NVIDIA Corp (NVDA.US)', 'category': 'Equities', 'risk': 'High', 'currency': 'USD', 'cost_orig': 11000.0, 'current_orig': 12800.0},
        {'id': 5, 'name': 'USD High-Yield Time Deposit', 'category': 'Cash & Equivalents', 'risk': 'Low', 'currency': 'USD', 'cost_orig': 100000.0, 'current_orig': 102500.0}
    ]
    default_structure = {
        "active_preset": "Default_Model_Portfolio",
        "presets": {
            "Default_Model_Portfolio": initial_portfolio
        }
    }

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return default_structure
    else:
        # 雲端部署時若無檔案則自動建立預設值，防止崩潰
        try:
            with open(DB_FILE, 'w', encoding='utf-8') as f:
                json.dump(default_structure, f, ensure_ascii=False, indent=4)
        except:
            pass
        return default_structure

def save_db(db_data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(db_data, f, ensure_ascii=False, indent=4)

# --- 3. State & Core FX Parameter Initialization ---
db = load_db()

# iOS Financial Vibrant Color Palette
FINANCIAL_COLORS = {
    'Equities': '#007AFF',            # Vibrant Blue
    'Fixed Income': '#34C759',        # System Green
    'Structured Products': '#AF52DE', # Purple
    'Cash & Equivalents': '#8E8E93',  # Grey
    'Mutual Funds': '#FF9500',        # Orange
    'Alternatives': '#30B0C7'         # Teal
}

default_fx = {
    'HKD': 1.0, 'USD': 0.1282, 'TWD': 4.1200, 
    'CNY': 0.9310, 'EUR': 0.1185, 'JPY': 20.1500, 'GBP': 0.1012
}

if 'fx_rates' not in st.session_state:
    st.session_state.fx_rates = pd.DataFrame([
        {"Currency": k, "Rate_to_HKD": v} for k, v in default_fx.items()
    ])

if 'reporting_currency' not in st.session_state:
    st.session_state.reporting_currency = 'HKD'

current_fx_dict = dict(zip(st.session_state.fx_rates['Currency'], st.session_state.fx_rates['Rate_to_HKD']))

def get_cross_rate(from_curr, to_curr):
    if from_curr not in current_fx_dict or to_curr not in current_fx_dict:
        return 1.0
    return current_fx_dict[to_curr] / current_fx_dict[from_curr]

# --- 4. Sidebar Configuration Console ---
with st.sidebar:
    st.markdown("<h2 style='color:#1d1d1f; font-weight:700; margin-top:0px;'>🏛️ Global Parameters</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    # 投資組合配置記憶與保存 (Memory Presets Engine)
    st.markdown("<h4 style='color:#1d1d1f; font-weight:600;'>💾 Portfolio Memory Presets</h4>", unsafe_allow_html=True)
    
    preset_list = list(db["presets"].keys())
    active_preset = st.selectbox("Select Active Portfolio", options=preset_list, index=preset_list.index(db["active_preset"]))
    
    if active_preset != db["active_preset"]:
        db["active_preset"] = active_preset
        save_db(db)
        st.rerun()

    new_preset_name = st.text_input("Save Current Config As:", placeholder="e.g., Conservative_Q3")
    if st.button("💾 Save Preset"):
        if new_preset_name:
            db["presets"][new_preset_name] = db["presets"][active_preset]
            db["active_preset"] = new_preset_name
            save_db(db)
            st.toast(f"Preset '{new_preset_name}' saved successfully!", icon="💾")
            st.rerun()
        else:
            st.warning("Please enter a valid preset name.")

    st.markdown("---")
    
    # 記帳基準貨幣 (Reporting Currency)
    rep_curr = st.selectbox(
        "Reporting Currency (Base)", 
        options=list(current_fx_dict.keys()), 
        index=list(current_fx_dict.keys()).index(st.session_state.reporting_currency)
    )
    if rep_curr != st.session_state.reporting_currency:
        st.session_state.reporting_currency = rep_curr
        st.rerun()
        
    st.markdown("---")
    st.markdown("<h4 style='color:#1d1d1f; font-weight:600;'>💱 FX Valuation Matrix (to HKD)</h4>", unsafe_allow_html=True)
    
    edited_fx_df = st.data_editor(
        st.session_state.fx_rates, 
        num_rows="fixed",
        use_container_width=True,
        column_config={
            "Currency": st.column_config.TextColumn("Currency", disabled=True),
            "Rate_to_HKD": st.column_config.NumberColumn("Multiplier", format="%.4f")
        }
    )
    
    if st.button("🔄 Update FX Rates & Revalue"):
        st.session_state.fx_rates = edited_fx_df
        st.toast("FX Valuation Matrix Updated!", icon="🔄")
        st.rerun()

# --- 5. Main Dashboard Engine ---
st.markdown("<h1 style='color:#1d1d1f; font-weight:800; letter-spacing:-1.5px; margin-bottom: 2px;'>💼 WEALTH OS</h1>", unsafe_allow_html=True)
st.markdown("<p style='color:#86868b; font-size:16px; margin-top:0px; margin-bottom:25px;'>Cross-Asset Portfolio Management & Tactical Risk Terminal</p>", unsafe_allow_html=True)

# 獲取當前組合名下的資產數據
portfolio_data = db["presets"][db["active_preset"]]
df = pd.DataFrame(portfolio_data)

if df.empty:
    st.info("💡 Portfolio is empty. Book a new transaction below to start.")
else:
    # 核心金融估值引擎 (Cross-Currency MtM Engine)
    rep_curr = st.session_state.reporting_currency
    df['Valuation_FX'] = df['currency'].apply(lambda c: get_cross_rate(c, rep_curr))
    df['Book_Cost_Rep'] = df['cost_orig'] * df['Valuation_FX']
    df['MtM_Value_Rep'] = df['current_orig'] * df['Valuation_FX']
    df['Unrealized_PnL_Rep'] = df['MtM_Value_Rep'] - df['Book_Cost_Rep']
    df['Total_Return_%'] = (df['Unrealized_PnL_Rep'] / df['Book_Cost_Rep']) * 100

    # 組合級指標聚合
    agg_cost = df['Book_Cost_Rep'].sum()
    agg_val = df['MtM_Value_Rep'].sum()
    agg_pnl = df['Unrealized_PnL_Rep'].sum()
    agg_roi = (agg_pnl / agg_cost * 100) if agg_cost > 0 else 0

    # ==================== A. EXECUTIVE SUMMARY (KPIs) ====================
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Net Asset Value ({rep_curr})", f"{agg_val:,.2f}")
    c2.metric(f"Total Book Cost ({rep_curr})", f"{agg_cost:,.2f}")
    c3.metric(f"Unrealized P&L ({rep_curr})", f"{agg_pnl:+,.2f}", f"{agg_roi:+.2f}%")
    
    high_risk_val = df[df['risk'] == 'High']['MtM_Value_Rep'].sum()
    risk_pct = (high_risk_val / agg_val) * 100 if agg_val > 0 else 0
    c4.metric("High-Risk Asset Allocation", f"{risk_pct:.1f}%", "Alert: Leverage High" if risk_pct > 60 else "Healthy Exposure", delta_color="inverse" if risk_pct > 60 else "normal")

    st.markdown("<br>", unsafe_allow_html=True)

    # ==================== B. TACTICAL VISUALIZATION (CHARTS) ====================
    chart_c1, chart_c2 = st.columns([1, 1])
    
    with chart_c1:
        fig_cat = px.pie(
            df, values='MtM_Value_Rep', names='category', 
            title='<b>Strategic Asset Allocation (SAA)</b>',
            hole=0.6, 
            color='category',
            color_discrete_map=FINANCIAL_COLORS
        )
        fig_cat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", 
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#1d1d1f", 
            legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            margin=dict(t=50, b=40, l=15, r=15)
        )
        fig_cat.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with chart_c2:
        risk_grouped = df.groupby('risk')['MtM_Value_Rep'].sum().reset_index()
        fig_risk = px.bar(
            risk_grouped, x='risk', y='MtM_Value_Rep', 
            title='<b>Risk Exposure Profile & VaR Limits</b>',
            color='risk', 
            color_discrete_map={'High':'#FF3B30', 'Medium':'#FF9500', 'Low':'#34C759'}
        )
        fig_risk.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", 
            plot_bgcolor="rgba(0,0,0,0)", 
            font_color="#1d1d1f", 
            xaxis=dict(title="Risk Class", showgrid=False, title_font=dict(size=12, color="#1d1d1f")),
            yaxis=dict(title=f"Value ({rep_curr})", showgrid=True, gridcolor="rgba(0,0,0,0.06)", title_font=dict(size=12, color="#1d1d1f")),
            margin=dict(t=50, b=40, l=15, r=15)
        )
        st.plotly_chart(fig_risk, use_container_width=True)

    st.markdown("<hr style='border: 1px solid rgba(0,0,0,0.08); margin-top:30px; margin-bottom:30px;'>", unsafe_allow_html=True)

    # ==================== C. TRANSACTION LEDGER & POSITION HOLDINGS ====================
    st.subheader(f"📋 Portfolio Ledger holdings: Presets [{active_preset}]")
    
    # Financial Statement Format DataFrame
    show_df = pd.DataFrame()
    show_df['Asset Class / Instrument'] = df['name']
    show_df['Asset Category'] = df['category']
    show_df['Risk Class'] = df['risk']
    show_df['Traded CCY'] = df['currency']
    show_df['Book Cost (Traded)'] = df['cost_orig'].map('{:,.2f}'.format)
    show_df['MtM Valuation (Traded)'] = df['current_orig'].map('{:,.2f}'.format)
    show_df[f'Valuation FX (to {rep_curr})'] = df['Valuation_FX'].map('{:.4f}'.format)
    show_df[f'Book Cost ({rep_curr})'] = df['Book_Cost_Rep'].map('{:,.2f}'.format)
    show_df[f'MtM Valuation ({rep_curr})'] = df['MtM_Value_Rep'].map('{:,.2f}'.format)
    show_df[f'Unrealized P&L ({rep_curr})'] = df['Unrealized_PnL_Rep'].map('{:+,.2f}'.format)
    show_df['Total Return (ROI)'] = df['Total_Return_%'].map('{:+.2f}%'.format)
    
    def color_financials(val):
        if isinstance(val, str) and ('+' in val or '-' in val):
            # 淺色背景中使用高對比極光綠 (#00875A) 與經典蘋果紅 (#FF3B30)
            color = '#00875A' if '+' in val else '#FF3B30'
            return f'color: {color}; font-weight: bold;'
        return ''
        
    st.dataframe(
        show_df.style.map(color_financials, subset=[f'Unrealized P&L ({rep_curr})', 'Total Return (ROI)']), 
        use_container_width=True, 
        height=260
    )
    
    # Sidebar CSV Export Feature
    csv_data = show_df.to_csv(index=False).encode('utf-8-sig')
    st.sidebar.download_button(
        label="📥 Export Valuation Statement (CSV)",
        data=csv_data,
        file_name=f"WealthOS_MtM_Valuation_{datetime.date.today()}.csv",
        mime="text/csv"
    )

    # ==================== D. TRADE EXECUTION & TRANSACTION ENTRY (FORM) ====================
    st.markdown("<br>", unsafe_allow_html=True)
    action_c1, action_c2 = st.columns([2, 1])
    
    with action_c1:
        with st.expander("➕ Book New Transaction (交易入帳/新增頭寸)", expanded=False):
            with st.form("add_asset_form_v2", clear_on_submit=True):
                col_i1, col_i2, col_i3 = st.columns(3)
                new_name = col_i1.text_input("Asset / Instrument Name", placeholder="e.g., Apple Inc. (AAPL)")
                new_cat = col_i2.selectbox("Asset Class Category", list(FINANCIAL_COLORS.keys()))
                new_risk = col_i3.selectbox("Risk Exposure Class", ["High", "Medium", "Low"])
                
                col_i4, col_i5, col_i6 = st.columns(3)
                new_curr = col_i4.selectbox("Transaction Currency", list(current_fx_dict.keys()))
                new_cost = col_i5.number_input("Transaction Book Cost (Local CCY)", min_value=0.0, value=10000.0)
                new_val = col_i6.number_input("Current MtM Valuation (Local CCY)", min_value=0.0, value=10500.0)
                
                if st.form_submit_button("💼 Confirm and Book Transaction"):
                    if new_name:
                        next_id = max([x['id'] for x in db["presets"][active_preset]]) + 1 if db["presets"][active_preset] else 1
                        db["presets"][active_preset].append({
                            'id': next_id, 'name': new_name, 'category': new_cat, 'risk': new_risk,
                            'currency': new_curr, 'cost_orig': new_cost, 'current_orig': new_val
                        })
                        save_db(db)
                        st.toast("Transaction booked & saved to local storage!", icon="💾")
                        st.rerun()
                    else:
                        st.error("Invalid entry: Asset / Instrument Name cannot be empty.")

    with action_c2:
        with st.expander("🗑️ Unwind Position (平倉/剔除持倉)", expanded=False):
            # 【修復 KeyError】: 將格式化讀取改回原本的資料欄位 'name'
            del_target = st.selectbox(
                "Select Asset to Unwind", 
                options=df['id'].tolist(), 
                format_func=lambda x: f"ID:{x} | {df[df['id']==x]['name'].values[0]}"
            )
            if st.button("🔥 Confirm Position Unwinding", type="primary"):
                db["presets"][active_preset] = [x for x in db["presets"][active_preset] if x['id'] != del_target]
                save_db(db)
                st.toast("Position unwound successfully!", icon="🗑️")
                st.rerun()
