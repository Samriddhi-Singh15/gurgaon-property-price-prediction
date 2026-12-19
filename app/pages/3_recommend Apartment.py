import streamlit as st
import pickle
import pandas as pd
import numpy as np
import joblib
import os


st.set_page_config(page_title="Recommend Apartment", layout="wide")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

location_df = pickle.load(open(os.path.join(BASE, 'Dataset', 'location_distance.pkl'), 'rb'))

cosine_sim1 = pickle.load(open(os.path.join(BASE, 'Dataset', 'cosine_sim1.pkl'), 'rb'))
cosine_sim2 = pickle.load(open(os.path.join(BASE, 'Dataset', 'cosine_sim2.pkl'), 'rb'))
cosine_sim3 = pickle.load(open(os.path.join(BASE, 'Dataset', 'cosine_sim3.pkl'), 'rb'))


def recommend_properties_with_scores(property_name, top_n=5):
    cosine_sim_matrix = 6*cosine_sim1 + 5*cosine_sim2 + 3*cosine_sim3

    sim_scores = list(enumerate(cosine_sim_matrix[location_df.index.get_loc(property_name)]))
    sorted_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    top_indices = [i[0] for i in sorted_scores[1:top_n + 1]]
    top_scores = [i[1] for i in sorted_scores[1:top_n + 1]]
    top_properties = location_df.index[top_indices].tolist()

    return pd.DataFrame({'PropertyName': top_properties, 'SimilarityScore': top_scores})


#st.dataframe(location_df)

st.markdown("""
<div class="page-hero"><div class="circle"></div><div class="content">
<h1>Recommend Apartment</h1><p>Find societies near a landmark, or similar to one you already like.</p>
</div></div>""", unsafe_allow_html=True)
st.subheader('Search by location')


selected_location=st.selectbox('Location',sorted(location_df.columns.to_list()))

radius=st.number_input('Radius in kms')

if st.button('Search'):
    result_ser=location_df[location_df[selected_location]<radius*1000][selected_location].sort_values()

    apartment=[]
    distance=[]
    for key,value in result_ser.items():
        st.text(str(key) + " ---> " + str(round(value / 1000, 1)) + " kms")

st.title('Recommend Apartment')
selected_apartment=st.selectbox('Select an apartment',sorted(location_df.index.to_list()))


if st.button('Recommend'):
    recommendation_df=recommend_properties_with_scores(selected_apartment)

    st.dataframe(recommendation_df)
