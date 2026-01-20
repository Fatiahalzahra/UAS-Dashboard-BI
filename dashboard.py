import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# 1. Konfigurasi halaman
st.set_page_config(page_title="Alumni BI Dashboard", layout="wide")

THEME = {
    "bg_dark": "#000000",
    "card_bg": "#0D1B2A",
    "accent_blue": "#1E3A8A",
    "border_blue": "#415A77",
    "text_white": "#FFFFFF",
    "text_grey": "#A0AEC0"
}

# CSS style
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700&display=swap');
    html, body, [class*="css"] {{ font-family: 'Montserrat', sans-serif; background-color: {THEME['bg_dark']}; }}
    .main .block-container {{ padding-top: 1rem; padding-bottom: 0rem; }} 
    .card-container {{
        background-color: {THEME['card_bg']};
        padding: 15px; 
        border-radius: 12px;
        border: 1px solid {THEME['border_blue']};
        text-align: center;
        margin-bottom: 5px;
    }}
    .card-title {{ color: {THEME['text_grey']}; font-size: 11px; letter-spacing: 1px; text-transform: uppercase; }}
    .card-value {{ color: {THEME['text_white']}; font-size: 24px; font-weight: 700; margin-top: 5px; }}
    h1 {{ font-size: 22px !important; margin-bottom: 0.5rem !important; }}
    h3 {{ font-size: 16px !important; margin-top: 0.5rem !important; }}
    </style>
    """, unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    file_path = 'Data_Raw_UAS_Rilis (1).xlsx'
    df_a = pd.read_excel(file_path, sheet_name='alumni_profile')
    df_l = pd.read_excel(file_path, sheet_name='source_app_logs')
    return df_a, df_l

def create_gauge_chart(value, title):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title, 'font': {'size': 14, 'color': 'white'}},
        number={'suffix': "%", 'font': {'size': 20, 'color': 'white'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': THEME['accent_blue']},
            'bgcolor': "rgba(0,0,0,0)",
            'steps': [
                {'range': [0, 50], 'color': '#0A1128'},
                {'range': [75, 100], 'color': '#3E5C76'}
            ],
        }
    ))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', height=180, margin=dict(t=30, b=0, l=20, r=20))
    return fig

try:
    df_alumni, df_logs = load_data()
    selected_alumni = st.sidebar.selectbox("Pilih Nama Alumni", ["Semua Alumni"] + sorted(df_alumni['Nama'].unique().tolist()))

    if selected_alumni == "Semua Alumni":
        t_spend, t_inc, non_ess, dig_dom, cash_dep = 81158000, 278250000, 27.8, 87.3, 81.3
        paylater_rate, sub_intensity, promo_idx = 10.0, 27.4, 38.5
        data_filtered = df_logs
    else:
        prof = df_alumni[df_alumni['Nama'] == selected_alumni].iloc[0]
        t_spend, t_inc = prof['Total_Spending'], prof['Income_Mid_Estimate']
        non_ess, dig_dom, cash_dep = prof['Non-Essential Spending Ratio (%)']*100, prof['Digital Spending Dominance (%)']*100, prof['Cashless Dependency Ratio (%)']*100
        paylater_rate = prof['Paylater Usage Rate (%)']*100
        sub_intensity = prof['Subscription Intensity']*100
        promo_idx = prof['Promo Sensitivity Index (%)']*100
        data_filtered = df_logs[df_logs['Clean_Alumni_ID'] == prof['Alumni_ID']]

    # Judul Dashboard
    st.markdown("<h1 style='text-align: center;'>DASHBOARD INTELIJEN KEUANGAN & ANALISIS RISIKO PERILAKU ALUMNI</h1>", unsafe_allow_html=True)

    # 1. Cards (Satu Baris)
    col1, col2 = st.columns(2)
    col1.markdown(f'<div class="card-container"><div class="card-title">Total Pengeluaran</div><div class="card-value">Rp {t_spend:,.0f}</div></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="card-container"><div class="card-title">Estimasi Pendapatan</div><div class="card-value">Rp {t_inc:,.0f}</div></div>', unsafe_allow_html=True)

    # 2. Gauge (Satu Baris)
    r1, r2, r3 = st.columns(3)
    r1.plotly_chart(create_gauge_chart(non_ess, "Rasio Non-Esensial"), use_container_width=True)
    r2.plotly_chart(create_gauge_chart(dig_dom, "Dominasi Digital"), use_container_width=True)
    r3.plotly_chart(create_gauge_chart(cash_dep, "Ketergantungan Tunai"), use_container_width=True)

    # 3. Chart Tengah
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("<h3 style='text-align: center;'>Esensial vs Non-Esensial</h3>", unsafe_allow_html=True)
        df_pie = data_filtered.groupby('Is_Non_Essential')['Nominal_Clean'].sum().reset_index()
        fig_pie = px.pie(df_pie, values='Nominal_Clean', names=df_pie['Is_Non_Essential'].map({0:'Esensial', 1:'Non-Esensial'}), hole=0.5, color_discrete_sequence=[THEME['accent_blue'], '#0D1B2A'])
        fig_pie.update_layout(height=250, margin=dict(t=0, b=0), paper_bgcolor='rgba(0,0,0,0)', showlegend=True, legend=dict(font=dict(color="white")))
        st.plotly_chart(fig_pie, use_container_width=True)

    with c_right:
        st.markdown("<h3 style='text-align: center;'>Top Platform</h3>", unsafe_allow_html=True)
        df_bar = data_filtered.groupby('Platform')['Nominal_Clean'].sum().reset_index().sort_values('Nominal_Clean')
        fig_bar = px.bar(df_bar.tail(8), x='Nominal_Clean', y='Platform', orientation='h', color_discrete_sequence=[THEME['accent_blue']])
        fig_bar.update_layout(height=250, margin=dict(t=0, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color="white"), xaxis=dict(visible=False))
        st.plotly_chart(fig_bar, use_container_width=True)

    # 4. Baris Bawah (Tanpa Garis Pemisah)
    b1, b2 = st.columns(2)
    
    with b1:
        st.markdown("<h3 style='text-align: center;'>Beban Finansial: Paylater & Subs</h3>", unsafe_allow_html=True)
        fig_debt = px.bar(
            x=['Paylater Usage', 'Subscription Intensity'],
            y=[paylater_rate, sub_intensity],
            color_discrete_sequence=[THEME['border_blue']]
        )
        fig_debt.update_layout(height=200, margin=dict(t=20, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', 
                               font=dict(color="white"), yaxis=dict(title="Persentase (%)", range=[0, 100]), xaxis=dict(title=""))
        st.plotly_chart(fig_debt, use_container_width=True)

    with b2:
        st.markdown("<h3 style='text-align: center;'>Sensitivitas Promo Aplikasi</h3>", unsafe_allow_html=True)
        fig_promo = go.Figure(go.Indicator(
            mode="number+delta",
            value=promo_idx,
            number={'suffix': "%", 'font': {'size': 40, 'color': 'white'}},
            domain={'x': [0, 1], 'y': [0, 1]}
        ))
        fig_promo.update_layout(height=200, paper_bgcolor='rgba(0,0,0,0)', margin=dict(t=40, b=20))
        st.plotly_chart(fig_promo, use_container_width=True)

except Exception as e:
    st.error(f"Error: {e}")