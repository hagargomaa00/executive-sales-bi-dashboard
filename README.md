# 📊 Executive Sales BI Dashboard

Interactive Business Intelligence dashboard built with **Streamlit** and **Plotly** on real retail sales data (`data/sales_data.csv`).

## 🔗 Live Demo
* **Live App URL:** https://executive-sales-bi-dashboard-jbz5pzzbvajsfgw5plpena.streamlit.app

## 📸 Dashboard Screenshots
![KPIs & Executive Insight](screenshots/Screenshot%202026-11-30%20190428.png)
![Monthly Sales Trend](screenshots/Screenshot%202026-11-30%20190500.png)
![Regional Comparison & Sunburst Drilldown](screenshots/Screenshot%202026-11-30%20190523.png)

## 💡 Key Actionable Business Recommendations
1. **Scale High-Performing Categories & Regions:** Since **West** leads revenue (**$271,157**, **31.1%**) and **Phones** is the top sub-category (**$124,533**), prioritize inventory availability and targeted campaigns for high-demand technology/phone SKUs in 
2. **Boost Growth in Lower-Revenue Regions (e.g., South):** Address the revenue gap in lagging regions such as **South** through localized promotions, bundle offers, or improved regional fulfillment/assortment focus[cite: 14].
3. **Capitalize on Seasonal Peaks & Monitor AOV:** Track monthly sales peaks across the year to time promotional pushes ahead of high-volume periods, while maintaining Average Order Value (AOV) well above the **$250** benchmark[cite: 14].

## 🛠️ Run Locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py