import streamlit as st
import pickle
import pandas as pd
import numpy as np

st.set_page_config(page_title="Viz Demo")


with open ('df.pkl','rb') as file:
    df=pickle.load(file)

with open ('pipeline.pkl','rb') as file:
    pipeline=pickle.load(file)



st.header('Enter your input')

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
    st.text("the price of flat is between {} Cr and {} Cr".format(round(low,2),round(high,2)))
#property_type	sector	bedRoom	bathroom	balcony	agePossession	built_up_area	servant room	store room	furnishing_type	luxury_category	floor_category
