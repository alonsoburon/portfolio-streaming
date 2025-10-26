"""Reusable dashboard components"""
import streamlit as st
import plotly.graph_objects as go
from typing import Dict, Any, List
from datetime import datetime


def render_metric_card(title: str, value: str, delta: str = None, icon: str = "📊"):
    """Render a metric card"""
    with st.container():
        st.markdown(f"### {icon} {title}")
        col1, col2 = st.columns([3, 1])
        with col1:
            st.metric(label="", value=value, delta=delta)


def render_status_indicator(status: str = "online"):
    """Render a status indicator"""
    status_colors = {
        "online": "#00ff00",
        "offline": "#ff0000",
        "warning": "#ffaa00"
    }
    
    color = status_colors.get(status, "#666666")
    
    st.markdown(f"""
    <div style="
        position: fixed;
        top: 10px;
        right: 10px;
        background-color: {color};
        color: white;
        padding: 5px 10px;
        border-radius: 15px;
        font-size: 12px;
        z-index: 1000;
        opacity: 0.9;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    ">
        ● {status.upper()}
    </div>
    """, unsafe_allow_html=True)


def render_refresh_button():
    """Render a styled refresh button"""
    if st.button("🔄 Refresh", type="primary", use_container_width=True):
        st.rerun()


def render_last_updated():
    """Render last updated timestamp"""
    now = datetime.now()
    st.markdown(f"""
    <div class="last-updated">
        Last updated: {now.strftime('%H:%M:%S')}
    </div>
    """, unsafe_allow_html=True)


def render_funnel_chart(funnel_data: Dict[str, int]):
    """Render a conversion funnel chart"""
    stages = list(funnel_data.keys())
    values = list(funnel_data.values())
    
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        textinfo="value+percent initial"
    ))
    
    fig.update_layout(
        title="Conversion Funnel",
        height=400
    )
    
    return fig


def render_time_series(data: List[Dict[str, Any]], x_col: str, y_col: str, title: str):
    """Render a time series chart"""
    import pandas as pd
    
    df = pd.DataFrame(data)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x_col],
        y=df[y_col],
        mode='lines+markers',
        name=y_col
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col,
        yaxis_title=y_col,
        hovermode='x unified'
    )
    
    return fig


def render_alert(alert_type: str, message: str):
    """Render an alert box"""
    if alert_type == "success":
        st.success(message)
    elif alert_type == "warning":
        st.warning(message)
    elif alert_type == "error":
        st.error(message)
    else:
        st.info(message)


def render_kpi_row(kpis: List[Dict[str, Any]]):
    """Render a row of KPIs"""
    cols = st.columns(len(kpis))
    
    for col, kpi in zip(cols, kpis):
        with col:
            st.metric(
                label=kpi.get("label", ""),
                value=kpi.get("value", ""),
                delta=kpi.get("delta")
            )
