import streamlit as st
from components import Chart

st.set_page_config(
    page_title="Retail Sales KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(f"""
<style>
    /* Main theme colors */
    :root {{
        --primary-color: {"#2563EB"};
    }}
    
    /* KPI Card Styling */
    .kpi-card {{
        background: linear-gradient(135deg, var(--primary-color) 0%, #0ea5a5 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
        text-align: center;
    }}
    
    .kpi-value {{
        font-size: 2.25rem;
        font-weight: bold;
        margin: 10px 0;
    }}
    
    .kpi-label {{
        font-size: 0.8rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}

    
    
    /* Header styling */
    .main-header {{
        text-align: center;
        padding: 20px 0;
        background: linear-gradient(90deg, var(--primary-color) 0%, #0ea5a5 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }}
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        margin-top: 32px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        padding: 10px 20px;
        background-color: transparent;
        border-radius: 5px;
    }}
    
    .stTabs [aria-selected="true"] {{
        background-color: var(--primary-color);
        color: white;
    }}

    .st-ce{{
        background-color: var(--primary-color);
    }}

    .kpi-section-header {{
        font-size: 20px;
        font-weight: 600;
        color: #0ea5a5;
        margin-top: 20px;
        margin-bottom: 15px;
        border-bottom: 2px solid #0ea5a5;
        padding-bottom: 5px;
    }}
</style>
""", unsafe_allow_html=True)

st.title("📊 Retail Sales KPI Dashboard")
st.markdown("### Financial & Operational Analytics Platform")

c = Chart('data/sales.csv')
with st.sidebar:
    st.header("🔍 Filters")

    min_date = c.df['DATE'].min().date()
    max_date = c.df['DATE'].max().date()
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    stores = st.multiselect(
        "Select Stores: ", options=c.unique_values('STORE_NBR'), default=c.unique_values('STORE_NBR'))

    brand = st.multiselect(
        "Select Brands: ", options=c.unique_values('BRAND'), default=c.unique_values('BRAND'))

    lifestage = st.multiselect(
        "Select Customer Life Stage: ", options=c.unique_values('LIFESTAGE'), default=c.unique_values('LIFESTAGE'))

    customer_type = st.multiselect(
        "Select Customer Type: ", options=c.unique_values('PREMIUM_CUSTOMER'), default=c.unique_values('PREMIUM_CUSTOMER'))

c.set_filters(
    date_range=date_range,
    STORE_NBR=stores,
    BRAND=brand,
    LIFESTAGE=lifestage,
    PREMIUM_CUSTOMER=customer_type
)

st.markdown('<div class="kpi-section-header">💰 Financial KPIs</div>',
            unsafe_allow_html=True)
col1, col2, col3, col4, col5, col6 = st.columns(6)

kpis = c.compute_kpis()
with col1:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">💵 Total Revenue</div>
            <div class="kpi-value">${kpis['total_revenue']:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">💰 Gross Profit</div>
            <div class="kpi-value">${kpis['gross_profit']:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

with col3:
    delta_symbol = "📈" if kpis['mom_growth'] >= 0 else "📉"
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{delta_symbol} Revenue Growth</div>
            <div class="kpi-value">{kpis['mom_growth']:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">💳 Avg Transaction Value</div>
            <div class="kpi-value">${kpis['avg_transaction_value']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">👤 Revenue per Customer</div>
            <div class="kpi-value">${kpis['avg_revenue_per_customer']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col6:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🏬 Revenue per Store</div>
            <div class="kpi-value">${kpis['avg_revenue_per_store']:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('<div class="kpi-section-header">📊 Operations KPIs</div>',
            unsafe_allow_html=True)
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🛒 Total Transactions</div>
            <div class="kpi-value">{kpis['total_transactions']:,}</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">📦 Total Units Sold</div>
            <div class="kpi-value">{kpis['total_units']:,}</div>
        </div>
        """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🔢 Avg Units/Transaction</div>
            <div class="kpi-value">{kpis['avg_items_per_transaction']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🏪 Active Stores</div>
            <div class="kpi-value">{kpis['total_stores']}</div>
        </div>
        """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🎁 Active Products</div>
            <div class="kpi-value">{kpis['total_products']}</div>
        </div>
        """, unsafe_allow_html=True)

with col6:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">👥 Active Customers</div>
            <div class="kpi-value">{kpis['total_customers']:,}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('<div class="kpi-section-header">📈 Performance Metrics</div>',
            unsafe_allow_html=True)
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🔄 Avg Purchase Frequency</div>
            <div class="kpi-value">{kpis['avg_frequency']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🏷️ Total Brands</div>
            <div class="kpi-value">{kpis['total_brands']}</div>
        </div>
        """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">💲 Avg Product Price</div>
            <div class="kpi-value">${kpis['avg_price']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">📅 Avg Daily Revenue</div>
            <div class="kpi-value">${kpis['daily_avg']:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">⭐ Best Month</div>
            <div class="kpi-value">{kpis['best_month']}</div>
        </div>
        """, unsafe_allow_html=True)

with col6:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">📊 Units per Store</div>
            <div class="kpi-value">{kpis['turnover']:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)


tabs = st.tabs([
    "🎯 Executive Overview",
    "💰 Sales Performance",
    "🏪 Product Analytics",
    "🏬 Store Performance",
    "👥 Customer Insights",
    "📈 Advanced Analytics"
])

with tabs[0]:
    st.header("🎯 Executive Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Revenue Trend Over Time")
        st.plotly_chart(c.create_revenue_trend_chart(),
                        width='stretch')
    with col2:
        st.subheader("📊 Revenue vs Transactions")
        st.plotly_chart(c.create_revenue_vs_transactions_chart(),
                        width='stretch')

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎭 Customer Segment Distribution")
        st.plotly_chart(c.create_customer_segment_pie_chart(),
                        width='stretch')
    with col2:
        st.subheader("💎 Premium Customer Analysis")
        st.plotly_chart(c.create_premium_customer_chart(),
                        width='stretch')

with tabs[1]:
    st.header("💰 Sales Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📅 Daily Sales Pattern")
        st.plotly_chart(c.create_daily_sales_pattern_chart(),
                        width='stretch')

    with col2:
        st.subheader("📈 Month-over-Month Performance")
        st.plotly_chart(c.create_monthly_performance_chart(),
                        width='stretch')

    # Additional charts
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💰 Transaction Value Distribution")
        st.plotly_chart(c.create_transaction_distribution_chart(),
                        width='stretch')

    with col2:
        st.subheader("📊 Cumulative Revenue")
        st.plotly_chart(c.create_cumulative_revenue_chart(),
                        width='stretch')

with tabs[2]:
    st.header("🏪 Product & Brand Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Top 15 Products by Revenue")
        st.plotly_chart(c.create_top_products_revenue_chart(), width='stretch')

    with col2:
        st.subheader("📊 Top 10 Products by Units Sold")
        st.plotly_chart(c.create_top_products_units_chart(), width='stretch')

    # Brand Analysis
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏷️ Brand Market Share")
        st.plotly_chart(c.create_brand_market_share_chart(), width='stretch')

    with col2:
        st.subheader("📈 Brand Performance Matrix")
        st.plotly_chart(
            c.create_brand_performance_matrix_chart(), width='stretch')

    # Pack Size Analysis
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📦 Revenue by Pack Size Category")
        st.plotly_chart(c.create_pack_size_revenue_chart(), width='stretch')

    with col2:
        st.subheader("💰 Price per Unit by Top Brands")
        st.plotly_chart(c.create_price_by_brand_chart(), width='stretch')


with tabs[3]:
    st.header("🏬 Store Performance Analysis")

    st.subheader("📋 Store Performance Table")
    st.dataframe(c.create_store_performance_table(), width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏆 Top 20 Stores by Revenue")
        st.plotly_chart(c.create_top_stores_chart(), width='stretch')

    with col2:
        st.subheader("📉 Bottom 20 Stores by Revenue")
        st.plotly_chart(c.create_bottom_stores_chart(),
                        width='stretch')

    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("📊 Store Revenue Distribution")
        st.plotly_chart(c.create_store_distribution_chart(),
                        width='stretch')
    with col2:
        st.subheader("📦 Store Performance Box Plot")
        st.plotly_chart(c.create_store_boxplot_chart(),
                        width='stretch')


with tabs[4]:
    st.header("👥 Customer Insights Behavior & Segmentation")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🎭 Revenue by Customer Segment")
        st.plotly_chart(c.create_segment_revenue_chart(),
                        width='stretch')
    with col2:
        st.subheader("👥 Customer Distribution")
        st.plotly_chart(c.create_customer_distribution_chart(),
                        width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("💰 Avg Transaction Value by Segment")
        st.plotly_chart(c.create_atv_heatmap_chart(), width='stretch')

    with col2:
        st.subheader("🔄 Purchase Frequency Distribution")
        st.plotly_chart(c.create_purchase_frequency_chart(),
                        width='stretch')

    st.subheader("💎 Customer Lifetime Value by Segment")
    st.plotly_chart(c.create_clv_boxplot_chart(), width='stretch')

with tabs[5]:
    st.header("📈 Advanced Analytics & Insights")

    st.subheader("💡 Key Insights & Observations")
    monthly_data = c.filtered_df.groupby('YEAR_MONTH')['TOT_SALES'].sum()
    insights_col1, insights_col2, insights_col3 = st.columns(3)

    with insights_col1:
        top_product = c.filtered_df.groupby(
            'PROD_NAME')['TOT_SALES'].sum().idxmax()
        top_brand = c.filtered_df.groupby('BRAND')['TOT_SALES'].sum().idxmax()
        top_store = c.filtered_df.groupby(
            'STORE_NBR')['TOT_SALES'].sum().idxmax()
        st.info(f"""
        **Top Revenue Drivers**
        - Best Product: {top_product[:40]}...
        - Best Brand: {top_brand}
        - Best Store: #{top_store}
        """)

    with insights_col2:
        top_lifestage = c.filtered_df.groupby(
            'LIFESTAGE')['TOT_SALES'].sum().idxmax()
        most_customers = c.filtered_df.groupby(
            'LIFESTAGE')['LYLTY_CARD_NBR'].nunique().idxmax()
        best_atv = c.filtered_df.groupby('PREMIUM_CUSTOMER')[
            'TOT_SALES'].mean().idxmax()
        st.success(f"""
        **Customer Segments**
        - Highest Revenue: {top_lifestage}
        - Most Customers: {most_customers}
        - Best ATV: {best_atv}
        """)

    with insights_col3:
        best_month_name = monthly_data.idxmax() if len(monthly_data) > 0 else "N/A"
        total_products = c.filtered_df['PROD_NBR'].nunique()
        total_transactions = c.filtered_df['TXN_ID'].nunique()
        total_units = c.filtered_df['PROD_QTY'].sum()
        avg_items = total_units / total_transactions if total_transactions > 0 else 0
        st.warning(f"""
        **Trends & Patterns**
        - Peak Month: {best_month_name}
        - Avg Items/Txn: {avg_items:.2f}
        - Total Products: {total_products}
        """)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📈 Revenue Decomposition")
        st.plotly_chart(c.create_revenue_decomposition_chart(),
                        width='stretch')

    with col2:
        st.subheader("🔗 Correlation Matrix")
        st.plotly_chart(c.create_correlation_matrix_chart(),
                        width='stretch')

    st.subheader("📊 ABC Analysis (Pareto Chart)")
    st.plotly_chart(c.create_abc_analysis_chart(), width='stretch')

    st.subheader("📦 Top Product Pairs")
    fig = c.create_product_pairs_chart()
    if fig:
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No product pairs found in filtered data")

    st.subheader("🎯 RFM Segmentation")
    st.plotly_chart(c.create_rfm_scatter_chart(), width='stretch')
