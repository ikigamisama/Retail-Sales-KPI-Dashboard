import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


PRIMARY_COLOR = '#1E40AF'
SECONDARY_COLOR = '#2563EB'

COLOR_PALETTE = [
    '#1E40AF', '#2563EB', '#3B82F6', '#60A5FA', '#93C5FD',
    '#DBEAFE', '#1E3A8A', '#1E429F', '#2563EB', '#3B82F6'
]


@st.cache_data
def load_data(csv_file: str) -> pd.DataFrame:
    df = pd.read_csv(csv_file, low_memory=False)
    return df


class Data:
    def __init__(self, csv_file):
        self.df = load_data(csv_file)
        self.filtered_df = self.df.copy()
        self.init_feat_df()

        self.filters = {
            'date_range': None,
            "STORE_NBR": None,
            'BRAND': None,
            'LIFESTAGE': None,
            'PREMIUM_CUSTOMER': None
        }

    def init_feat_df(self):
        self.df['DATE'] = pd.to_datetime(self.df['DATE'], format='%m/%d/%Y')

        # Create derived columns
        self.df['YEAR'] = self.df['DATE'].dt.year
        self.df['MONTH'] = self.df['DATE'].dt.month
        self.df['MONTH_NAME'] = self.df['DATE'].dt.strftime('%b')
        self.df['QUARTER'] = self.df['DATE'].dt.quarter
        self.df['WEEK'] = self.df['DATE'].dt.isocalendar().week
        self.df['DAY_OF_WEEK'] = self.df['DATE'].dt.day_name()
        self.df['DAY_OF_WEEK_NUM'] = self.df['DATE'].dt.dayofweek
        self.df['YEAR_MONTH'] = self.df['DATE'].dt.to_period('M').astype(str)
        self.df['PRICE_PER_UNIT'] = self.df['TOT_SALES'] / self.df['PROD_QTY']

        # Pack size categories
        self.df['PACK_SIZE_CATEGORY'] = pd.cut(self.df['PACK_SIZE'],
                                               bins=[0, 150, 200, 400],
                                               labels=['Small (<150g)', 'Medium (150-200g)', 'Large (>200g)'])

    def set_filters(self, **kwargs):
        self.filters.update(kwargs)
        self.apply_filters()

    def apply_filters(self):
        df = self.df.copy()

        date_range = self.filters.get("date_range")
        if date_range and len(date_range) == 2:
            start_date = pd.to_datetime(date_range[0])
            end_date = pd.to_datetime(date_range[1])
            df = df[
                (df['DATE'] >= start_date) &
                (df['DATE'] <= end_date)
            ]

        for column in ["STORE_NBR", 'BRAND', 'LIFESTAGE', 'PREMIUM_CUSTOMER']:
            values = self.filters.get(column)
            if values and len(values) > 0:
                df = df[df[column].isin(values)]

        self.filtered_df = df

    def unique_values(self, column):
        return sorted(self.df[column].dropna().unique())

    def compute_kpis(self):
        df = self.filtered_df
        total_revenue = df['TOT_SALES'].sum()
        total_transactions = df['TXN_ID'].nunique()
        total_customers = df['LYLTY_CARD_NBR'].nunique()
        total_units = df['PROD_QTY'].sum()
        total_stores = df['STORE_NBR'].nunique()
        total_products = df['PROD_NBR'].nunique()
        total_brands = df['BRAND'].nunique()
        avg_transaction_value = total_revenue / \
            total_transactions if total_transactions > 0 else 0
        avg_items_per_transaction = total_units / \
            total_transactions if total_transactions > 0 else 0
        avg_revenue_per_customer = df.groupby('LYLTY_CARD_NBR')[
            'TOT_SALES'].sum().mean()
        avg_revenue_per_store = total_revenue / total_stores if total_stores > 0 else 0
        avg_price = df['PRICE_PER_UNIT'].mean()
        daily_avg = df.groupby('DATE')['TOT_SALES'].sum().mean()

        # Calculate growth metrics
        monthly_data = df.groupby('YEAR_MONTH')['TOT_SALES'].sum()
        if len(monthly_data) > 1:
            mom_growth = (
                (monthly_data.iloc[-1] - monthly_data.iloc[-2]) / monthly_data.iloc[-2] * 100)
        else:
            mom_growth = 0

        best_month = monthly_data.idxmax() if len(monthly_data) > 0 else "N/A"
        gross_profit = total_revenue * 0.30
        profit_margin = 30.0

        avg_frequency = df.groupby('LYLTY_CARD_NBR')['TXN_ID'].nunique().mean()

        turnover = total_units / total_stores if total_stores > 0 else 0

        return {
            'total_revenue': total_revenue,
            'total_transactions': total_transactions,
            'total_customers': total_customers,
            'total_units': total_units,
            'total_stores': total_stores,
            'total_products': total_products,
            'total_brands': total_brands,
            'avg_transaction_value': avg_transaction_value,
            'avg_items_per_transaction': avg_items_per_transaction,
            'avg_revenue_per_customer': avg_revenue_per_customer,
            'avg_revenue_per_store': avg_revenue_per_store,
            'avg_price': avg_price,
            'daily_avg': daily_avg,
            'monthly_data': monthly_data,
            'mom_growth': mom_growth,
            'best_month': best_month,
            'gross_profit': gross_profit,
            'profit_margin': profit_margin,
            'avg_frequency': avg_frequency,
            'turnover': turnover
        }


def get_title_style():
    theme = st.get_option("theme.base") or "light"

    return {
        'font': {
            'size': 18,
            'color': 'white' if theme != "dark" else "#2d3748"
        }
    }


def apply_chart_style(fig, title=None):
    title_style = get_title_style()

    fig.update_layout(
        title={
            'text': title,
            'font': title_style['font'],
            'x': 0.5,
            'xanchor': 'center'
        } if title else None,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font={'family': 'Arial, sans-serif'},
        hovermode='closest',
        showlegend=True
    )

    fig.update_xaxes(showgrid=True, gridwidth=1,
                     gridcolor='rgba(128,128,128,0.2)')
    fig.update_yaxes(showgrid=True, gridwidth=1,
                     gridcolor='rgba(128,128,128,0.2)')

    return fig


class Chart(Data):
    def __init__(self, csv_file: str, theme: str = "plotly"):
        super().__init__(csv_file)
        self.theme = theme

    def create_revenue_trend_chart(self):
        monthly_revenue = self.filtered_df.groupby(
            'YEAR_MONTH')['TOT_SALES'].sum().reset_index()
        monthly_revenue.columns = ['Month', 'Revenue']

        fig = px.line(monthly_revenue, x='Month', y='Revenue',
                      markers=True)
        fig.update_traces(line_color=PRIMARY_COLOR,
                          line_width=3, marker=dict(size=8))

        fig = apply_chart_style(fig, 'Monthly Revenue Trend')
        fig.update_layout(
            xaxis_title='Month',
            yaxis_title='Revenue ($)',
            height=400
        )
        return fig

    def create_revenue_vs_transactions_chart(self):
        """Create dual-axis chart for revenue and transactions"""
        monthly_stats = self.filtered_df.groupby('YEAR_MONTH').agg({
            'TOT_SALES': 'sum',
            'TXN_ID': 'nunique'
        }).reset_index()
        monthly_stats.columns = ['Month', 'Revenue', 'Transactions']

        fig = make_subplots(specs=[[{"secondary_y": True}]])

        fig.add_trace(
            go.Bar(x=monthly_stats['Month'], y=monthly_stats['Revenue'],
                   name='Revenue', marker_color=PRIMARY_COLOR),
            secondary_y=False
        )
        fig.add_trace(
            go.Scatter(x=monthly_stats['Month'], y=monthly_stats['Transactions'],
                       name='Transactions', mode='lines+markers',
                       line=dict(color=SECONDARY_COLOR, width=3),
                       marker=dict(size=8)),
            secondary_y=True
        )

        fig.update_xaxes(title_text="Month")
        fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
        fig.update_yaxes(title_text="Transactions", secondary_y=True)

        fig = apply_chart_style(fig, 'Revenue and Transaction Trends')
        fig.update_layout(height=400)
        return fig

    def create_customer_segment_pie_chart(self):
        segment_revenue = self.filtered_df.groupby(
            'LIFESTAGE')['TOT_SALES'].sum().reset_index()
        segment_revenue = segment_revenue.sort_values(
            'TOT_SALES', ascending=False)

        fig = px.pie(segment_revenue, values='TOT_SALES', names='LIFESTAGE',
                     color_discrete_sequence=COLOR_PALETTE)
        fig.update_traces(textposition='inside', textinfo='percent+label')

        fig = apply_chart_style(fig, 'Revenue by Life Stage')
        fig.update_layout(height=400)
        return fig

    def create_premium_customer_chart(self):
        premium_segment = self.filtered_df.groupby(['PREMIUM_CUSTOMER', 'LIFESTAGE'])[
            'TOT_SALES'].sum().reset_index()

        fig = px.bar(premium_segment, x='PREMIUM_CUSTOMER', y='TOT_SALES',
                     color='LIFESTAGE',
                     barmode='stack',
                     color_discrete_sequence=COLOR_PALETTE)

        fig = apply_chart_style(fig, 'Revenue by Customer Type & Life Stage')
        fig.update_layout(
            xaxis_title='Customer Type',
            yaxis_title='Revenue ($)',
            height=400
        )
        return fig

    def create_daily_sales_pattern_chart(self):
        dow_sales = self.filtered_df.groupby(
            'DAY_OF_WEEK')['TOT_SALES'].mean().reset_index()
        dow_order = ['Monday', 'Tuesday', 'Wednesday',
                     'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_sales['DAY_OF_WEEK'] = pd.Categorical(
            dow_sales['DAY_OF_WEEK'], categories=dow_order, ordered=True)
        dow_sales = dow_sales.sort_values('DAY_OF_WEEK')

        fig = px.bar(dow_sales, x='DAY_OF_WEEK', y='TOT_SALES',
                     color='TOT_SALES',
                     color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Average Revenue by Day of Week')
        fig.update_layout(
            xaxis_title='Day of Week',
            yaxis_title='Average Revenue ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_monthly_performance_chart(self):
        mom_data = self.filtered_df.groupby(
            'YEAR_MONTH')['TOT_SALES'].sum().reset_index()
        mom_data.columns = ['Month', 'Revenue']

        fig = px.bar(mom_data, x='Month', y='Revenue',
                     color='Revenue',
                     color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Monthly Revenue Performance')
        fig.update_layout(
            xaxis_title='Month',
            yaxis_title='Revenue ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_transaction_distribution_chart(self):
        fig = px.histogram(self.filtered_df, x='TOT_SALES', nbins=50,
                           color_discrete_sequence=[PRIMARY_COLOR])

        fig = apply_chart_style(fig, 'Distribution of Transaction Values')
        fig.update_layout(
            xaxis_title='Transaction Value ($)',
            yaxis_title='Frequency',
            showlegend=False,
            height=400
        )
        return fig

    def create_cumulative_revenue_chart(self):
        daily_revenue = self.filtered_df.groupby(
            'DATE')['TOT_SALES'].sum().reset_index()
        daily_revenue['Cumulative'] = daily_revenue['TOT_SALES'].cumsum()

        fig = px.area(daily_revenue, x='DATE', y='Cumulative',
                      color_discrete_sequence=[SECONDARY_COLOR])

        fig = apply_chart_style(fig, 'Cumulative Revenue Growth')
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Cumulative Revenue ($)',
            height=400
        )
        return fig

    def create_top_products_revenue_chart(self):
        top_products = self.filtered_df.groupby(
            'PROD_NAME')['TOT_SALES'].sum().nlargest(15).reset_index()
        top_products = top_products.sort_values('TOT_SALES')

        fig = px.bar(top_products, x='TOT_SALES', y='PROD_NAME',
                     orientation='h',
                     color='TOT_SALES',
                     color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Top 15 Products by Revenue')
        fig.update_layout(
            xaxis_title='Revenue ($)',
            yaxis_title='Product',
            showlegend=False,
            height=500
        )
        return fig

    def create_top_products_units_chart(self):
        top_units = self.filtered_df.groupby('PROD_NAME')[
            'PROD_QTY'].sum().nlargest(10).reset_index()
        top_units = top_units.sort_values('PROD_QTY')

        fig = px.bar(top_units, x='PROD_QTY', y='PROD_NAME',
                     orientation='h',
                     color='PROD_QTY',
                     color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Top 10 Products by Units')
        fig.update_layout(
            xaxis_title='Units Sold',
            yaxis_title='Product',
            showlegend=False,
            height=500
        )
        return fig

    def create_brand_market_share_chart(self):
        brand_revenue = self.filtered_df.groupby(
            'BRAND')['TOT_SALES'].sum().reset_index()
        brand_revenue = brand_revenue.sort_values('TOT_SALES', ascending=False)

        fig = px.treemap(brand_revenue, path=['BRAND'], values='TOT_SALES',
                         color='TOT_SALES',
                         color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Brand Market Share by Revenue')
        fig.update_layout(height=500)
        return fig

    def create_brand_performance_matrix_chart(self):
        brand_perf = self.filtered_df.groupby('BRAND').agg({
            'TOT_SALES': 'sum',
            'PROD_QTY': 'sum',
            'PROD_NBR': 'nunique'
        }).reset_index()

        fig = px.scatter(brand_perf, x='PROD_QTY', y='TOT_SALES',
                         size='PROD_NBR', color='BRAND',
                         hover_data=['BRAND'],
                         color_discrete_sequence=COLOR_PALETTE)

        fig = apply_chart_style(fig, 'Brand Performance (Revenue vs Units)')
        fig.update_layout(
            xaxis_title='Units Sold',
            yaxis_title='Revenue ($)',
            height=500
        )
        return fig

    def create_pack_size_revenue_chart(self):
        pack_revenue = self.filtered_df.groupby('PACK_SIZE_CATEGORY', observed=False)[
            'TOT_SALES'].sum().reset_index()

        fig = px.pie(pack_revenue, values='TOT_SALES', names='PACK_SIZE_CATEGORY',
                     color_discrete_sequence=COLOR_PALETTE)
        fig.update_traces(textposition='inside', textinfo='percent+label')

        fig = apply_chart_style(fig, 'Revenue Distribution by Pack Size')
        fig.update_layout(height=400)
        return fig

    def create_price_by_brand_chart(self):
        top_brands_list = self.filtered_df['BRAND'].value_counts().head(
            10).index
        brand_price_df = self.filtered_df[self.filtered_df['BRAND'].isin(
            top_brands_list)]

        fig = px.box(brand_price_df, x='BRAND', y='PRICE_PER_UNIT',
                     color='BRAND',
                     color_discrete_sequence=COLOR_PALETTE)

        fig = apply_chart_style(fig, 'Price Distribution by Brand')
        fig.update_layout(
            xaxis_title='Brand',
            yaxis_title='Price per Unit ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_store_metrics(self):
        store_metrics = self.filtered_df.groupby('STORE_NBR').agg({
            'TOT_SALES': 'sum',
            'TXN_ID': 'nunique',
            'PROD_QTY': 'sum'
        }).reset_index()
        store_metrics.columns = ['Store', 'Revenue', 'Transactions', 'Units']
        store_metrics['ATV'] = store_metrics['Revenue'] / \
            store_metrics['Transactions']

        return store_metrics

    def create_top_stores_chart(self):
        top_stores = self.create_store_metrics().nlargest(20, 'Revenue')

        fig = px.bar(top_stores, x='Store', y='Revenue',
                     color='Revenue',
                     color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

        fig = apply_chart_style(fig, 'Top 20 Performing Stores')
        fig.update_layout(
            xaxis_title='Store Number',
            yaxis_title='Revenue ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_bottom_stores_chart(self):
        bottom_stores = self.create_store_metrics().nsmallest(20, 'Revenue')

        fig = px.bar(bottom_stores, x='Store', y='Revenue',
                     color='Revenue',
                     color_continuous_scale=[[0, '#DC2626'], [1, '#EF4444']])

        fig = apply_chart_style(fig, 'Bottom 20 Performing Stores')
        fig.update_layout(
            xaxis_title='Store Number',
            yaxis_title='Revenue ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_store_distribution_chart(self):
        fig = px.histogram(self.create_store_metrics(), x='Revenue', nbins=30,
                           color_discrete_sequence=[PRIMARY_COLOR])

        fig = apply_chart_style(fig, 'Distribution of Store Revenue')
        fig.update_layout(
            xaxis_title='Revenue ($)',
            yaxis_title='Number of Stores',
            showlegend=False,
            height=400
        )
        return fig

    def create_store_boxplot_chart(self):
        fig = px.box(self.create_store_metrics(), y='Revenue',
                     color_discrete_sequence=[SECONDARY_COLOR])

        fig = apply_chart_style(fig, 'Store Revenue Distribution')
        fig.update_layout(
            yaxis_title='Revenue ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_store_performance_table(self):
        store_metrics_sorted = self.create_store_metrics(
        ).sort_values('Revenue', ascending=False)
        store_metrics_sorted['Rank'] = range(1, len(store_metrics_sorted) + 1)
        store_metrics_sorted = store_metrics_sorted[[
            'Rank', 'Store', 'Revenue', 'Transactions', 'Units', 'ATV']]

        formatted_df = store_metrics_sorted.copy()
        formatted_df['Revenue'] = formatted_df['Revenue'].apply(
            lambda x: f"${x:,.2f}")
        formatted_df['ATV'] = formatted_df['ATV'].apply(lambda x: f"${x:.2f}")

        return formatted_df

    def create_segment_revenue_chart(self):
        segment_revenue = self.filtered_df.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER'])[
            'TOT_SALES'].sum().reset_index()

        # Define custom colors for premium types
        premium_colors = {
            'Premium': '#FFD700',
            'Mainstream': PRIMARY_COLOR,
            'Budget': SECONDARY_COLOR
        }

        fig = px.bar(segment_revenue, x='LIFESTAGE', y='TOT_SALES',
                     color='PREMIUM_CUSTOMER',
                     barmode='stack',
                     color_discrete_map=premium_colors)

        fig = apply_chart_style(fig, 'Revenue by Life Stage & Customer Type')
        fig.update_layout(
            xaxis_title='Life Stage',
            yaxis_title='Revenue ($)',
            height=400,
            xaxis_tickangle=-45
        )
        return fig

    def create_customer_distribution_chart(self):
        customer_dist = self.filtered_df.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER'])[
            'LYLTY_CARD_NBR'].nunique().reset_index()
        customer_dist.columns = ['LIFESTAGE', 'PREMIUM_CUSTOMER', 'Customers']

        premium_colors = {
            'Premium': '#FFD700',
            'Mainstream': PRIMARY_COLOR,
            'Budget': SECONDARY_COLOR
        }

        fig = px.bar(customer_dist, x='LIFESTAGE', y='Customers',
                     color='PREMIUM_CUSTOMER',
                     barmode='group',
                     color_discrete_map=premium_colors)

        fig = apply_chart_style(fig, 'Customer Count by Segment')
        fig.update_layout(
            xaxis_title='Life Stage',
            yaxis_title='Number of Customers',
            height=400,
            xaxis_tickangle=-45
        )
        return fig

    def create_atv_heatmap_chart(self):
        atv_segment = self.filtered_df.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER'])[
            'TOT_SALES'].mean().reset_index()
        atv_pivot = atv_segment.pivot(
            index='LIFESTAGE', columns='PREMIUM_CUSTOMER', values='TOT_SALES')

        fig = px.imshow(atv_pivot,
                        color_continuous_scale=[[0, PRIMARY_COLOR], [
                            0.5, '#FFFFFF'], [1, SECONDARY_COLOR]],
                        aspect='auto',
                        labels=dict(color="ATV ($)"))

        fig = apply_chart_style(fig, 'Average Transaction Value Heatmap')
        fig.update_layout(height=400)
        return fig

    def create_purchase_frequency_chart(self):
        customer_freq = self.filtered_df.groupby('LYLTY_CARD_NBR')[
            'TXN_ID'].nunique().reset_index()
        customer_freq.columns = ['Customer', 'Purchases']

        fig = px.histogram(customer_freq, x='Purchases', nbins=20,
                           color_discrete_sequence=[PRIMARY_COLOR])

        fig = apply_chart_style(fig, 'Distribution of Purchase Frequency')
        fig.update_layout(
            xaxis_title='Number of Purchases',
            yaxis_title='Number of Customers',
            showlegend=False,
            height=400
        )
        return fig

    def create_clv_boxplot_chart(self):
        clv_data = self.filtered_df.groupby(['PREMIUM_CUSTOMER', 'LYLTY_CARD_NBR'])[
            'TOT_SALES'].sum().reset_index()
        clv_data.columns = ['Segment', 'Customer', 'CLV']

        premium_colors = {
            'Premium': '#FFD700',
            'Mainstream': PRIMARY_COLOR,
            'Budget': SECONDARY_COLOR
        }

        fig = px.box(clv_data, x='Segment', y='CLV',
                     color='Segment',
                     color_discrete_map=premium_colors)

        fig = apply_chart_style(fig, 'Customer Lifetime Value Distribution')
        fig.update_layout(
            xaxis_title='Customer Segment',
            yaxis_title='Customer Lifetime Value ($)',
            showlegend=False,
            height=400
        )
        return fig

    def create_revenue_decomposition_chart(self):
        daily_revenue = self.filtered_df.groupby(
            'DATE')['TOT_SALES'].sum().reset_index()
        daily_revenue['Trend'] = daily_revenue['TOT_SALES'].rolling(
            window=7, center=True).mean()

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily_revenue['DATE'], y=daily_revenue['TOT_SALES'],
                                 mode='lines', name='Actual Revenue',
                                 line=dict(color='lightblue', width=1)))
        fig.add_trace(go.Scatter(x=daily_revenue['DATE'], y=daily_revenue['Trend'],
                                 mode='lines', name='Trend (7-day MA)',
                                 line=dict(color=PRIMARY_COLOR, width=3)))

        fig = apply_chart_style(fig, 'Revenue with Trend Line')
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Revenue ($)',
            height=400,
            hovermode='x unified'
        )
        return fig

    def create_correlation_matrix_chart(self):
        corr_data = self.filtered_df[['TOT_SALES', 'PROD_QTY',
                                      'PACK_SIZE', 'PRICE_PER_UNIT']].corr()

        fig = px.imshow(corr_data,
                        color_continuous_scale=[[0, '#DC2626'], [
                            0.5, '#FFFFFF'], [1, PRIMARY_COLOR]],
                        aspect='auto',
                        text_auto='.2f')

        fig = apply_chart_style(fig, 'Feature Correlation Heatmap')
        fig.update_layout(height=400)
        return fig

    def create_abc_analysis_chart(self):
        product_revenue = self.filtered_df.groupby(
            'PROD_NAME')['TOT_SALES'].sum().reset_index()
        product_revenue = product_revenue.sort_values(
            'TOT_SALES', ascending=False)
        product_revenue['Cumulative_Pct'] = (product_revenue['TOT_SALES'].cumsum() /
                                             product_revenue['TOT_SALES'].sum() * 100)
        product_revenue['Product_Pct'] = [
            i / len(product_revenue) * 100 for i in range(1, len(product_revenue) + 1)]

        fig = go.Figure()
        fig.add_trace(go.Bar(x=product_revenue['Product_Pct'],
                             y=product_revenue['TOT_SALES'],
                             name='Revenue',
                             marker_color=PRIMARY_COLOR))
        fig.add_trace(go.Scatter(x=product_revenue['Product_Pct'],
                                 y=product_revenue['Cumulative_Pct'],
                                 name='Cumulative %',
                                 yaxis='y2',
                                 line=dict(color=SECONDARY_COLOR, width=3)))

        # Add 80% line
        fig.add_hline(y=80, line_dash="dash", line_color="#10B981",
                      annotation_text="80% Rule", yref='y2')

        fig = apply_chart_style(fig, 'Product Revenue - ABC Analysis')
        fig.update_layout(
            xaxis_title='Products (Cumulative %)',
            yaxis_title='Revenue ($)',
            yaxis2=dict(title='Cumulative Revenue %', overlaying='y', side='right',
                        range=[0, 100]),
            height=500,
            hovermode='x unified'
        )
        return fig

    def create_rfm_scatter_chart(self):
        reference_date = self.filtered_df['DATE'].max()
        rfm = self.filtered_df.groupby('LYLTY_CARD_NBR').agg({
            'DATE': lambda x: (reference_date - x.max()).days,
            'TXN_ID': 'nunique',
            'TOT_SALES': 'sum'
        }).reset_index()
        rfm.columns = ['Customer', 'Recency', 'Frequency', 'Monetary']

        fig = px.scatter(rfm, x='Recency', y='Frequency',
                         size='Monetary', color='Monetary',
                         color_continuous_scale=[
                             [0, PRIMARY_COLOR], [1, SECONDARY_COLOR]],
                         hover_data=['Customer'])

        fig = apply_chart_style(fig, 'RFM Analysis (Recency vs Frequency)')
        fig.update_layout(
            xaxis_title='Recency (Days since last purchase)',
            yaxis_title='Frequency (Number of purchases)',
            height=400
        )
        return fig

    def create_product_pairs_chart(self):
        transaction_products = self.filtered_df.groupby(
            'TXN_ID')['PROD_NAME'].apply(list).reset_index()

        from itertools import combinations
        pairs = []
        for products in transaction_products['PROD_NAME']:
            if len(products) > 1:
                pairs.extend(list(combinations(sorted(products), 2)))

        if pairs:
            pair_df = pd.DataFrame(pairs, columns=['Product1', 'Product2'])
            pair_counts = pair_df.value_counts().head(10).reset_index()
            pair_counts.columns = ['Product1', 'Product2', 'Count']
            pair_counts['Pair'] = pair_counts['Product1'] + \
                ' + ' + pair_counts['Product2']

            fig = px.bar(pair_counts, x='Count', y='Pair',
                         orientation='h',
                         color='Count',
                         color_continuous_scale=[[0, PRIMARY_COLOR], [1, SECONDARY_COLOR]])

            fig = apply_chart_style(
                fig, 'Top 10 Product Pairs Bought Together')
            fig.update_layout(
                xaxis_title='Times Bought Together',
                yaxis_title='Product Pair',
                showlegend=False,
                height=400
            )
            return fig
        return None
