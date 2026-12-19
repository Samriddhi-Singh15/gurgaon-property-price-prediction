import streamlit as st
import pickle
import pandas as pd
import numpy as np
import joblib
import os
import plotly.express as px

st.set_page_config(page_title="Viz Demo")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

df = pickle.load(open(os.path.join(BASE, 'df.pkl'), 'rb'))
pipeline = joblib.load(os.path.join(BASE, 'pipeline.pkl'))



st.markdown("""
<div class="page-hero">
  <div class="circle"></div>
  <div class="content">
    <h1>Price Predictor</h1>
    <p>Enter the property details to get an estimated price range.</p>
  </div>
</div>
""", unsafe_allow_html=True)

property_type=st.selectbox('Property Type',['flat','house'])
sector=st.selectbox('Sector',sorted(df['sector'].unique().tolist()))

bedRoom=float(st.selectbox('Number of bedroom',sorted(df['bedRoom'].unique().tolist())))

bathroom=float(st.selectbox('Number of bathroom',sorted(df['bathroom'].unique().tolist())))

balcony = st.selectbox('Number of balcony', sorted(df['balcony'].unique().tolist()))

Property_age=st.selectbox('Property_age',sorted(df['agePossession'].unique().tolist()))

built_up_area=float(st.number_input('Built up Area'))

servant_room=float(st.selectbox('Servant Room',[0.0,1.0]))

store_room=float(st.selectbox('Store Room',[0.0,1.0]))

furnishing_map = {'Unfurnished': 0.0, 'Semi-furnished': 1.0, 'Fully furnished': 2.0}
furnishing_label = st.selectbox('Furnishing type', list(furnishing_map.keys()))
furnishing_type = furnishing_map[furnishing_label]

luxury_category=st.selectbox('luxury category',sorted(df['luxury_category'].unique().tolist()))

floor_category=st.selectbox('floor category',sorted(df['floor_category'].unique().tolist()))


if st.button('Predict'):
    #form dataframe
    data = [
        [
            property_type, sector, bedRoom, bathroom, balcony,
            Property_age, built_up_area, servant_room, store_room,
            furnishing_type, luxury_category, floor_category
        ]
    ]

    columns = [
        'property_type', 'sector', 'bedRoom', 'bathroom', 'balcony',
        'agePossession', 'built_up_area', 'servant room', 'store room',
        'furnishing_type', 'luxury_category', 'floor_category'
    ]

    # Convert to DataFrame
    one_df = pd.DataFrame(data, columns=columns)

    #st.dataframe(one_df)   (prints dataframe)

    #predict
    base_price=np.expm1(pipeline.predict(one_df))[0]
    low=base_price-0.22
    high=base_price+0.22

    #display
    left, right = st.columns([1, 1.3])
    with left:
        st.markdown(
            f"""
        <div class="result">
          <div class="label">Estimated price</div>
          <div class="price">₹ {base_price:.2f} Cr</div>
          <div class="range">Between <b>₹{round(low, 2)} Cr</b> and <b>₹{round(high, 2)} Cr</b></div>
        </div>
        """, unsafe_allow_html=True
        )
    with right:
        same = df[(df['sector'] == sector) & (df['property_type'] == property_type)]
        if len(same) >= 3:
            fig = px.histogram(same, x='price', nbins=20, color_discrete_sequence=['#A7B08A'],
                               title=f'Other {property_type}s in {sector}')
            fig.add_vline(x=base_price, line_color='#3F4A2C', line_width=3, annotation_text='Your estimate')
            fig.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f'Compares your estimate with {len(same)} real {property_type} listings in {sector}. '
                       'The chart changes when you change the sector or property type (flat or house).')
        else:
            st.info(f'Not enough {property_type} listings in {sector} to compare.')
#property_type	sector	bedRoom	bathroom	balcony	agePossession	built_up_area	servant room	store room	furnishing_type	luxury_category	floor_category