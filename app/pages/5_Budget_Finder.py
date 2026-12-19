import os
import pickle

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Budget Finder", page_icon="🏙️", layout="wide")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = open(os.path.join(BASE, "style.css")).read()
tag = "style"
st.markdown(f"<{tag}>{css}</{tag}>", unsafe_allow_html=True)

viz_df = pd.read_csv(os.path.join(BASE, 'Dataset', 'data_viz1.csv'))
location_df = pickle.load(open(os.path.join(BASE, 'Dataset', 'location_distance.pkl'), 'rb'))

viz_df['society_key'] = viz_df['society'].astype(str).str.lower().str.strip()
location_df.index = location_df.index.str.lower().str.strip()

PLACES = {
    'Metro station': 'metro',
    'Hospital': 'hospital',
    'School': 'school',
    'Shopping mall': 'mall',
    'Railway station': 'railway',
    'Airport': 'airport',
}

if 'step' not in st.session_state:
    st.session_state.step = 1
    st.session_state.answers = {}


def next_step():
    st.session_state.step += 1


def back_step():
    st.session_state.step -= 1


def restart():
    st.session_state.step = 1
    st.session_state.answers = {}


answers = st.session_state.answers
step = st.session_state.step
TOTAL = 5

st.markdown("""
<div class="page-hero">
  <div class="circle"></div>
  <div class="content">
    <h1>Budget Finder</h1>
    <p>Answer a few simple questions and we will show you where you can buy in Gurgaon.</p>
  </div>
</div>
""", unsafe_allow_html=True)

if step <= TOTAL:
    st.progress(step / TOTAL, text=f'Question {step} of {TOTAL}')

    with st.container(border=True):
        if step == 1:
            st.subheader('What is your budget?')
            answers['budget'] = st.slider('Maximum budget (₹ crore)', 0.3, 10.0,
                                          answers.get('budget', 1.5), 0.1)
            st.caption(f"That is ₹{answers['budget'] * 100:.0f} lakh.")

        elif step == 2:
            st.subheader('How many bedrooms do you need?')
            answers['bhk'] = st.radio('Bedrooms', [1, 2, 3, 4, 5], horizontal=True,
                                      index=[1, 2, 3, 4, 5].index(answers.get('bhk', 3)),
                                      format_func=lambda x: f'{x} BHK' if x < 5 else '5+ BHK')

        elif step == 3:
            st.subheader('Flat or independent house?')
            answers['type'] = st.radio('Property type', ['flat', 'house'], horizontal=True,
                                       index=['flat', 'house'].index(answers.get('type', 'flat')),
                                       format_func=lambda x: 'Flat / apartment' if x == 'flat' else 'Independent house')

        elif step == 4:
            st.subheader('What would you like close to your home?')
            answers['places'] = st.multiselect('Pick any (or leave empty)', list(PLACES.keys()),
                                               default=answers.get('places', []))
            answers['km'] = st.slider('Within how many km?', 1, 10, answers.get('km', 3))

        elif step == 5:
            st.subheader('Do you have a favourite area?')
            sectors = ['Any area'] + sorted(viz_df['sector'].unique().tolist())
            answers['sector'] = st.selectbox('Sector', sectors,
                                             index=sectors.index(answers.get('sector', 'Any area')))

    col1, col2, _ = st.columns([1, 1, 4])
    if step > 1:
        col1.button('← Back', on_click=back_step, use_container_width=True)
    col2.button('Show results' if step == TOTAL else 'Next →', on_click=next_step, use_container_width=True)

else:
    budget, bhk, ptype = answers['budget'], answers['bhk'], answers['type']
    places, km, fav = answers.get('places', []), answers.get('km', 3), answers.get('sector', 'Any area')

    homes = viz_df[viz_df['property_type'] == ptype]
    homes = homes[homes['bedRoom'] >= 5] if bhk == 5 else homes[homes['bedRoom'] == bhk]
    if fav != 'Any area':
        homes = homes[homes['sector'] == fav]

    bhk_text = f'{bhk} BHK' if bhk < 5 else '5+ BHK'
    st.subheader(f'{bhk_text} {ptype}s for up to ₹{budget:.1f} Cr')
    st.button('Start again', on_click=restart)

    by_sector = homes.groupby('sector')['price'].agg(
        low=lambda p: p.quantile(0.25), typical='median', high=lambda p: p.quantile(0.75), homes='count')
    by_sector = by_sector[(by_sector['homes'] >= 5) & (by_sector['low'] <= budget)]
    by_sector = by_sector.sort_values('homes', ascending=False)

    st.markdown('#### Areas that fit your budget')
    if by_sector.empty:
        st.warning('No areas match yet. Try a higher budget, fewer bedrooms, or "Any area".')
    else:
        cols = st.columns(3)
        for i, (sector, row) in enumerate(by_sector.head(9).iterrows()):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown(f'**{sector.title()}**')
                    st.write(f"Usually ₹{row['low']:.2f} – {row['high']:.2f} Cr")
                    if row['typical'] <= budget:
                        st.markdown(':green[**Fits your budget**]')
                    else:
                        st.markdown(':orange[**Some homes fit, most cost more**]')
                    st.caption(f"Based on {int(row['homes'])} listings")

    by_society = homes.groupby(['society_key', 'society', 'sector'])['price'].agg(['median', 'count']).reset_index()
    by_society = by_society[by_society['median'] <= budget]

    def nearby(key):
        notes, matches, total_km = [], 0, 0
        if key not in location_df.index:
            return notes, matches, total_km
        distances = location_df.loc[key]
        for place in places:
            cols_of_type = [c for c in location_df.columns if PLACES[place] in c.lower()]
            closest = distances[cols_of_type].idxmin()
            dist_km = distances[closest] / 1000
            total_km += dist_km
            if dist_km >= 50:
                notes.append(f'{place}: no data')
            elif dist_km <= km:
                matches += 1
                notes.append(f'✓ {place}: {closest} ({dist_km:.1f} km)')
            else:
                notes.append(f'{place}: nearest is {dist_km:.1f} km away')
        return notes, matches, total_km

    if places:
        by_society = by_society[by_society['society_key'].isin(location_df.index)]
    info = {key: nearby(key) for key in by_society['society_key']}
    by_society['matches'] = by_society['society_key'].map(lambda k: info[k][1])
    by_society['total_km'] = by_society['society_key'].map(lambda k: info[k][2])

    st.markdown('#### Societies you could look at')
    if by_society.empty:
        st.warning('No societies in this budget yet. Try a higher budget or "Any area".')
    else:
        if places and by_society['matches'].max() == 0:
            st.info(f'None of these societies has your chosen places within {km} km. '
                    'Here are the closest options instead.')
        by_society = by_society.sort_values(['matches', 'total_km', 'count'],
                                            ascending=[False, True, False]).head(9)
        cols = st.columns(3)
        for i, (_, row) in enumerate(by_society.iterrows()):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown(f"**{row['society'].title()}**")
                    st.caption(row['sector'].title())
                    st.write(f"Typical price: ₹{row['median']:.2f} Cr")
                    for note in info[row['society_key']][0]:
                        st.caption(note)

    st.caption('Prices are based on past listings and are a guide, not an exact quote. '
               'Use the Price Predictor for a specific home.')