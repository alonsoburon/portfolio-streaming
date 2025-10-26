"""Streamlit dashboard for real-time analytics"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import time

from src.storage.database import AnalyticsDatabase
from src.storage.cleanup import DataCleanup
from src.dashboard.components import render_status_indicator, render_refresh_button, render_last_updated
from config.settings import DASHBOARD_REFRESH_SECONDS, DATABASE_PATH

# Page config
st.set_page_config(
    page_title="E-commerce Real-time Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 8px;
    }
    .refresh-indicator {
        position: fixed;
        top: 10px;
        right: 10px;
        background-color: #00ff00;
        color: white;
        padding: 5px 10px;
        border-radius: 15px;
        font-size: 12px;
        z-index: 1000;
        opacity: 0.8;
    }
    .last-updated {
        color: #666;
        font-size: 0.8em;
        text-align: center;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_database():
    """Get database connection"""
    db = AnalyticsDatabase(DATABASE_PATH)
    return db


def main():
    """Main dashboard"""
    st.title("🛒 Real-time E-commerce Analytics Dashboard")
    
    # Initialize database and cleanup
    db = get_database()
    cleanup = DataCleanup()
    
    # Status indicator
    render_status_indicator("online")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Manual refresh button
        render_refresh_button()
        
        st.markdown("---")
        st.header("📊 Data Stats")
        total_revenue = db.get_total_revenue()
        total_purchases = db.get_total_purchases()
        total_users = db.get_unique_users_count()
        
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
        st.metric("Total Purchases", f"{total_purchases:,}")
        st.metric("Unique Users", f"{total_users:,}")
        
        st.markdown("---")
        st.header("💾 Storage Info")
        storage_stats = cleanup.get_storage_stats()
        
        st.metric("Database Size", f"{storage_stats['database_size_mb']} MB")
        st.metric("Parquet Files", f"{storage_stats['parquet_files_count']}")
        st.metric("Total Storage", f"{storage_stats['total_size_mb']} MB")
        
        # Storage health indicator
        if storage_stats['total_size_mb'] > 80:
            st.error("⚠️ Storage usage is high!")
        elif storage_stats['total_size_mb'] > 50:
            st.warning("⚠️ Storage usage is moderate")
        else:
            st.success("✅ Storage usage is healthy")
        
        st.markdown("---")
        st.info("💡 **Tip**: Use the 'Refresh' button to update data without interrupting navigation.")
    
    # Main metrics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Total Revenue",
            value=f"${total_revenue:,.2f}",
            delta=f"+{total_revenue * 0.1:.2f}" if total_revenue > 0 else "0"
        )
    
    with col2:
        st.metric(
            label="🛍️ Purchases",
            value=f"{total_purchases:,}",
            delta=f"+{int(total_purchases * 0.05)}" if total_purchases > 0 else "0"
        )
    
    with col3:
        avg_order = total_revenue / total_purchases if total_purchases > 0 else 0
        st.metric(
            label="📦 Avg Order Value",
            value=f"${avg_order:.2f}"
        )
    
    with col4:
        st.metric(
            label="👥 Active Users",
            value=f"{total_users:,}"
        )
    
    st.markdown("---")
    
    # Recent events table
    st.subheader("📋 Recent Events")
    recent_events = db.get_recent_events(limit=50)
    
    if recent_events:
        df_events = pd.DataFrame(recent_events)
        df_events = df_events[['event_type', 'timestamp', 'user_id', 'product_name', 'product_price']]
        
        # Keep event types in English
        event_type_translation = {
            'page_view': 'Page View',
            'add_to_cart': 'Add to Cart',
            'purchase': 'Purchase',
            'remove_from_cart': 'Remove from Cart'
        }
        df_events['event_type'] = df_events['event_type'].map(event_type_translation).fillna(df_events['event_type'])
        
        st.dataframe(df_events, use_container_width=True, height=300)
    else:
        st.info("No events yet. Start the pipeline to see real-time data!")
    
    # Charts section
    col1, col2 = st.columns(2)
    
    # Main charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Event Types Distribution")
        if recent_events:
            event_counts = df_events['event_type'].value_counts()
            fig = px.pie(
                values=event_counts.values,
                names=event_counts.index,
                title="Event Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Waiting for events...")
    
    with col2:
        st.subheader("📈 Recent Activity (Last 30 Minutes)")
        
        # Get all purchases from database for last 30 minutes
        import sqlite3
        from datetime import datetime, timedelta
        
        cutoff_time = (datetime.now() - timedelta(minutes=30)).isoformat()
        
        try:
            conn = sqlite3.connect(str(DATABASE_PATH))
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    strftime('%Y-%m-%d %H:%M:00', timestamp) as minute_timestamp,
                    SUM(total_amount) as revenue,
                    COUNT(*) as purchases
                FROM purchases 
                WHERE timestamp >= ?
                GROUP BY strftime('%Y-%m-%d %H:%M:00', timestamp)
                ORDER BY minute_timestamp
            """, (cutoff_time,))
            
            results = cursor.fetchall()
            conn.close()
            
            if results:
                # Convert to DataFrame
                df_minute = pd.DataFrame(results, columns=['minute_timestamp', 'revenue', 'purchases'])
                df_minute['minute_timestamp'] = pd.to_datetime(df_minute['minute_timestamp'])
                
                # Create subplot with secondary y-axis
                from plotly.subplots import make_subplots
                
                fig = make_subplots(
                    rows=2, cols=1,
                    subplot_titles=('Revenue per Minute', 'Purchases per Minute'),
                    vertical_spacing=0.2
                )
                
                # Revenue chart
                fig.add_trace(
                    go.Scatter(
                        x=df_minute['minute_timestamp'],
                        y=df_minute['revenue'],
                        mode='lines+markers',
                        name='Revenue ($)',
                        line=dict(color='#2ca02c', width=2),
                        marker=dict(size=4)
                    ),
                    row=1, col=1
                )
                
                # Purchases chart
                fig.add_trace(
                    go.Scatter(
                        x=df_minute['minute_timestamp'],
                        y=df_minute['purchases'],
                        mode='lines+markers',
                        name='Purchases',
                        line=dict(color='#d62728', width=2),
                        marker=dict(size=4)
                    ),
                    row=2, col=1
                )
                
                fig.update_layout(
                    height=450,
                    showlegend=False,
                    xaxis=dict(tickformat='%H:%M'),
                    xaxis2=dict(tickformat='%H:%M'),
                    margin=dict(t=40, b=40, l=40, r=40)
                )
                
                fig.update_yaxes(title_text="Revenue ($)", row=1, col=1)
                fig.update_yaxes(title_text="Purchases", row=2, col=1)
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No purchases in the last 30 minutes")
                
        except Exception as e:
            st.error(f"Error loading data: {e}")
            st.info("No recent purchases in the last 30 minutes")
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        render_last_updated()
    with col2:
        st.caption(f"Database: {DATABASE_PATH.name}")
    with col3:
        st.caption("Real-time E-commerce Analytics Pipeline")


if __name__ == "__main__":
    main()
