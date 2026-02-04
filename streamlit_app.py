"""
Silicon Commodity Prediction Dashboard - Streamlit App
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="Silicon Commodity Predictor",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e1e1e;
        padding: 10px;
        border-radius: 5px;
        border-left: 3px solid #00ff41;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================================
# GARCH MODEL
# ============================================================================

class CustomGARCH:
    """Custom GARCH(1,1) for volatility modeling"""
    
    def __init__(self):
        self.omega = None
        self.alpha = None
        self.beta = None
        self.volatility = None
    
    def fit(self, returns, max_iter=100):
        """Fit GARCH(1,1) model"""
        self.omega = 0.01
        self.alpha = 0.1
        self.beta = 0.85
        
        n = len(returns)
        self.volatility = np.zeros(n)
        self.volatility[0] = np.std(returns)
        
        for iteration in range(max_iter):
            for t in range(1, n):
                self.volatility[t] = np.sqrt(
                    self.omega +
                    self.alpha * (returns.iloc[t-1]**2) +
                    self.beta * (self.volatility[t-1]**2)
                )
            
            var_t = self.volatility[1:]**2
            var_t_1 = self.volatility[:-1]**2
            eps_t_1 = returns.iloc[:-1].values**2
            
            self.omega = max(0.001, np.mean(var_t) * 0.05)
            self.alpha = min(0.3, np.corrcoef(eps_t_1, var_t)[0,1] * 0.2) if len(eps_t_1) > 1 else 0.1
            self.beta = min(0.95, 1 - self.alpha - self.omega)
        
        return self
    
    def get_volatility(self):
        return self.volatility


# ============================================================================
# PREDICTION MODEL
# ============================================================================

class SiliconCommodityPredictor:
    """Complete prediction system"""
    
    def __init__(self, days=500, seed=42):
        self.days = days
        self.seed = seed
        self.df = None
        self.returns = None
        self.garch = None
    
    def generate_synthetic_data(self):
        """Generate realistic silicon OHLC data"""
        np.random.seed(self.seed)
        
        base_price = 200
        dates = pd.date_range(end=datetime.now(), periods=self.days, freq='D')
        
        trend = np.linspace(0, 30, self.days)
        seasonal = 10 * np.sin(np.linspace(0, 4*np.pi, self.days))
        
        volatility = np.zeros(self.days)
        volatility[0] = 0.02
        for i in range(1, self.days):
            volatility[i] = 0.01 + 0.1 * (volatility[i-1] - 0.01) + 0.05 * np.random.randn()**2
        
        close_prices = np.zeros(self.days)
        close_prices[0] = base_price
        
        for i in range(1, self.days):
            shock = np.random.randn() * volatility[i]
            close_prices[i] = close_prices[i-1] * (1 + shock)
        
        close_prices = close_prices + trend + seasonal
        
        data = []
        for i in range(self.days):
            close = close_prices[i]
            daily_range = abs(np.random.randn() * volatility[i] * close * 0.5)
            
            open_price = close + np.random.uniform(-daily_range/2, daily_range/2)
            high = max(open_price, close) + abs(np.random.uniform(0, daily_range/2))
            low = min(open_price, close) - abs(np.random.uniform(0, daily_range/2))
            
            data.append({
                'Date': dates[i],
                'Open': open_price,
                'High': high,
                'Low': low,
                'Close': close
            })
        
        self.df = pd.DataFrame(data)
        self.df.set_index('Date', inplace=True)
        return self.df
    
    def calculate_returns(self):
        """Calculate log returns"""
        self.returns = np.log(self.df['Close'] / self.df['Close'].shift(1))
        self.returns = self.returns.dropna()
        return self.returns
    
    def fit_garch(self):
        """Fit GARCH model"""
        self.garch = CustomGARCH()
        self.garch.fit(self.returns)
        
        volatility = self.garch.get_volatility()
        self.df['Volatility'] = self.df['Close'].rolling(window=20).std() / self.df['Close']
        
        vol_series = pd.Series(volatility, index=self.returns.index)
        for idx, vol_val in vol_series.items():
            if idx in self.df.index and not np.isnan(vol_val) and not np.isinf(vol_val):
                self.df.loc[idx, 'Volatility'] = vol_val
        
        self.df['Volatility'] = self.df['Volatility'].ffill().bfill()
        return self.garch
    
    def classify_regime(self):
        """Classify volatility regimes"""
        vol_25 = self.df['Volatility'].quantile(0.25)
        vol_75 = self.df['Volatility'].quantile(0.75)
        
        conditions = [
            self.df['Volatility'] <= vol_25,
            (self.df['Volatility'] > vol_25) & (self.df['Volatility'] <= vol_75),
            self.df['Volatility'] > vol_75
        ]
        
        choices = ['🟢 Low', '🟡 Medium', '🔴 High']
        self.df['Regime'] = np.select(conditions, choices, default='🟡 Medium')
        return self.df['Regime']
    
    def calculate_rsi(self, period=14):
        """Calculate RSI"""
        delta = self.df['Close'].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        self.df['RSI'] = rsi
        return rsi
    
    def calculate_moving_averages(self):
        """Calculate MAs"""
        self.df['MA5'] = self.df['Close'].rolling(window=5).mean()
        self.df['MA13'] = self.df['Close'].rolling(window=13).mean()
        
        period = 9
        half_length = int(period / 2)
        sqrt_length = int(np.sqrt(period))
        
        wma_half = self.df['Close'].rolling(window=half_length).apply(
            lambda x: np.dot(x, np.arange(1, half_length + 1)) / np.arange(1, half_length + 1).sum(),
            raw=True
        )
        wma_full = self.df['Close'].rolling(window=period).apply(
            lambda x: np.dot(x, np.arange(1, period + 1)) / np.arange(1, period + 1).sum(),
            raw=True
        )
        
        raw_hma = 2 * wma_half - wma_full
        self.df['HMA'] = raw_hma.rolling(window=sqrt_length).apply(
            lambda x: np.dot(x, np.arange(1, sqrt_length + 1)) / np.arange(1, sqrt_length + 1).sum(),
            raw=True
        )
        
        return self.df[['MA5', 'MA13', 'HMA']]
    
    def generate_signals(self):
        """Generate trading signals"""
        bullish = (
            (self.df['MA5'] > self.df['MA13']) &
            (self.df['RSI'] > 50) &
            (self.df['Close'] > self.df['HMA']) &
            (self.df['Regime'] != '🔴 High')
        )
        
        bearish = (
            (self.df['MA5'] < self.df['MA13']) &
            (self.df['RSI'] < 50) &
            (self.df['Close'] < self.df['HMA']) &
            (self.df['Regime'] != '🔴 High')
        )
        
        self.df['Signal'] = 'Neutral'
        self.df.loc[bullish, 'Signal'] = 'Bullish'
        self.df.loc[bearish, 'Signal'] = 'Bearish'
        self.df.loc[self.df['Regime'] == '🔴 High', 'Signal'] = 'Suppressed'
        
        return self.df['Signal']
    
    def calculate_signal_strength(self):
        """Calculate signal strength"""
        rsi_score = abs(self.df['RSI'] - 50) / 50 * 100
        ma_distance = abs(self.df['MA5'] - self.df['MA13']) / self.df['MA13']
        ma_score = np.clip(ma_distance * 500, 0, 100)
        vol_score = (1 - (self.df['Volatility'] / self.df['Volatility'].max())) * 100
        
        self.df['Strength'] = 0.4 * rsi_score + 0.3 * ma_score + 0.3 * vol_score
        self.df.loc[self.df['Regime'] == '🔴 High', 'Strength'] = 0
        
        return self.df['Strength']
    
    def forecast_next_periods(self, n_periods=30):
        """Forecast future prices"""
        last_close = self.df['Close'].iloc[-1]
        last_vol = self.df['Volatility'].iloc[-1]
        
        forecasts = []
        current_price = last_close
        current_vol = last_vol
        
        for i in range(n_periods):
            shock = np.random.randn() * current_vol * current_price
            new_price = current_price + shock
            current_vol = 0.7 * current_vol + 0.3 * self.df['Volatility'].mean()
            
            forecasts.append({
                'Period': i + 1,
                'Forecast_Price': new_price,
                'Forecast_Volatility': current_vol,
                'Lower_Bound': new_price - 1.96 * current_vol * new_price,
                'Upper_Bound': new_price + 1.96 * current_vol * new_price
            })
            
            current_price = new_price
        
        return pd.DataFrame(forecasts)
    
    def run_full_analysis(self):
        """Execute complete analysis"""
        self.generate_synthetic_data()
        self.calculate_returns()
        self.fit_garch()
        self.classify_regime()
        self.calculate_rsi()
        self.calculate_moving_averages()
        self.generate_signals()
        self.calculate_signal_strength()
        return self.df


# ============================================================================
# STREAMLIT APP
# ============================================================================

def main():
    """Main Streamlit app"""
    
    # Title
    st.title("🔬 Silicon Commodity Time Series Prediction Dashboard")
    st.markdown("**GARCH + RSI + Moving Averages + Hull MA + Regime Classification**")
    
    # Sidebar
    st.sidebar.header("⚙️ Configuration")
    days = st.sidebar.slider("Historical Days", 200, 1000, 500, 50)
    forecast_days = st.sidebar.slider("Forecast Days", 10, 60, 30, 5)
    seed = st.sidebar.number_input("Random Seed", 1, 100, 42)
    
    # Initialize model button
    if st.sidebar.button("🔄 Regenerate Data") or 'model' not in st.session_state:
        with st.spinner("Running full analysis..."):
            model = SiliconCommodityPredictor(days=days, seed=seed)
            model.run_full_analysis()
            st.session_state.model = model
            st.session_state.forecast = model.forecast_next_periods(forecast_days)
        st.success("✅ Analysis complete!")
    
    model = st.session_state.model
    current = model.df.iloc[-1]
    
    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏠 Overview",
        "📊 Price Analysis",
        "🌊 Volatility",
        "🔮 Forecast",
        "📈 Signals"
    ])
    
    # TAB 1: Overview
    with tab1:
        st.header("Market Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Current Price",
                f"${current['Close']:.2f}",
                delta=f"{((current['Close'] / model.df['Close'].iloc[-2]) - 1) * 100:.2f}%"
            )
        
        with col2:
            regime_color = {
                '🟢 Low': 'normal',
                '🟡 Medium': 'normal',
                '🔴 High': 'inverse'
            }
            st.metric("Regime", current['Regime'])
        
        with col3:
            st.metric("Signal", current['Signal'])
        
        with col4:
            st.metric("Strength", f"{current['Strength']:.1f}/100")
        
        st.markdown("---")
        
        # Additional metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("RSI", f"{current['RSI']:.2f}")
        with col2:
            st.metric("Volatility", f"{current['Volatility']:.4f}")
        with col3:
            st.metric("GARCH ω", f"{model.garch.omega:.6f}")
        
        st.markdown("---")
        
        # Recent data
        st.subheader("📋 Recent Data (Last 10 Days)")
        recent_cols = ['Close', 'Volatility', 'RSI', 'Signal', 'Strength', 'Regime']
        st.dataframe(
            model.df[recent_cols].tail(10).style.format({
                'Close': '${:.2f}',
                'Volatility': '{:.4f}',
                'RSI': '{:.2f}',
                'Strength': '{:.1f}'
            }),
            use_container_width=True
        )
    
    # TAB 2: Price Analysis
    with tab2:
        st.header("Technical Analysis")
        
        fig, axes = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        fig.patch.set_facecolor('#0e1117')
        
        # Price chart
        ax1 = axes[0]
        ax1.plot(model.df.index, model.df['Close'], label='Close', color='white', linewidth=2)
        ax1.plot(model.df.index, model.df['MA5'], label='MA(5)', color='cyan', linewidth=1)
        ax1.plot(model.df.index, model.df['MA13'], label='MA(13)', color='orange', linewidth=1)
        ax1.plot(model.df.index, model.df['HMA'], label='Hull MA', color='magenta', linewidth=2, linestyle='--')
        ax1.set_ylabel('Price ($)', color='white', fontweight='bold')
        ax1.set_title('Silicon Price with Moving Averages', color='white', fontweight='bold')
        ax1.legend(facecolor='#1e1e1e', edgecolor='white')
        ax1.grid(True, alpha=0.3)
        ax1.set_facecolor('#1e1e1e')
        ax1.tick_params(colors='white')
        for spine in ax1.spines.values():
            spine.set_color('white')
        
        # RSI chart
        ax2 = axes[1]
        ax2.plot(model.df.index, model.df['RSI'], color='yellow', linewidth=2)
        ax2.axhline(y=70, color='red', linestyle='--', alpha=0.5)
        ax2.axhline(y=50, color='white', linestyle='--', alpha=0.5)
        ax2.axhline(y=30, color='green', linestyle='--', alpha=0.5)
        ax2.set_ylabel('RSI', color='white', fontweight='bold')
        ax2.set_xlabel('Date', color='white', fontweight='bold')
        ax2.set_title('Relative Strength Index', color='white', fontweight='bold')
        ax2.set_ylim(0, 100)
        ax2.grid(True, alpha=0.3)
        ax2.set_facecolor('#1e1e1e')
        ax2.tick_params(colors='white')
        for spine in ax2.spines.values():
            spine.set_color('white')
        
        plt.tight_layout()
        st.pyplot(fig)
    
    # TAB 3: Volatility
    with tab3:
        st.header("GARCH Volatility Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Current Volatility", f"{current['Volatility']:.4f}")
        with col2:
            st.metric("Average Volatility", f"{model.df['Volatility'].mean():.4f}")
        with col3:
            st.metric("Max Volatility", f"{model.df['Volatility'].max():.4f}")
        
        # GARCH parameters
        st.subheader("GARCH(1,1) Parameters")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("ω (omega)", f"{model.garch.omega:.6f}")
        with col2:
            st.metric("α (alpha)", f"{model.garch.alpha:.6f}")
        with col3:
            st.metric("β (beta)", f"{model.garch.beta:.6f}")
        
        # Volatility plot
        fig, ax = plt.subplots(figsize=(14, 5))
        fig.patch.set_facecolor('#0e1117')
        
        ax.fill_between(model.df.index, 0, model.df['Volatility'], color='lime', alpha=0.6)
        ax.plot(model.df.index, model.df['Volatility'], color='lime', linewidth=2)
        ax.set_ylabel('Volatility', color='white', fontweight='bold')
        ax.set_xlabel('Date', color='white', fontweight='bold')
        ax.set_title('GARCH(1,1) Conditional Volatility', color='white', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#1e1e1e')
        ax.tick_params(colors='white')
        for spine in ax.spines.values():
            spine.set_color('white')
        
        st.pyplot(fig)
        
        # Regime distribution
        st.subheader("Regime Distribution")
        regime_counts = model.df['Regime'].value_counts()
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(regime_counts)
        with col2:
            fig, ax = plt.subplots(figsize=(6, 4))
            fig.patch.set_facecolor('#0e1117')
            
            colors = ['#00ff41', '#ffff00', '#ff0040']
            ax.bar(regime_counts.index, regime_counts.values, color=colors, alpha=0.7)
            ax.set_ylabel('Days', color='white', fontweight='bold')
            ax.set_title('Regime Distribution', color='white', fontweight='bold')
            ax.set_facecolor('#1e1e1e')
            ax.tick_params(colors='white')
            for spine in ax.spines.values():
                spine.set_color('white')
            
            st.pyplot(fig)
    
    # TAB 4: Forecast
    with tab4:
        st.header("Price Forecast")
        
        forecast = st.session_state.forecast
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Expected Price (30d)", f"${forecast['Forecast_Price'].iloc[-1]:.2f}")
        with col2:
            st.metric(
                "Confidence Interval",
                f"[${forecast['Lower_Bound'].iloc[-1]:.2f}, ${forecast['Upper_Bound'].iloc[-1]:.2f}]"
            )
        
        # Forecast chart
        fig, ax = plt.subplots(figsize=(14, 6))
        fig.patch.set_facecolor('#0e1117')
        
        # Historical
        historical = model.df.tail(100)
        ax.plot(historical.index, historical['Close'], label='Historical', color='cyan', linewidth=2)
        
        # Forecast
        future_dates = pd.date_range(
            start=model.df.index[-1] + timedelta(days=1),
            periods=len(forecast),
            freq='D'
        )
        
        ax.plot(future_dates, forecast['Forecast_Price'], 
               label='Forecast', color='lime', linewidth=2, linestyle='--')
        ax.fill_between(future_dates, 
                       forecast['Lower_Bound'],
                       forecast['Upper_Bound'],
                       alpha=0.3, color='lime', label='95% CI')
        
        ax.set_ylabel('Price ($)', color='white', fontweight='bold')
        ax.set_xlabel('Date', color='white', fontweight='bold')
        ax.set_title('Silicon Price Forecast', color='white', fontweight='bold')
        ax.legend(facecolor='#1e1e1e', edgecolor='white')
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#1e1e1e')
        ax.tick_params(colors='white')
        for spine in ax.spines.values():
            spine.set_color('white')
        
        st.pyplot(fig)
        
        # Forecast table
        st.subheader("Forecast Table")
        st.dataframe(
            forecast.style.format({
                'Forecast_Price': '${:.2f}',
                'Forecast_Volatility': '{:.4f}',
                'Lower_Bound': '${:.2f}',
                'Upper_Bound': '${:.2f}'
            }),
            use_container_width=True
        )
    
    # TAB 5: Signals
    with tab5:
        st.header("Trading Signals")
        
        signal_counts = model.df['Signal'].value_counts()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Bullish", signal_counts.get('Bullish', 0))
        with col2:
            st.metric("Bearish", signal_counts.get('Bearish', 0))
        with col3:
            st.metric("Neutral", signal_counts.get('Neutral', 0))
        with col4:
            st.metric("Suppressed", signal_counts.get('Suppressed', 0))
        
        # Signal strength chart
        fig, ax = plt.subplots(figsize=(14, 5))
        fig.patch.set_facecolor('#0e1117')
        
        colors = model.df['Signal'].map({
            'Bullish': '#00ff41',
            'Bearish': '#ff0040',
            'Neutral': 'gray',
            'Suppressed': 'purple'
        })
        
        ax.bar(model.df.index, model.df['Strength'], color=colors, alpha=0.7)
        ax.set_ylabel('Strength Score', color='white', fontweight='bold')
        ax.set_xlabel('Date', color='white', fontweight='bold')
        ax.set_title('Signal Strength Score (0-100)', color='white', fontweight='bold')
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#1e1e1e')
        ax.tick_params(colors='white')
        for spine in ax.spines.values():
            spine.set_color('white')
        
        st.pyplot(fig)
        
        # Download data
        st.subheader("📥 Download Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = model.df.to_csv()
            st.download_button(
                "Download Full Dataset (CSV)",
                csv,
                "silicon_data.csv",
                "text/csv"
            )
        
        with col2:
            forecast_csv = forecast.to_csv(index=False)
            st.download_button(
                "Download Forecast (CSV)",
                forecast_csv,
                "silicon_forecast.csv",
                "text/csv"
            )


if __name__ == "__main__":
    main()
