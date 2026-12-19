import streamlit as st
import pandas as pd
import plotly.express as px
import pickle
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import seaborn as sns
import os



st.set_page_config(page_title="Plotting demo")
st.set_page_config(page_title="Analytics", layout="wide")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

OLIVE = ['#3F4A2C', '#5B6B3A', '#8A9A5B', '#A7B08A', '#C9CDB4', '#6B705C', '#B5A27A']
OLIVE_SCALE = ['#E3E5D8', '#A7B08A', '#5B6B3A', '#2E3620']

st.title('Analytics')
st.markdown("""
<div class="page-hero">
  <div class="circle"></div>
  <div class="content">
    <h1>Analytics</h1>
    <p>Explore how prices change across Gurgaon by location, size, BHK and property type.</p>
  </div>
</div>
""", unsafe_allow_html=True)


new_df = pd.read_csv(os.path.join(BASE, 'Dataset', 'data_viz1.csv'))
feature_text = pickle.load(open(os.path.join(BASE, 'Dataset', 'feature_text.pkl'), 'rb'))

group_df = new_df.groupby('sector')[['price','price_per_sqft','built_up_area','latitude','longitude']].mean()

st.header('SECTOR PRICE PER FT GEO MAP')

fig = px.scatter_mapbox(group_df, lat="latitude", lon="longitude", color="price_per_sqft", size='built_up_area',
                     color_continuous_scale=px.colors.cyclical.IceFire, zoom=10,
                     mapbox_style="white-bg", text=group_df.index, width=1200, height=700,
                     hover_name=group_df.index)
fig.update_layout(
    mapbox_layers=[{
        "below": "traces",
        "sourcetype": "raster",
        "sourceattribution": "Tiles © Esri",
        "source": ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"]
    }]
)

st.plotly_chart(fig,use_container_width=True)

plt.rcParams["font.family"] = "Arial"

st.header('WORDCLOUD')
wordcloud = WordCloud(width = 800, height = 800,
                      background_color ='white',
                      stopwords = set(['s']),  # Any stopwords you'd like to exclude
                      min_font_size = 10).generate(feature_text)

fig_wc, ax = plt.subplots(figsize=(8, 8))
ax.imshow(wordcloud, interpolation='bilinear')
ax.axis('off')
st.pyplot(fig_wc)

st.header('AREA VS MAP')

property_type=st.selectbox('Select Property Type',['flat','house'])

if property_type=='house':
    fig1=px.scatter(new_df[new_df['property_type']=='house'],x='built_up_area',y='price',color='bedRoom',
        title='Area Vs Price')
    st.plotly_chart(fig1, use_container_width=True)

else:
    fig1=px.scatter(new_df[new_df['property_type']=='flat'],x='built_up_area',y='price',color='bedRoom',
        title='Area Vs Price')
    st.plotly_chart(fig1, use_container_width=True)


st.header('BHK Pie chart')

sector_options=new_df['sector'].unique().tolist()
sector_options.insert(0,'overall')

selected_sector=st.selectbox('Select Sector',sector_options)

if selected_sector=='overall':
    fig2 = px.pie(new_df, names='bedRoom')

    st.plotly_chart(fig2, use_container_width=True)
else:
    fig2 = px.pie(new_df[new_df['sector'] == selected_sector], names='bedRoom')

    st.plotly_chart(fig2, use_container_width=True)


st.header("SIDE BY SIDE BHK COMPARISON")

fig3 = px.box(new_df, x='bedRoom', y='price', title='BHK Price Range')

st.plotly_chart(fig3, use_container_width=True)

st.header('SIDE BY SIDE DISTPLOT FOR PROPERTY TYPE')

fig3_kde, ax = plt.subplots(figsize=(10, 4))
sns.kdeplot(new_df[new_df['property_type'] == 'house']['price'], fill=True, label='house', ax=ax)
sns.kdeplot(new_df[new_df['property_type'] == 'flat']['price'], fill=True, label='flat', ax=ax)
ax.legend()
st.pyplot(fig3_kde)