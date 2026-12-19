import os
import pickle

import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Insights", page_icon="🏙️", layout="wide")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

insights = pickle.load(open(os.path.join(BASE, 'Dataset', 'insights.pkl'), 'rb'))
effects = insights['features'].set_index('key')['effect_pct']
sectors = insights['sectors']
reliable = sectors[sectors['reliable']]


def pct(key):
    return round(abs(effects[key]))


st.markdown("""
<div class="page-hero">
  <div class="circle"></div>
  <div class="content">
    <h1>Insights</h1>
    <p>What makes a home in Gurgaon cost more or less, in plain words.</p>
  </div>
</div>
""", unsafe_allow_html=True)

st.subheader('What changes the price of a home')
st.caption('Compared with an otherwise similar home in the same area.')

tips = [
    ('Location matters most',
     f"The same home can cost about {(1 + reliable['premium_pct'].max() / 100) / (1 + reliable['premium_pct'].min() / 100):.0f} times more "
     f"in {reliable.iloc[0]['sector'].title()} than in {reliable.iloc[-1]['sector'].title()}."),
    ('Houses cost more than flats', f"An independent house costs about {pct('property_type')}% more than a flat of the same size."),
    ('More space, higher price', f"Every extra 100 sq ft adds about {pct('built_up_area')}% to the price."),
    ('A servant room adds value', f"Homes with a servant room cost about {pct('servant room')}% more."),
    ('Extra rooms', f"One more bedroom adds about {pct('bedRoom')}%, and one more bathroom about {pct('bathroom')}%."),
    ('Furnishing matters little', f"Going from unfurnished to semi-furnished adds only about {pct('furnishing_type')}%."),
]

cols = st.columns(3)
for i, (title, text) in enumerate(tips):
    with cols[i % 3]:
        with st.container(border=True):
            st.markdown(f'**{title}**')
            st.write(text)

st.write('')

st.subheader('Most and least expensive areas')
st.caption('How much more or less you pay compared with an average area, for the same home. '
           'Only areas with at least 20 listings are shown.')

col1, col2 = st.columns(2)
with col1:
    top = reliable.head(10).sort_values('premium_pct')
    fig = px.bar(top, x='premium_pct', y=top['sector'].str.title(), orientation='h',
                 title='Most expensive', color_discrete_sequence=['#3F4A2C'],
                 labels={'premium_pct': '% more than average', 'y': ''})
    fig.update_layout(height=420, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    bottom = reliable.tail(10).sort_values('premium_pct', ascending=False)
    bottom = bottom.assign(cheaper=-bottom['premium_pct'])
    fig = px.bar(bottom, x='cheaper', y=bottom['sector'].str.title(), orientation='h',
                 title='Best value', color_discrete_sequence=['#8A9A5B'],
                 labels={'cheaper': '% cheaper than average', 'y': ''})
    fig.update_layout(height=420, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

st.subheader('Look up an area')
area = st.selectbox('Choose a sector', reliable['sector'].sort_values().tolist())
row = reliable.set_index('sector').loc[area]

with st.container(border=True):
    if row['premium_pct'] >= 0:
        st.markdown(f"Homes in **{area.title()}** cost about **{row['premium_pct']:.0f}% more** than in an average area.")
    else:
        st.markdown(f"Homes in **{area.title()}** cost about **{-row['premium_pct']:.0f}% less** than in an average area.")
    c1, c2, c3 = st.columns(3)
    c1.metric('Typical price', f"₹{row['median_price_cr']:.2f} Cr")
    c2.metric('Typical price per sq ft', f"₹{row['median_ppsf']:,.0f}")
    c3.metric('Listings', int(row['listings']))

st.page_link('pages/5_Budget_Finder.py', label='Find homes in your budget →')