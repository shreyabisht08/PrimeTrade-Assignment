import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="PrimeTrade Sentiment Dashboard",
                   layout="wide", page_icon="📈")

# ── Load data 
@st.cache_data
def load_data():
    merged       = pd.read_csv('outputs/merged.csv', parse_dates=['date'])
    trader_stats = pd.read_csv('outputs/trader_stats.csv')
    closing      = pd.read_csv('outputs/closing.csv',  parse_dates=['date'])
    return merged, trader_stats, closing

merged, trader_stats, closing = load_data()

SENT_ORDER  = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']
SENT_COLORS = {
    'Extreme Fear':  '#d62728',
    'Fear':          '#ff7f0e',
    'Neutral':       '#bcbd22',
    'Greed':         '#2ca02c',
    'Extreme Greed': '#1f77b4',
}

# ── Sidebar ───────────────────────────────────────────────────────
st.sidebar.title("🎛️ Filters")
selected_sentiments = st.sidebar.multiselect(
    "Select Sentiment", SENT_ORDER, default=SENT_ORDER
)
min_date = merged['date'].min().date()
max_date = merged['date'].max().date()

st.sidebar.markdown("**Date Range**")
start_date = st.sidebar.date_input("From", value=min_date, min_value=min_date, max_value=max_date)
end_date   = st.sidebar.date_input("To",   value=max_date, min_value=min_date, max_value=max_date)

# Ensure start is before end
if start_date > end_date:
    st.sidebar.error("Start date must be before end date.")
    start_date, end_date = min_date, max_date

merged['date'] = pd.to_datetime(merged['date'])

filtered = merged[
    (merged['sentiment'].isin(selected_sentiments)) &
    (merged['date'] >= pd.Timestamp(start_date)) &
    (merged['date'] <= pd.Timestamp(end_date))
]

# Fallback — if filter returns empty, show all data
if len(filtered) == 0:
    filtered = merged[merged['sentiment'].isin(selected_sentiments)]
# ── Header ────────────────────────────────────────────────────────
st.title("📈 PrimeTrade — Trader Performance vs Market Sentiment")
st.markdown("Hyperliquid trader data × Bitcoin Fear & Greed Index | May 2023 – May 2025")

# ── KPI Cards ─────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Trading Days",   f"{len(filtered):,}")
col2.metric("Avg Daily PnL",        f"${filtered['total_pnl'].mean():,.0f}")
col3.metric("Avg Win Rate",         f"{filtered['avg_win_rate'].mean()*100:.1f}%")
col4.metric("Avg Leverage",         f"{filtered['avg_leverage'].mean():.1f}x")

st.divider()

# ── Row 1: Time series + Sentiment bar ───────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Rolling PnL vs Fear & Greed Index")
    s = filtered.sort_values('date').copy()
    s['roll_pnl'] = s['total_pnl'].rolling(14, min_periods=3).mean() / 1000

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=s['date'], y=s['roll_pnl'],
        fill='tozeroy', name='14d Avg PnL (USD k)',
        line=dict(color='green')
    ))
    fig.add_trace(go.Scatter(
        x=s['date'], y=s['fg_value'],
        name='FG Index', yaxis='y2',
        line=dict(color='orange', width=1)
    ))
    fig.update_layout(
        yaxis2=dict(overlaying='y', side='right', title='FG Index'),
        yaxis=dict(title='PnL (USD k)'),
        legend=dict(x=0, y=1),
        height=350, margin=dict(t=20)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Avg Daily PnL by Sentiment")
    grp = filtered.groupby('sentiment')['total_pnl'].mean().reindex(SENT_ORDER).dropna().reset_index()
    grp.columns = ['sentiment', 'avg_pnl']
    grp['avg_pnl'] = grp['avg_pnl'] / 1000

    fig2 = px.bar(
    grp, x='sentiment', y='avg_pnl',
    color='sentiment',
    color_discrete_map=SENT_COLORS,
    labels={'sentiment': 'Sentiment', 'avg_pnl': 'Avg PnL (USD k)'},
    height=350
    )
    fig2.update_layout(showlegend=False, margin=dict(t=20))
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Row 2: Leverage scatter + Win rate ───────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("FG Index vs Avg Leverage")
    fig3 = px.scatter(
        filtered, x='fg_value', y='avg_leverage',
        color='sentiment', color_discrete_map=SENT_COLORS,
        trendline='ols',
        labels={'fg_value': 'FG Value', 'avg_leverage': 'Avg Leverage (x)'},
        height=350
    )
    fig3.update_layout(margin=dict(t=20))
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("Win Rate by Sentiment")
    wr = filtered.groupby('sentiment')['avg_win_rate'].mean().reindex(SENT_ORDER).dropna().reset_index()
    wr.columns = ['sentiment', 'win_rate']
    wr['win_rate'] = wr['win_rate'] * 100

    fig4 = px.bar(
    wr, x='sentiment', y='win_rate',
    color='sentiment',
    color_discrete_map=SENT_COLORS,
    labels={'sentiment': 'Sentiment', 'win_rate': 'Win Rate (%)'},
    height=350
    )
    fig4.add_hline(y=50, line_dash='dash', line_color='black')
    fig4.update_layout(showlegend=False, margin=dict(t=20), yaxis_range=[0, 100])
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ── Row 3: Trader clusters ────────────────────────────────────────
st.subheader("Trader Behavioral Archetypes")
col1, col2 = st.columns([1, 2])

with col1:
    st.dataframe(
        trader_stats[['Account', 'archetype', 'total_pnl',
                      'avg_leverage', 'win_rate', 'total_trades']]
        .sort_values('total_pnl', ascending=False)
        .round(2),
        height=300
    )

with col2:
    if 'pca1' in trader_stats.columns:
        fig5 = px.scatter(
            trader_stats, x='pca1', y='pca2',
            color='archetype', size='total_trades',
            hover_data=['Account', 'total_pnl', 'avg_leverage'],
            labels={'pca1': 'PC1', 'pca2': 'PC2'},
            height=300
        )
        fig5.update_layout(margin=dict(t=20))
        st.plotly_chart(fig5, use_container_width=True)

st.divider()

# ── Row 4: Raw data explorer ──────────────────────────────────────
with st.expander("🔍 Explore Raw Daily Data"):
    st.dataframe(filtered.sort_values('date', ascending=False), height=300)