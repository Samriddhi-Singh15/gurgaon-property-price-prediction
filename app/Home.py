import os
import pickle

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Gurgaon Property Analytics", page_icon="🏙️", layout="wide")

BASE = os.path.dirname(os.path.abspath(__file__))

df = pickle.load(open(os.path.join(BASE, 'df.pkl'), 'rb'))
viz_df = pd.read_csv(os.path.join(BASE, 'Dataset', 'data_viz1.csv'))
location_df = pickle.load(open(os.path.join(BASE, 'Dataset', 'location_distance.pkl'), 'rb'))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="circle"></div>
  <div class="square"></div>
  <div class="content">
    <h1>Gurgaon Property Analytics</h1>
    <p>Predict property prices, explore the Gurgaon real estate market,
    and find apartments similar to the ones you like.</p>
  </div>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric('Listings', f"{len(df):,}")
c2.metric('Sectors', df['sector'].nunique())
c3.metric('Median price', f"₹{df['price'].median():.2f} Cr")
c4.metric('Median price / sq ft', f"₹{viz_df['price_per_sqft'].median():,.0f}")
c5.metric('Societies', len(location_df))

st.write('')

with st.container(border=True):
    left, right = st.columns([3, 1])
    left.markdown('**Looking to buy?** Answer 5 quick questions and see which areas and societies fit your budget.')
    right.page_link('pages/5_Budget_Finder.py', label='Start Budget Finder →')

st.write('')

st.subheader('What you can do')
col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown('<div class="badge">01</div>', unsafe_allow_html=True)
        st.markdown('**Price Predictor**')
        st.caption('Enter the details of a flat or house and get an estimated price range.')
        st.page_link('pages/1_Price_Predictor.py', label='Open Price Predictor →')

with col2:
    with st.container(border=True):
        st.markdown('<div class="badge">02</div>', unsafe_allow_html=True)
        st.markdown('**Analytics**')
        st.caption('Sector price map, word cloud, area vs price and BHK comparisons.')
        st.page_link('pages/2_analysis App.py', label='Open Analytics →')

with col3:
    with st.container(border=True):
        st.markdown('<div class="badge">03</div>', unsafe_allow_html=True)
        st.markdown('**Recommend Apartment**')
        st.caption('Find societies near a landmark, or similar to one you already like.')
        st.page_link('pages/3_recommend Apartment.py', label='Open Recommender →')

st.write('')
st.caption('Gurgaon Property Analytics · Built with Python, scikit-learn, Plotly and Streamlit')