import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import numpy as np

# Page configuration with enhanced settings
st.set_page_config(
    page_title="District Crime Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/yourusername/district-crime-analytics',
        'Report a bug': "https://github.com/yourusername/district-crime-analytics/issues",
        'About': "# District Crime Analytics System\nPredicting crime trends for a safer tomorrow."
    }
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem !important;
        font-weight: 700 !important;
        color: #1f77b4 !important;
        text-align: center !important;
        margin-bottom: 1rem !important;
    }
    .sub-header {
        font-size: 1.5rem !important;
        font-weight: 400 !important;
        color: #2c3e50 !important;
        text-align: center !important;
        margin-bottom: 2rem !important;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border-radius: 15px !important;
        padding: 20px !important;
        color: white !important;
        text-align: center !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 10px 10px 0px 0px;
        gap: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #2c3e50 0%, #3498db 100%);
        color: white;
    }
    .sidebar .stRadio label {
        color: white !important;
        font-weight: 600;
    }
    .sidebar .stRadio div[role="radiogroup"] {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 10px;
    }
    .plot-container {
        background: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Load data functions with enhanced caching
@st.cache_data(show_spinner="🔄 Loading cleaned data...")
def load_cleaned_data():
    data_path = Path('data/processed/cleaned_crime_data_fixed.csv')
    df = pd.read_csv(data_path)
    df['state_ut_clean'] = df['state_ut'].str.upper().str.strip()
    return df

@st.cache_data(show_spinner="🔄 Loading national forecasts...")
def load_national_forecast():
    forecast_path = Path('forecasts/national_100_year_forecast.csv')
    return pd.read_csv(forecast_path) if forecast_path.exists() else None

@st.cache_data(show_spinner="🔄 Loading state forecasts...")
def load_state_forecast():
    forecast_path = Path('forecasts/state_100_year_forecast.csv')
    if forecast_path.exists():
        return pd.read_csv(forecast_path)
    return None

@st.cache_data(show_spinner="🔄 Loading state summary...")
def load_state_summary():
    summary_path = Path('forecasts/state_summary.csv')
    if summary_path.exists():
        summary = pd.read_csv(summary_path)
        if 'State_Clean' not in summary.columns:
            summary['State_Clean'] = summary['State'].str.upper().str.strip()
        return summary
    return None

@st.cache_data(show_spinner="🔄 Loading crime type forecasts...")
def load_crime_type_forecast():
    forecast_path = Path('forecasts/crime_type_100_year_forecast.csv')
    return pd.read_csv(forecast_path) if forecast_path.exists() else None

@st.cache_data(show_spinner="🔄 Loading advanced forecasts...")
def load_advanced_forecast():
    forecast_path = Path('forecasts/advanced_forecast_with_ci.csv')
    return pd.read_csv(forecast_path) if forecast_path.exists() else None

def main():
    # Enhanced header with custom styling
    st.markdown('<h1 class="main-header">📊 District Crime Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<h2 class="sub-header">Predicting Crime Trends for 100 Years (2014-2113)</h2>', unsafe_allow_html=True)
    
    # Load data with progress indicators
    with st.spinner("🔄 Loading data..."):
        df = load_cleaned_data()
        national_forecast = load_national_forecast()
        state_forecast = load_state_forecast()
        state_summary = load_state_summary()
        crime_type_forecast = load_crime_type_forecast()
        advanced_forecast = load_advanced_forecast()
    
    # Enhanced sidebar with better styling
    with st.sidebar:
        st.markdown("## 🔍 Navigation")
        st.markdown("---")
        page = st.radio(
            "Select Page", 
            ["Overview", "National Forecast", "State Forecast", "Crime Type Forecast", "Advanced Analysis"],
            index=0
        )
        
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        if df is not None:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("States/UTs", df['state_ut_clean'].nunique())
            with col2:
                st.metric("Districts", df['district'].nunique())
        
        st.markdown("---")
        st.markdown("#### 📅 Data Range")
        if df is not None:
            st.info(f"Years: {int(df['year'].min())} - {int(df['year'].max())}")
        
        st.markdown("---")
        st.markdown("#### 🚀 Features")
        st.success("• 100-Year Predictions\n• State-wise Analysis\n• Crime Type Forecasts\n• Confidence Intervals")

    # Page routing
    if page == "Overview":
        show_overview(df)
    elif page == "National Forecast":
        show_national_forecast(df, national_forecast)
    elif page == "State Forecast":
        show_state_forecast(df, state_forecast, state_summary)
    elif page == "Crime Type Forecast":
        show_crime_type_forecast(df, crime_type_forecast)
    elif page == "Advanced Analysis":
        show_advanced_analysis(df, advanced_forecast)

def show_overview(df):
    st.markdown("## 📈 Overview Dashboard")
    
    # Enhanced metrics cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_crimes = df['total_ipc_crimes'].sum()
        st.metric("Total Crimes", f"{total_crimes:,.0f}", help="Total crimes from 2001-2013")
    
    with col2:
        avg_crimes = df['total_ipc_crimes'].mean()
        st.metric("Avg per Record", f"{avg_crimes:,.0f}", help="Average crimes per district-year record")
    
    with col3:
        states_count = df['state_ut_clean'].nunique()
        st.metric("States/UTs", states_count, help="Number of states and union territories")
    
    with col4:
        districts_count = df['district'].nunique()
        st.metric("Districts", districts_count, help="Number of districts covered")
    
    # Yearly trends with enhanced styling
    st.markdown("### 📅 Historical Crime Trends (2001-2013)")
    yearly_totals = df.groupby('year')['total_ipc_crimes'].sum().reset_index()
    
    fig = px.line(yearly_totals, x='year', y='total_ipc_crimes', 
                 title='Total IPC Crimes by Year', markers=True,
                 color_discrete_sequence=['#1f77b4'])
    fig.update_layout(template="plotly_white", height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Top states with enhanced styling
    st.markdown("### 🏆 Top 10 States/UTs by Total Crimes")
    state_totals = df.groupby('state_ut_clean')['total_ipc_crimes'].sum().sort_values(ascending=False).head(10)
    
    fig = px.bar(x=state_totals.values, y=state_totals.index, orientation='h',
                title='', labels={'x': 'Total Crimes', 'y': 'State/UT'},
                color=state_totals.values, color_continuous_scale='Viridis')
    fig.update_layout(template="plotly_white", height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Crime type distribution with enhanced styling
    st.markdown("### 🔍 Crime Type Distribution")
    crime_cols = [col for col in df.columns if col not in ['state_ut', 'district', 'year', 'total_ipc_crimes', 'state_ut_clean']]
    crime_totals = df[crime_cols].sum().sort_values(ascending=False).head(10)
    
    fig = px.pie(values=crime_totals.values, names=crime_totals.index,
                title='', color_discrete_sequence=px.colors.sequential.Viridis)
    fig.update_layout(template="plotly_white", height=400)
    st.plotly_chart(fig, use_container_width=True)

def show_national_forecast(df, forecast):
    st.markdown("## 🌍 National Level 100-Year Forecast")
    
    if forecast is None:
        st.error("❌ National forecast data not available. Please run the forecasting scripts first.")
        return
    
    historical = df.groupby('year')['total_ipc_crimes'].sum().reset_index()
    
    fig = go.Figure()
    
    # Historical data
    fig.add_trace(go.Scatter(
        x=historical['year'], y=historical['total_ipc_crimes'],
        name='Historical Data', mode='lines+markers', 
        line=dict(width=4, color='#1f77b4'), marker=dict(size=8),
        hovertemplate='<b>Year</b>: %{x}<br><b>Crimes</b>: %{y:,}<extra></extra>'
    ))
    
    # Forecast data for each model
    models = forecast.columns[1:]
    colors = ['#ff7f0e', '#2ca02c', '#d62728']
    line_styles = ['dash', 'dot', 'dashdot']
    
    for i, model in enumerate(models):
        model_data = forecast[forecast['year'] >= 2014]
        fig.add_trace(go.Scatter(
            x=model_data['year'], y=model_data[model],
            name=f'{model}', mode='lines',
            line=dict(dash=line_styles[i], color=colors[i], width=3),
            hovertemplate='<b>Year</b>: %{x}<br><b>Predicted</b>: %{y:,}<extra></extra>'
        ))
    
    fig.update_layout(
        title='📈 100-Year National Crime Forecast',
        xaxis_title='Year',
        yaxis_title='Total IPC Crimes',
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=500,
        template="plotly_white",
        font=dict(size=12)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Key predictions table
    st.markdown("### 🔮 Key Predictions")
    milestone_years = [2025, 2050, 2100, 2113]
    prediction_data = []
    
    for year in milestone_years:
        if year in forecast['year'].values:
            row = forecast[forecast['year'] == year].iloc[0]
            prediction_data.append({
                'Year': year,
                'Linear Trend': int(row['Linear Trend']),
                'Quadratic Trend': int(row['Quadratic Trend']),
                'Cubic Trend': int(row['Cubic Trend'])
            })
    
    prediction_df = pd.DataFrame(prediction_data)
    display_df = prediction_df.copy()
    for col in ['Linear Trend', 'Quadratic Trend', 'Cubic Trend']:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,}")
    
    st.dataframe(display_df, use_container_width=True, height=200)

def show_state_forecast(df, forecast, summary):
    st.markdown("## 🏛️ State Level 100-Year Forecast")
    
    if forecast is None or summary is None:
        st.error("❌ State forecast data not available. Please run the state forecasting script first.")
        return
    
    df['state_ut_clean'] = df['state_ut'].str.upper().str.strip()
    all_states_clean = [col for col in forecast.columns if col != 'year']
    
    st.success(f"📊 Showing forecasts for {len(all_states_clean)} states/UTs")
    
    # Create mapping for display
    state_name_mapping = {}
    for state_clean in all_states_clean:
        matching_rows = summary[summary['State_Clean'] == state_clean]
        if len(matching_rows) > 0:
            state_name_mapping[state_clean] = matching_rows['State'].iloc[0]
        else:
            state_name_mapping[state_clean] = ' '.join([word.capitalize() for word in state_clean.split()])
    
    display_names = sorted([state_name_mapping[state] for state in all_states_clean])
    display_to_clean = {display: clean for clean, display in state_name_mapping.items()}
    
    # Enhanced tabs
    tab1, tab2, tab3 = st.tabs(["📊 Individual Forecast", "📈 Compare States", "📋 All States Summary"])
    
    with tab1:
        st.markdown("### Select State/UT for Detailed Forecast")
        selected_display = st.selectbox("Choose a state/UT:", display_names)
        selected_state_clean = display_to_clean[selected_display]
        
        fig = go.Figure()
        
        # Historical data
        state_historical = df[df['state_ut_clean'] == selected_state_clean]
        if not state_historical.empty:
            yearly_data = state_historical.groupby('year')['total_ipc_crimes'].sum().reset_index()
            fig.add_trace(go.Scatter(
                x=yearly_data['year'], y=yearly_data['total_ipc_crimes'],
                name='Historical Data', mode='lines+markers', 
                line=dict(width=4, color='#1f77b4'), marker=dict(size=8),
                hovertemplate='<b>Year</b>: %{x}<br><b>Crimes</b>: %{y:,}<extra></extra>'
            ))
        
        # Forecast data
        fig.add_trace(go.Scatter(
            x=forecast['year'], y=forecast[selected_state_clean],
            name='100-Year Forecast', mode='lines', 
            line=dict(dash='dash', width=3, color='#ff7f0e'),
            hovertemplate='<b>Year</b>: %{x}<br><b>Predicted</b>: %{y:,}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f'Crime Forecast for {selected_display}',
            xaxis_title='Year',
            yaxis_title='Total Crimes',
            hovermode='x unified',
            height=500,
            template="plotly_white"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Predictions
        st.markdown("### 📅 Predictions")
        current = summary[summary['State_Clean'] == selected_state_clean]['Current (2013)'].iloc[0]
        
        cols = st.columns(5)
        key_years = [2025, 2050, 2075, 2100, 2113]
        
        for i, year in enumerate(key_years):
            prediction = forecast[forecast['year'] == year][selected_state_clean].values[0]
            growth = ((prediction - current) / current) * 100 if current > 0 else 0
            cols[i].metric(f"Year {year}", f"{prediction:,.0f}", f"{growth:+.1f}%")
    
    with tab2:
        st.markdown("### 📈 Compare Multiple States")
        selected_displays = st.multiselect(
            "Select states to compare:",
            display_names,
            default=display_names[:4] if len(display_names) >= 4 else display_names,
            max_selections=8
        )
        
        if selected_displays:
            fig_compare = go.Figure()
            for display_name in selected_displays:
                state_clean = display_to_clean[display_name]
                fig_compare.add_trace(go.Scatter(
                    x=forecast['year'], y=forecast[state_clean],
                    name=display_name, mode='lines', line=dict(width=3),
                    hovertemplate=f'<b>{display_name}</b><br>Year: %{{x}}<br>Predicted: %{{y:,}}<extra></extra>'
                ))
            
            fig_compare.update_layout(
                title='State Comparison',
                xaxis_title='Year',
                yaxis_title='Total Crimes',
                hovermode='x unified',
                height=500,
                template="plotly_white"
            )
            st.plotly_chart(fig_compare, use_container_width=True)
    
    with tab3:
        st.markdown("### 📋 All States Summary")
        st.dataframe(summary, use_container_width=True, height=400)

def show_crime_type_forecast(df, forecast):
    st.markdown("## 🔪 Crime Type Specific Forecast")
    
    if forecast is None:
        st.error("❌ Crime type forecast data not available.")
        return
    
    crime_types = [col.replace('_forecast', '') for col in forecast.columns if '_forecast' in col]
    selected_crime = st.selectbox("Select Crime Type:", crime_types)
    forecast_col = f"{selected_crime}_forecast"
    
    if forecast_col in forecast.columns:
        crime_historical = df.groupby('year')[selected_crime].sum().reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=crime_historical['year'], y=crime_historical[selected_crime],
            name='Historical Data', mode='lines+markers', 
            line=dict(width=4, color='#1f77b4'), marker=dict(size=8),
            hovertemplate='<b>Year</b>: %{x}<br><b>Cases</b>: %{y:,}<extra></extra>'
        ))
        fig.add_trace(go.Scatter(
            x=forecast['year'], y=forecast[forecast_col],
            name='100-Year Forecast', mode='lines', 
            line=dict(dash='dash', width=3, color='#ff7f0e'),
            hovertemplate='<b>Year</b>: %{x}<br><b>Predicted</b>: %{y:,}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f'{selected_crime.replace("_", " ").title()} Forecast',
            xaxis_title='Year',
            yaxis_title='Number of Cases',
            hovermode='x unified',
            height=500,
            template="plotly_white"
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_advanced_analysis(df, advanced_forecast):
    st.markdown("## 📊 Advanced Analysis with Confidence Intervals")
    
    if advanced_forecast is None:
        st.error("❌ Advanced forecast data not available.")
        return
    
    historical = df.groupby('year')['total_ipc_crimes'].sum().reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=historical['year'], y=historical['total_ipc_crimes'],
        name='Historical Data', mode='lines+markers', 
        line=dict(width=4, color='#1f77b4'), marker=dict(size=8),
        hovertemplate='<b>Year</b>: %{x}<br><b>Crimes</b>: %{y:,}<extra></extra>'
    ))
    fig.add_trace(go.Scatter(
        x=advanced_forecast['year'], y=advanced_forecast['mean_forecast'],
        name='Mean Forecast', mode='lines', line=dict(width=3, color='#ff7f0e'),
        hovertemplate='<b>Year</b>: %{x}<br><b>Mean</b>: %{y:,}<extra></extra>'
    ))
    fig.add_trace(go.Scatter(
        x=advanced_forecast['year'], y=advanced_forecast['upper_ci'],
        name='Upper 95% CI', mode='lines', line=dict(width=0), showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=advanced_forecast['year'], y=advanced_forecast['lower_ci'],
        name='Lower 95% CI', mode='lines', line=dict(width=0),
        fillcolor='rgba(255, 126, 0, 0.2)', fill='tonexty', showlegend=False
    ))
    
    fig.update_layout(
        title='100-Year Forecast with 95% Confidence Interval',
        xaxis_title='Year',
        yaxis_title='Total IPC Crimes',
        hovermode='x unified',
        height=500,
        template="plotly_white"
    )
    
    st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()