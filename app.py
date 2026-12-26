from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from scipy.optimize import curve_fit

DATA_FILE = Path(__file__).parent / 'Electric_Vehicle_Population_Data.zip'
DATA_URL = 'https://data.wa.gov/d/f6w7-q2d2'

BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'
TYPES = ['Fully electric', 'Plug-in hybrid']
TYPE_COLOR = alt.Color('Type:N', scale=alt.Scale(domain=TYPES, range=[BLUE, ORANGE]),
                       legend=alt.Legend(title=None, orient='top'))

# EVs by model year in the official data of 16 December 2026
LATER_DATA = {2023: 61307, 2024: 49871, 2025: 36574}


@st.cache_data
def load_data():
    columns = {'County': 'County', 'City': 'City', 'Model Year': 'Model year', 'Make': 'Make', 'Model': 'Model',
               'Electric Vehicle Type': 'Type', 'Electric Range': 'Range'}
    df = pd.read_csv(DATA_FILE).dropna()  # the same cleaning as in the notebook
    df = df[list(columns)].rename(columns=columns)
    df['Type'] = np.where(df['Type'].str.contains('BEV'), *TYPES)
    for col in ('County', 'City', 'Make', 'Model', 'Type'):
        df[col] = df[col].astype('category')
    return df


@st.cache_data
def make_forecast():
    """The two forecasts of the notebook, for all vehicles"""
    counts = load_data()['Model year'].value_counts().sort_index().loc[:2023]
    start = counts.index.min()

    def growth(x, a, b):
        return a * np.exp(b * x)

    params, _ = curve_fit(growth, counts.index - start, counts.values)
    cagr = (counts[2023] / counts[2018]) ** (1 / 5) - 1
    years = [2024, 2025, 2026]
    series = {
        'Data used (early 2024)': counts.loc[2011:].to_dict(),
        'Forecast: exponential curve': {year: growth(year - start, *params) for year in years},
        'Forecast: average growth 2018–2023': {year: counts[2023] * (1 + cagr) ** (year - 2023) for year in years},
        'Actual (December 2026)': LATER_DATA,
    }
    return pd.DataFrame([(name, year, round(value)) for name, values in series.items()
                         for year, value in values.items()], columns=['Series', 'Model year', 'Vehicles'])


def style(chart, height):
    return (chart.properties(height=height)
            .configure_axis(gridColor='#e7e7e7', domainColor='#c2c2c2', tickColor='#c2c2c2', labelColor='#666666',
                            titleColor='#666666', titleFontWeight='normal', labelLimit=170)
            .configure_legend(labelColor='#191919', labelLimit=300)
            .configure_view(stroke=None))


def show(chart, height=320):
    st.altair_chart(style(chart, height), width='stretch', theme=None)


def top_bars(df, column, value='Vehicles', count=10):
    """Horizontal bars with the value at the end of each bar"""
    data = df.head(count)
    base = alt.Chart(data).encode(
        x=alt.X(f'{value}:Q', title=None, axis=None, scale=alt.Scale(domainMin=0, padding=45)),
        y=alt.Y(f'{column}:N', title=None, sort=None, axis=alt.Axis(ticks=False, domain=False)),
        tooltip=[alt.Tooltip(f'{name}:{"Q" if name in (value, "Vehicles") else "N"}',
                             **({'format': ',.0f'} if name in (value, 'Vehicles') else {})) for name in data.columns])
    show(base.mark_bar(size=18, cornerRadiusEnd=4, color=BLUE)
         + base.mark_text(align='left', dx=5, color='#191919').encode(text=alt.Text(f'{value}:Q', format=',.0f')),
         max(120, 32 * len(data)))


def count_by(df, columns):
    return df.groupby(columns, observed=True).size().sort_values(ascending=False).reset_index(name='Vehicles')


st.set_page_config(page_title='EVs in Washington State', page_icon='🔋', layout='wide')
st.title('🔋 Electric vehicles in Washington State')
st.caption(f'Vehicles registered in early 2024, by the [Washington State Department of Licensing]({DATA_URL}). '
           'Model year is not the year of registration.')

ev = load_data()
overview, ranges, forecast = st.tabs(['Overview', 'Electric range', 'Forecast'])

with overview:
    c1, c2, c3, c4 = st.columns(4)
    county = c1.selectbox('County', ['All counties', *count_by(ev, ['County'])['County']])
    make = c2.selectbox('Make', ['All makes', *sorted(ev['Make'].unique())])
    kind = c3.selectbox('Vehicle type', ['All types', *TYPES])
    years = c4.slider('Model year', 2011, 2024, (2011, 2024),
                      help='2011 also includes the few older vehicles when it is the first year selected.')

    selected = ev[ev['Model year'].between(years[0] if years[0] > 2011 else 0, years[1])]
    if county != 'All counties':
        selected = selected[selected['County'] == county]
    if make != 'All makes':
        selected = selected[selected['Make'] == make]
    if kind != 'All types':
        selected = selected[selected['Type'] == kind]

    if selected.empty:
        st.info('No vehicles match these filters.')
    else:
        makes = count_by(selected, ['Make'])
        m1, m2, m3, m4 = st.columns(4)
        m1.metric('Vehicles', f'{len(selected):,}')
        m2.metric('Fully electric', f"{(selected['Type'] == TYPES[0]).mean():.0%}")
        m3.metric('Most common make', makes['Make'].iloc[0].title(), f"{makes['Vehicles'].iloc[0] / len(selected):.0%} of vehicles",
                  delta_color='off', delta_arrow='off')
        m4.metric('Most common city', count_by(selected, ['City'])['City'].iloc[0])

        st.subheader('Vehicles by model year')
        by_year = count_by(selected[selected['Model year'] >= 2011], ['Model year', 'Type'])
        if not by_year.empty:
            show(alt.Chart(by_year).mark_bar(size=22, stroke='white', strokeWidth=2).encode(
                x=alt.X('Model year:O', title='Model year', axis=alt.Axis(labelAngle=0, ticks=False)),
                y=alt.Y('Vehicles:Q', title='Vehicles', axis=alt.Axis(format='~s', tickCount=5, domain=False)),
                color=TYPE_COLOR, order=alt.Order('Type:N'),
                tooltip=['Model year:O', 'Type:N', alt.Tooltip('Vehicles:Q', format=',')]))
        st.caption('Model year 2024 is low because it had only just started when the data was published.')

        left, right = st.columns(2)
        with left:
            if make == 'All makes':
                st.subheader('Top makes')
                top_bars(makes, 'Make')
            else:
                st.subheader(f'Top {make.title()} models')
                top_bars(count_by(selected, ['Model']), 'Model')
        with right:
            st.subheader('Top cities')
            top_bars(count_by(selected, ['City']), 'City')

        with st.expander('Show as a table'):
            st.dataframe(count_by(selected, ['County', 'City', 'Make', 'Model', 'Model year', 'Type']), hide_index=True)

with ranges:
    known = ev[ev['Range'] > 0]
    bev = known[known['Type'] == TYPES[0]]
    r1, r2, r3 = st.columns(3)
    r1.metric('Average range, fully electric', f"{bev['Range'].mean():.0f} miles")
    r2.metric('Average range, plug-in hybrid', f"{known.loc[known['Type'] == TYPES[1], 'Range'].mean():.0f} miles")
    r3.metric('Vehicles with an unknown range', f"{(ev['Range'] == 0).mean():.0%}")
    st.caption('In the data, an unknown range is given as 0. These vehicles are left out here. '
               'Counting them as 0 miles would give a misleading average of 59 miles.')

    left, right = st.columns(2)
    with left:
        st.subheader('Average range of fully electric vehicles')
        by_year = (bev[bev['Model year'].between(2011, 2020)].groupby('Model year')['Range']
                   .agg(Miles='mean', Vehicles='size').reset_index())
        base = alt.Chart(by_year).encode(
            x=alt.X('Model year:O', title='Model year', axis=alt.Axis(labelAngle=0, ticks=False)),
            y=alt.Y('Miles:Q', title='Miles', axis=alt.Axis(tickCount=5, domain=False)),
            tooltip=['Model year:O', alt.Tooltip('Miles:Q', format='.0f'), alt.Tooltip('Vehicles:Q', format=',')])
        ends = alt.FieldOneOfPredicate('Model year', [2011, 2020])
        show(base.mark_line(color=BLUE, strokeWidth=2) + base.mark_point(size=80, filled=True, color=BLUE, opacity=1)
             + base.mark_text(dy=-14, color='#191919').encode(text=alt.Text('Miles:Q', format='.0f')).transform_filter(ends))
        st.caption('Later model years are left out because their range is mostly unknown.')
    with right:
        st.subheader('Models with the longest known range')
        models = (bev.groupby(['Make', 'Model'], observed=True)['Range'].agg(Miles='mean', Vehicles='size')
                  .query('Vehicles >= 100').sort_values('Miles', ascending=False).reset_index())
        models.insert(0, 'Name', models['Make'].str.title() + ' ' + models['Model'].astype(str))
        top_bars(models[['Name', 'Miles', 'Vehicles']], 'Name', 'Miles')
        st.caption('Average in miles, for models with at least 100 vehicles with a known range.')

with forecast:
    st.subheader('Simple growth forecasts were far too high')
    st.write('The forecasts continue the growth up to model year 2023. Newer official data shows that the numbers fell instead.')
    data = make_forecast()
    names = list(data['Series'].unique())
    base = alt.Chart(data).encode(
        x=alt.X('Model year:O', title='Model year', axis=alt.Axis(labelAngle=0, ticks=False)),
        y=alt.Y('Vehicles:Q', title='Vehicles', axis=alt.Axis(format='~s', tickCount=5, domain=False)),
        color=alt.Color('Series:N', scale=alt.Scale(domain=names, range=[BLUE, ORANGE, AQUA, YELLOW]),
                        legend=alt.Legend(title=None, orient='top', columns=2)),
        tooltip=['Series:N', 'Model year:O', alt.Tooltip('Vehicles:Q', format=',')])
    show(base.mark_line(strokeWidth=2) + base.mark_point(size=80, filled=True, opacity=1), 400)

    table = data[data['Model year'].isin([2024, 2025])].pivot(index='Series', columns='Model year', values='Vehicles')
    table.columns = [f'Model year {year}' for year in table.columns]
    st.dataframe(table.loc[names[1:]].style.format('{:,.0f}'))
    st.caption(f'The forecasts use all vehicles. Actual numbers: [official data]({DATA_URL}) of 16 December 2026. '
               'The two versions are not perfectly comparable, because vehicles are added and removed over time.')
