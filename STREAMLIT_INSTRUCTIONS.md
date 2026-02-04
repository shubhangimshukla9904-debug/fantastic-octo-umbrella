# 🚀 How to Run the Streamlit Dashboard

## ⚠️ The Issue You Encountered

The original `silicon_commodity_predictor.py` has Streamlit code, but it's **not structured correctly** for Streamlit's execution model. Streamlit reruns the entire script on every interaction, which causes issues with the way the original code was structured.

## ✅ Solution: Use the Dedicated Streamlit App

I've created **`streamlit_app.py`** - a properly structured Streamlit dashboard.

---

## 📋 Installation & Setup

### Step 1: Install Dependencies

```bash
pip install numpy pandas matplotlib streamlit
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

### Step 2: Verify Streamlit Installation

```bash
streamlit --version
```

You should see something like: `Streamlit, version 1.x.x`

---

## 🎯 Running the Dashboard

### Method 1: Using streamlit_app.py (RECOMMENDED)

```bash
streamlit run streamlit_app.py
```

This will:
1. Start a local web server
2. Automatically open your browser at `http://localhost:8501`
3. Display the interactive dashboard

### Method 2: From Command Line with Options

```bash
# Run on a different port
streamlit run streamlit_app.py --server.port 8502

# Run without auto-opening browser
streamlit run streamlit_app.py --server.headless true

# Run with specific address
streamlit run streamlit_app.py --server.address 0.0.0.0
```

---

## 🎨 Dashboard Features

Once running, you'll see:

### 📊 **5 Interactive Tabs**:

1. **🏠 Overview**
   - Current price, regime, signal, strength
   - GARCH parameters
   - Recent 10-day data table
   - Real-time metrics

2. **📊 Price Analysis**
   - Candlestick-style price chart
   - Moving averages (MA5, MA13, Hull MA)
   - RSI indicator
   - All synchronized and interactive

3. **🌊 Volatility**
   - GARCH(1,1) volatility plot
   - Model parameters (ω, α, β)
   - Regime distribution (Low/Medium/High)
   - Volatility statistics

4. **🔮 Forecast**
   - 30-day price prediction
   - 95% confidence intervals
   - Visual forecast chart
   - Downloadable forecast table

5. **📈 Signals**
   - Trading signal counts
   - Signal strength bar chart
   - Color-coded by signal type
   - CSV download options

### ⚙️ **Sidebar Controls**:

- **Historical Days**: Slider (200-1000 days)
- **Forecast Days**: Slider (10-60 days)
- **Random Seed**: Number input (1-100)
- **🔄 Regenerate Data**: Button to create new synthetic data

---

## 🔧 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'streamlit'"

**Solution:**
```bash
pip install streamlit
# or
pip install --break-system-packages streamlit  # if on some Linux systems
```

### Issue: "Port 8501 already in use"

**Solution:**
```bash
# Use a different port
streamlit run streamlit_app.py --server.port 8502
```

### Issue: Browser doesn't open automatically

**Solution:**
Manually navigate to: `http://localhost:8501`

### Issue: Dashboard is slow or unresponsive

**Solution:**
- Reduce "Historical Days" slider (try 300 instead of 500)
- Click "🔄 Regenerate Data" to refresh
- Close other browser tabs

---

## 💡 Usage Tips

### 1. **Experiment with Parameters**
- Adjust "Historical Days" to see how more/less data affects patterns
- Change "Random Seed" to generate different synthetic datasets
- Modify "Forecast Days" to see short-term vs long-term predictions

### 2. **Analyze Different Scenarios**
- Click "🔄 Regenerate Data" to see different market conditions
- Compare how different seeds produce different volatility patterns
- Observe how GARCH parameters change with different data

### 3. **Download Your Results**
- Use the download buttons in the "Signals" tab
- Save CSV files for further analysis in Excel/Python
- Export forecast data for reporting

### 4. **Understand the Metrics**

**Regime Classification:**
- 🟢 Low: Stable, low volatility
- 🟡 Medium: Normal market conditions
- 🔴 High: Crisis, high volatility (signals suppressed!)

**Signal Strength (0-100):**
- 80-100: Strong trend, high confidence
- 40-80: Weak trend, moderate confidence
- 0-40: No trade zone, low confidence

**RSI (0-100):**
- > 70: Overbought
- 50-70: Bullish momentum
- 30-50: Bearish momentum
- < 30: Oversold

---

## 📁 File Structure

```
your-project/
├── streamlit_app.py          # ⭐ Main Streamlit dashboard (USE THIS)
├── silicon_commodity_predictor.py   # Standalone script (no Streamlit UI)
├── requirements.txt          # Dependencies
└── README.md                 # Documentation
```

**Use `streamlit_app.py` for the interactive dashboard!**

---

## 🎯 Quick Start Commands

```bash
# 1. Install dependencies
pip install numpy pandas matplotlib streamlit

# 2. Run the dashboard
streamlit run streamlit_app.py

# 3. Open browser to: http://localhost:8501

# 4. Enjoy! 🎉
```

---

## 🔄 Differences Between Files

| Feature | streamlit_app.py | silicon_commodity_predictor.py |
|---------|------------------|-------------------------------|
| **Streamlit UI** | ✅ Yes (properly structured) | ⚠️ Optional (not working) |
| **Interactive** | ✅ Full dashboard | ❌ CLI only |
| **Tabs** | ✅ 5 interactive tabs | ❌ No |
| **Live Updates** | ✅ Yes | ❌ No |
| **Downloads** | ✅ CSV exports | ✅ File saves |
| **Recommended For** | 🎯 Interactive analysis | 🎯 Automation/scripts |

---

## 📊 Sample Workflow

1. **Start the dashboard:**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **In the browser:**
   - Go to "🏠 Overview" tab
   - Check current market status
   - Note the regime and signal

3. **Analyze volatility:**
   - Switch to "🌊 Volatility" tab
   - Review GARCH parameters
   - Check regime distribution

4. **View forecast:**
   - Go to "🔮 Forecast" tab
   - See 30-day prediction
   - Note confidence intervals

5. **Check signals:**
   - Switch to "📈 Signals" tab
   - Review signal distribution
   - Download CSV for further analysis

6. **Experiment:**
   - Adjust sidebar sliders
   - Click "🔄 Regenerate Data"
   - Compare different scenarios

---

## 🎓 Learning Resources

### Understanding GARCH:
The dashboard shows real-time GARCH(1,1) parameters:
- **ω (omega)**: Long-run variance level
- **α (alpha)**: Sensitivity to recent shocks
- **β (beta)**: Persistence of volatility

Formula: `σ²ₜ = ω + α·ε²ₜ₋₁ + β·σ²ₜ₋₁`

### Understanding Signals:
- **Bullish**: All indicators align upward + Low volatility
- **Bearish**: All indicators align downward + Low volatility
- **Neutral**: Mixed or unclear signals
- **Suppressed**: High volatility (too risky to signal)

---

## 🚀 Advanced Usage

### Run on Network (Access from Other Devices)

```bash
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

Then access from other devices using: `http://YOUR_IP:8501`

### Deploy to Cloud

**Streamlit Cloud (Free):**
1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Connect your repo
4. Deploy!

**Heroku/AWS/GCP:**
Use provided Procfile and setup instructions in Streamlit docs.

---

## ✅ Success Checklist

- [ ] Streamlit installed (`pip install streamlit`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Run command executed (`streamlit run streamlit_app.py`)
- [ ] Browser opened at `localhost:8501`
- [ ] Dashboard loads successfully
- [ ] Can interact with sidebar controls
- [ ] Tabs switch correctly
- [ ] Charts display properly

---

## 🎉 You're All Set!

The Streamlit dashboard is now ready to use. Enjoy exploring silicon commodity time series prediction with GARCH volatility modeling!

**Questions?** Check the main README.md for more details.

**Happy Analyzing! 📊🚀**
