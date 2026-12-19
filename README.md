# Gurgaon Property Analytics

**Predict property prices, understand what drives them, and find apartments that fit your budget in Gurgaon.**

[![Live App](https://img.shields.io/badge/Live%20App-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://gurgaon-property-sam.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-charts-3F4F75?logo=plotly&logoColor=white)

**Live demo:** https://gurgaon-property-sam.streamlit.app

📄 Full documentation: [docs/Gurgaon_Property_Analytics_Documentation.pdf](docs/Gurgaon_Property_Analytics_Documentation.pdf)

<!-- Add a screenshot: upload one to assets/ and uncomment the line below -->
<!-- ![App home page](assets/home.png) -->

---

## Why this project

Gurgaon property prices vary hugely from one sector to the next, and listing sites show prices without explaining them. A buyer can't easily tell whether a quote is fair, why one society costs more than another, or which areas a budget can reach. This app answers those questions with data from **3,554 real listings across 104 sectors**.

## Features

| Page | What it does |
| --- | --- |
| **Price Predictor** | Estimates the price of a flat or house from 12 inputs and compares it with real listings in the same sector |
| **Analytics** | Sector price map, amenities word cloud, area vs price, BHK split, BHK price range, flat vs house prices |
| **Recommend Apartment** | Finds societies within a radius of a landmark, and the 5 societies most similar to one you like |
| **Insights** | Plain-language findings, e.g. *"a house costs about 43% more than a flat of the same size"*, plus the most and least expensive areas |
| **Budget Finder** | Five quick questions (budget, BHK, type, places nearby, area) → affordable sectors and societies with nearby metro, schools and hospitals |

## Results

| Model | CV R² (log price) | Test MAE |
| --- | --- | --- |
| Baseline: SVR | 0.885 | ₹0.53 Cr |
| Linear Regression (one-hot) | 0.855 | ₹0.65 Cr |
| XGBoost (one-hot) | 0.895 | ₹0.49 Cr |
| **Random Forest, 500 trees (deployed)** | **0.890** | **₹0.49 Cr** |
| Extra Trees (target encoding) | 0.902 | ₹0.46 Cr |

10-fold cross-validation; MAE on a 20% hold-out set. 11 regressors were compared under 4 encoding schemes (ordinal, one-hot, one-hot + PCA, target encoding).

**What drives price** (Ridge regression on log price, 90% bootstrap ranges):

- Independent house vs flat of the same size: **+42.5%**
- Servant room: **+19.4%**
- One more bedroom or bathroom at the same area: **about +9%**
- Every extra 100 sq ft: **+2.5%**
- Furnishing: **no clear effect** once size and location are known
- Location: the same home costs about **4×** more in Sector 26 than in Sector 95

## How it works

```
99acres listings ──► cleaning ──► feature engineering ──► EDA ──► outlier treatment
        │                                                              │
        ▼                                                              ▼
 apartments.csv                                   imputation ──► feature selection
 (societies, amenities,                                                │
  nearby landmarks)                                                    ▼
        │                                    model selection (11 models × 4 encodings)
        ▼                                                              │
 TF-IDF + cosine similarity                                            ▼
 (facilities, price, location)                     Random Forest pipeline (log price)
        │                                                              │
        └────────────────────►  Streamlit app  ◄───────────────────────┘
```

- **Price model:** a scikit-learn `Pipeline` (StandardScaler + OrdinalEncoder + OneHotEncoder → RandomForestRegressor) trained on `log1p(price)`. `handle_unknown='ignore'` keeps rare inputs from crashing the app.
- **Feature engineering:** areas extracted from free text with regex, a weighted **luxury score** from 100+ amenities, K-Means groups for furnishing, and floor and age categories.
- **Feature selection:** 8 techniques compared (correlation, RF and GB importance, permutation importance, LASSO, RFE, linear weights, SHAP).
- **Recommender:** three cosine-similarity matrices (TF-IDF on facilities, scaled price and size per BHK, distances to ~1,070 landmarks) blended 6 : 5 : 3.
- **Insights:** Ridge regression on log price, so each coefficient reads as a % effect; 200 bootstrap refits give 90% ranges; sectors with fewer than 20 listings are hidden.
- **Budget Finder:** sector price quartiles plus nearest-landmark search, no black box.

## Tech stack

`Python` · `pandas` · `NumPy` · `scikit-learn` · `XGBoost` · `Plotly` · `Matplotlib` · `Seaborn` · `WordCloud` · `BeautifulSoup` · `Streamlit` · `joblib`

## Project structure

```
├── data/
│   ├── raw/          scraped flats and houses, apartments.csv, latlong.csv
│   ├── cleaned/      output of each cleaning step
│   ├── processed/    after feature engineering, outliers, imputation, selection
│   └── reports/      automated EDA profiling report
├── notebooks/        one notebook per pipeline step
└── app/
    ├── Home.py
    ├── style.css
    ├── requirements.txt
    ├── df.pkl, pipeline.pkl
    ├── pages/        Price Predictor, Analytics, Recommender, Insights, Budget Finder
    └── Dataset/      data and pickles the pages load
```

📊 [View the EDA profiling report](https://htmlpreview.github.io/?https://github.com/Samriddhi-Singh15/gurgaon-property-price-prediction/blob/main/data/reports/output_report.html)

## Run locally

```bash
git clone https://github.com/Samriddhi-Singh15/gurgaon-property-price-prediction.git
cd gurgaon-property-price-prediction/app
pip install -r requirements.txt
streamlit run Home.py
```

Run it from inside `app/`. scikit-learn is pinned to 1.6.1 because the saved model needs the version it was trained with.

## Deployment

Deployed on **Streamlit Community Cloud** from the `main` branch (main file `app/Home.py`, Python 3.11). Along the way:

- compressed the 147 MB model to **19.5 MB** with joblib (xz) to fit GitHub's limits
- made every file path case-safe for Linux servers
- switched map tiles to Esri after OpenStreetMap and CARTO tiles were blocked

## Future work

- Per-prediction price intervals (quantile regression) instead of a fixed ±₹0.22 Cr range
- SHAP explanations for each prediction
- "Why is this society cheaper?" comparisons in the recommender
- Scheduled re-scraping and retraining; a FastAPI + Docker version of the model

## Acknowledgements

The scraping code and base analysis pipeline follow the CampusX Data Science Mentorship Program. The Insights page, Budget Finder, app design and deployment fixes were added in this project.

## Author

**Samriddhi Singh**
