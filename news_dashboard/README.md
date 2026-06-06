# 📰 Online News Popularity Dashboard

**Course:** Exploratory Data Analysis  
**Instructor:** Ali Hassan Sherazi  
**Dataset:** `OnlineNewsPopularity_cleaned.csv`

---

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Make Sure Dataset is in Place
```
news_dashboard/
└── data/
    └── OnlineNewsPopularity_cleaned.csv   ← exact file name
```

### 3. Launch the Dashboard
```bash
streamlit run app.py
```
The dashboard opens at **http://localhost:8501**

---

## 📁 Project Structure (GitHub repo)

```
news_dashboard/
├── data/
│   └── OnlineNewsPopularity_cleaned.csv   ← must be committed to GitHub
├── app.py
├── charts.py
├── filters.py
├── requirements.txt
└── README.md
```

---

## 📊 Charts Included

| # | Chart Type    | Insight                                         |
|---|---------------|-------------------------------------------------|
| 1 | Pie Chart     | Article distribution across channels            |
| 2 | Histogram     | Shares frequency distribution                   |
| 3 | Line Chart    | Average shares vs article age                   |
| 4 | Bar Chart     | Average shares by day of week                   |
| 5 | Scatter Plot  | Content length vs shares (colored by channel)   |
| 6 | Box Plot      | Shares spread per channel                       |
| 7 | Heatmap       | Feature correlation matrix                      |
| 8 | Area Chart    | Cumulative article count over time              |
| 9 | Count Plot    | Article frequency per channel                   |
|10 | Violin Plot   | Shares density — popular vs not popular         |

---

## 🔧 Filters Available

- **Channel Filter** — Multi-select by content channel
- **Weekday Filter** — Multi-select by day of week
- **Shares Range Slider** — Numerical range filter on shares
- **Keywords Range Slider** — Filter by number of keywords
- **Search / Text Filter** — Keyword search across channel, weekday, bucket
- **Reset Button** — Clears all filters instantly

---

## 💡 Key Insights

1. **Tech & Entertainment** dominate article counts on Mashable.
2. **Weekend articles** (Sat/Sun) tend to receive more shares on average — less competition.
3. **Shares distribution is heavily right-skewed** — most articles get <3,000 shares; few go viral.
4. **Content length** has a weak positive correlation with shares.
5. **Sentiment polarity** shows a slight positive correlation with shares.
6. **Social Media** channel articles have the highest median shares despite lower volume.
