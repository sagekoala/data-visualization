import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="The Simpsons · Data Visualization", layout="wide")
st.markdown("#### The Simpsons — Data Visualization Dashboard")
st.caption("Brandon Kyle Dukes & Àngela Giribet Bonet · Data Visualization (MEI) · UPC FIB · April 2026")
st.divider()

@st.cache_data
def load_data():
    df = pd.read_csv('simpsons_episodes_clean.csv')
    df['views'] = df['views'].fillna(df['views'].median())
    return df

df = load_data()
df_season = df.groupby('season', as_index=False).agg(avg_rating=('imdb_rating', 'mean'), avg_viewers=('us_viewers_in_millions', 'mean'))
df_mean = df.groupby("season", as_index=False)["us_viewers_in_millions"].mean().rename(columns={"us_viewers_in_millions": "season_avg"})
df_with_avg = df.merge(df_mean, on="season", how="left")

# Left (heatmap + ridgeline) | Spacer | Right (Q3 + Q2 + Q4)
left_col, spacer, right_col = st.columns([1.2, 0.2, 1])

# LEFT COLUMN
with left_col:
    # Q1: Heatmap
    st.caption("**Q1** · _How have the ratings evolved over time?_")
    chart_heatmap = (
        alt.Chart(df).mark_rect()
        .encode(
            x=alt.X("number_in_season:O", title="Episode Number", axis=alt.Axis(labelAngle=0, labelFontSize=8)),
            y=alt.Y("season:O", title="Season"),
            color=alt.Color("imdb_rating:Q", title="IMDb Rating", scale=alt.Scale(scheme="plasma", reverse=True)),
            tooltip=[alt.Tooltip("season:O", title="Season"), alt.Tooltip("number_in_season:O", title="Episode"),
                     alt.Tooltip("title:N", title="Title"), alt.Tooltip("imdb_rating:Q", title="Rating")]
        )
        .properties(title="Heatmap: IMDb Ratings by Season & Episode", height=380)
    )
    st.altair_chart(chart_heatmap, use_container_width=True)

    # Q5: Ridgeline
    st.caption("**Q5** · _Do the seasons' number of viewers present any relevant pattern?_")
    step = 14
    overlap = 2.0
    ridge_plot = (
        alt.Chart(df).mark_area(interpolate='monotone', fillOpacity=0.8, stroke='white', strokeWidth=0.5)
        .transform_density('us_viewers_in_millions', as_=['us_viewers_in_millions', 'density'], groupby=['season'])
        .encode(
            x=alt.X('us_viewers_in_millions:Q', title='US Viewers (Millions)'),
            y=alt.Y('density:Q', title=None, axis=None, scale=alt.Scale(range=[step, -step * overlap])),
            fill=alt.Fill('season:O', legend=None, scale=alt.Scale(scheme='viridis'))
        )
        .properties(width="container", height=20)
        .facet(row=alt.Row('season:O', title='Season', header=alt.Header(labelAngle=0, labelAlign='right', labelFontSize=7)), bounds='flush', spacing=0)
        .properties(title="Ridgeline: Viewership Distribution by Season")
        .configure_facet(spacing=0).configure_view(stroke=None).configure_title(anchor='start', fontSize=11)
    )
    st.altair_chart(ridge_plot, use_container_width=True)

# Spacer
with spacer:
    st.empty()

# RIGHT COLUMN
with right_col:
    # Q3: Connected Scatterplot
    st.caption("**Q3** · _Is there a correlation between the gradings and the viewers?_")
    path = alt.Chart(df_season).mark_line(strokeWidth=1.5, opacity=0.4, color='gray').encode(
        x=alt.X('avg_rating:Q', title='Avg IMDb Rating', scale=alt.Scale(domain=(6, 9))),
        y=alt.Y('avg_viewers:Q', title='Avg US Viewers (M)'), order='season:O')
    points = alt.Chart(df_season).mark_circle(size=300, stroke='black', strokeWidth=0.5).encode(
        x='avg_rating:Q', y='avg_viewers:Q',
        color=alt.Color('season:O', scale=alt.Scale(scheme='tealblues'), legend=None),
        tooltip=[alt.Tooltip('season:O', title='Season'), alt.Tooltip('avg_rating:Q', title='Avg Rating', format='.2f'), alt.Tooltip('avg_viewers:Q', title='Avg Viewers (M)', format='.2f')])
    labels = alt.Chart(df_season).mark_text(fontSize=9, fontWeight='bold', color='black').encode(
        x='avg_rating:Q', y='avg_viewers:Q', text='season:O')
    chart_q3 = (path + points + labels).properties(title='Connected Scatter: Season Trajectory', height=380)
    st.altair_chart(chart_q3, use_container_width=True)

    # Q2: Viewership Timeline
    st.caption("**Q2** · _How have the viewers evolved over time?_")
    scatter = alt.Chart(df_with_avg).mark_circle(size=35, opacity=0.5, color='#3273a8').encode(
        x=alt.X('season:O', title='Season', axis=alt.Axis(labelAngle=0, labelFontSize=8)),
        y=alt.Y('us_viewers_in_millions:Q', title='US Viewers (M)'),
        tooltip=['title:N', 'season:O', 'us_viewers_in_millions:Q'],
        xOffset='jitter:Q').transform_calculate(jitter='sqrt(-2*log(random()))*cos(2*PI*random())')
    line = alt.Chart(df_mean).mark_line(color='orange', strokeWidth=2.5).encode(x='season:O', y='season_avg:Q')
    dots = alt.Chart(df_mean).mark_point(color='orange', size=50, filled=True).encode(x='season:O', y='season_avg:Q')
    st.altair_chart((scatter + line + dots).properties(title='Viewership Timeline: Episodes & Season Averages', height=300), use_container_width=True)

    # Q4: Weekday (chronological order)
    st.caption("**Q4** · _Are viewers related to the weekday aired?_")
    day_order = ['Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Sunday']
    strip = alt.Chart(df).mark_circle(size=20, opacity=0.35, color='gray').encode(
        x=alt.X('air_weekday:O', sort=day_order, title='Day Aired', axis=alt.Axis(labelAngle=0, labelFontSize=8)),
        y=alt.Y('us_viewers_in_millions:Q', title='US Viewers (M)'),
        tooltip=[alt.Tooltip('title:N', title='Episode'), alt.Tooltip('us_viewers_in_millions:Q', title='Viewers (M)', format='.1f')],
        xOffset='jitter:Q').transform_calculate(jitter='sqrt(-2*log(random()))*cos(2*PI*random())')
    bars = alt.Chart(df).mark_bar(opacity=0.25, color='steelblue', size=60).encode(
        x=alt.X('air_weekday:O', sort=day_order), y=alt.Y('mean(us_viewers_in_millions):Q'))
    tick = alt.Chart(df).mark_tick(color='steelblue', thickness=3, size=50).encode(
        x=alt.X('air_weekday:O', sort=day_order), y=alt.Y('mean(us_viewers_in_millions):Q'))
    count = alt.Chart(df).mark_text(dy=-8, fontSize=12, color='steelblue', fontWeight='bold').encode(
        x=alt.X('air_weekday:O', sort=day_order), y=alt.Y('max(us_viewers_in_millions):Q'), text='count():Q')
    st.altair_chart((bars + strip + tick + count).properties(title='Viewership by Day of Week', height=300), use_container_width=True)