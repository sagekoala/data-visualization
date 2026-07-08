import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="The Simpsons · Dialogue Explorer",
    layout="wide"
)

st.markdown(
    """
    <style>
    .block-container {
        max-width: 100vw;
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 2rem;
        padding-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

alt.data_transformers.enable("default", max_rows=None)

st.markdown("#### The Simpsons — Dialogue Visualization Dashboard")
st.caption("Brandon Kyle Dukes & Àngela Giribet Bonet · Data Visualization · UPC FIB · 2026")
st.divider()


@st.cache_data
def load_data():
    scripts = pd.read_csv("simpsons_script_lines_CLEAN.csv")
    episodes = pd.read_csv("simpsons_episodes_P1_CLEAN.csv")
    return scripts, episodes


scripts, episodes = load_data()
scripts = scripts[scripts["word_count"] < 1000].dropna(subset=["raw_character_text"])

df = scripts.merge(
    episodes[["id", "season", "number_in_season", "number_in_series", "title", "imdb_rating", "us_viewers_in_millions"]],
    left_on="episode_id",
    right_on="id",
    suffixes=("", "_ep")
)

top15_names = df.groupby("raw_character_text")["word_count"].sum().nlargest(15).index.tolist()
df_top = df[df["raw_character_text"].isin(top15_names)].copy()

agg_char = df_top.groupby("raw_character_text", as_index=False).agg(
    total_words=("word_count", "sum"),
    total_sentences=("sentence_count", "sum"),
    dialogue_lines=("id", "count"),
    mean_words=("word_count", "mean"),
    median_words=("word_count", "median"),
    mean_sentences=("sentence_count", "mean")
)

df_season = df_top.groupby(["raw_character_text", "season"], as_index=False).agg(
    total_words=("word_count", "sum"),
    total_sentences=("sentence_count", "sum"),
    dialogue_lines=("id", "count")
)

df_ep = df_top.groupby(["raw_character_text", "season", "number_in_season", "number_in_series", "title"], as_index=False).agg(
    total_words=("word_count", "sum"),
    total_sentences=("sentence_count", "sum"),
    dialogue_lines=("id", "count")
)

df_ep_total = df_top.groupby(["season", "number_in_season", "number_in_series", "title"], as_index=False).agg(
    total_words=("word_count", "sum"),
    total_sentences=("sentence_count", "sum"),
    dialogue_lines=("id", "count")
)

q1_order = agg_char.sort_values("total_words", ascending=False)["raw_character_text"].tolist()
q5_order = agg_char.sort_values("total_sentences", ascending=False)["raw_character_text"].tolist()
color_scale = alt.Scale(domain=top15_names, scheme="tableau20")


# Global selectors
char_selector = alt.selection_point(
    fields=["raw_character_text"],
    name="character",
    toggle=True,
    value=[{"raw_character_text": "Homer Simpson"}, {"raw_character_text": "Bart Simpson"}]
)

shared_season_sel = alt.selection_point(
    fields=["season"],
    name="shared_season",
    empty=False,
    value=[{"season": 1}]
)

shared_episode_sel = alt.selection_point(
    fields=["number_in_season"],
    name="shared_episode",
    empty=False,
    value=[{"number_in_season": 1}]
)

color_cond = alt.condition(char_selector, alt.Color("raw_character_text:N", scale=color_scale, legend=None), alt.value("#d9d9d9"))
opacity_cond = alt.condition(char_selector, alt.value(0.9), alt.value(0.2))


# LEFT COLUMN

q3_season_bar = alt.Chart(df_ep_total).mark_bar().encode(
    x=alt.X("season:O", title="Season", axis=alt.Axis(labelAngle=0, labelOverlap=False, labelFontSize=10.5), scale=alt.Scale(padding=0)),
    y=alt.Y("sum(total_words):Q", axis=None),
    color=alt.condition(shared_season_sel, alt.value("#4c78a8"), alt.value("#d9d9d9")),
    tooltip=["season:O", "sum(total_words):Q"]
).add_params(shared_season_sel).properties(width=350, height=160, title="1. Select Season")

q3_episode_bar = alt.Chart(df_ep_total).mark_bar().encode(
    x=alt.X("number_in_season:O", title="Episode", axis=alt.Axis(labelAngle=0, labelOverlap=False, labelFontSize=11), scale=alt.Scale(padding=0)),
    y=alt.Y("total_words:Q", axis=None),
    color=alt.condition(shared_episode_sel, alt.value("#f58518"), alt.value("#d9d9d9")),
    tooltip=["season:O", "number_in_season:O", "title:N", "total_words:Q"]
).transform_filter(shared_season_sel).add_params(shared_episode_sel).properties(width=280, height=160, title="2. Select Episode")

char_list_base = alt.Chart(agg_char).encode(
    y=alt.Y("raw_character_text:N", axis=None, sort=q1_order)
)
char_list_circles = char_list_base.mark_circle(size=180, opacity=1).encode(
    x=alt.value(10),
    color=alt.condition(char_selector, alt.Color("raw_character_text:N", scale=color_scale, legend=None), alt.value("#d9d9d9"))
)
char_list_text = char_list_base.mark_text(align="left", dx=15, fontSize=12, fontWeight="bold").encode(
    x=alt.value(10),
    text="raw_character_text:N",
    color=alt.condition(char_selector, alt.value("black"), alt.value("#b0b0b0"))
)
char_list = (char_list_circles + char_list_text).add_params(char_selector).properties(
    width=130, height=260, title=alt.TitleParams(text="3. Characters", subtitle="Shift+click")
)

q3_selectors = alt.hconcat(q3_season_bar, q3_episode_bar, char_list, spacing=10)

q3_heatmap = alt.Chart(df_ep).mark_rect().encode(
    x=alt.X("number_in_season:O", title="Episode", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("raw_character_text:N", title=None, sort=q1_order, axis=alt.Axis(orient="right", labelFontSize=10, labelOverlap=False)),
    color=alt.Color("total_words:Q", scale=alt.Scale(scheme="blues", domain=[0, int(df_ep["total_words"].max())]), legend=alt.Legend(title="Words", orient="top")),
    stroke=alt.condition(char_selector, alt.value("black"), alt.value(None)),
    strokeWidth=alt.condition(char_selector, alt.value(1.5), alt.value(0)),
    opacity=opacity_cond,
    tooltip=["raw_character_text:N", "season:O", "number_in_season:O", "total_words:Q"]
).transform_filter(shared_season_sel).add_params(char_selector).properties(width=680, height=350, title="Character Heatmap")

q3_trend = alt.Chart(df_ep).mark_line(point=True).encode(
    x=alt.X("number_in_season:O", title="Episode", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("total_words:Q", title="Words per episode", axis=alt.Axis(orient="right")),
    color=alt.Color("raw_character_text:N", scale=color_scale, legend=None),
    strokeWidth=alt.value(2.5)
).transform_filter(shared_season_sel).transform_filter(char_selector).properties(width=680, height=180, title="Selected-pair trend")

left_column = alt.vconcat(
    q3_selectors,
    q3_heatmap,
    q3_trend,
    spacing=20
).properties(
    title=alt.TitleParams(text="Q3 — Heatmap overview with linked pair comparison", subtitle="Select a season, then an episode. Shift+click characters to compare.")
)


# RIGHT COLUMN

df_q4_hist = df_top[df_top["word_count"] <= 70].copy()
df_q4_hist["word_bin_start"] = (df_q4_hist["word_count"] // 5) * 5
df_q4_hist["word_bin_label"] = df_q4_hist["word_bin_start"].astype(int).astype(str) + "-" + (df_q4_hist["word_bin_start"] + 5).astype(int).astype(str)
df_q4_hist_counts = df_q4_hist.groupby(["raw_character_text", "season", "number_in_season", "word_bin_start", "word_bin_label"], as_index=False).size().rename(columns={"size": "dialogue_lines"})

q4_lollipop_base = alt.Chart(df_ep).transform_filter(shared_season_sel).transform_filter(shared_episode_sel)

q4_line = q4_lollipop_base.mark_rule(strokeWidth=2).encode(
    x=alt.X("total_words:Q", title="Words", scale=alt.Scale(domain=[0, 1700])),
    x2=alt.value(0),
    y=alt.Y("raw_character_text:N", title=None, sort=q1_order, axis=alt.Axis(labelFontSize=11, labelOverlap=False)),
    color=color_cond, opacity=opacity_cond
)
q4_point = q4_lollipop_base.mark_point(filled=True, size=150).encode(
    x=alt.X("total_words:Q"), y=alt.Y("raw_character_text:N", sort=q1_order),
    color=color_cond, opacity=opacity_cond,
    tooltip=["raw_character_text:N", "season:O", "number_in_season:O", "total_words:Q"]
)
q4_label = q4_lollipop_base.mark_text(align="left", dx=8, fontSize=13).encode(
    x=alt.X("total_words:Q"),
    y=alt.Y("raw_character_text:N", sort=q1_order),
    text=alt.Text("total_words:Q", format=","),
    color=alt.condition(char_selector, alt.value("black"), alt.value("#999999")),
    opacity=alt.condition(char_selector, alt.value(1), alt.value(0.45))
)

q4_lollipop = (q4_line + q4_point + q4_label).add_params(char_selector).properties(width=410, height=260, title="Concrete Episode Words")

q4_hist = alt.Chart(df_q4_hist_counts).mark_bar(opacity=0.85).encode(
    x=alt.X("word_bin_start:O", title="Words per dialogue line", scale=alt.Scale(domain=list(range(0, 70, 5))), axis=alt.Axis(labelExpr="datum.value + '-' + (datum.value + 5)", labelAngle=0)),
    xOffset=alt.XOffset("raw_character_text:N"),
    y=alt.Y("dialogue_lines:Q", title="Lines", scale=alt.Scale(domain=[0, 70])),
    color=alt.Color("raw_character_text:N", scale=color_scale, legend=None),
    tooltip=[
        alt.Tooltip("raw_character_text:N", title="Character"),
        alt.Tooltip("word_bin_label:N", title="Words per line"),
        alt.Tooltip("dialogue_lines:Q", title="Lines")
    ]
).transform_filter(shared_season_sel).transform_filter(shared_episode_sel).transform_filter(char_selector).properties(width=410, height=260, title="Distribution")

q4_row = alt.hconcat(q4_lollipop, q4_hist, spacing=20).properties(
    title=alt.TitleParams(text="Q4 — Concrete episode comparison", subtitle="Compare two characters inside one concrete episode.")
)

q1_bar = alt.Chart(agg_char).mark_bar().encode(
    x=alt.X("total_words:Q", title="Total words spoken", axis=alt.Axis(format="~s")),
    y=alt.Y("raw_character_text:N", title=None, sort=q1_order, axis=alt.Axis(labelFontSize=11, labelOverlap=False)),
    color=color_cond, opacity=opacity_cond,
    tooltip=["raw_character_text:N", alt.Tooltip("total_words:Q", format=",")]
).add_params(char_selector).properties(width=410, height=260, title="Most spoken words")

q1_box = alt.Chart(df_top).mark_boxplot(extent=1.5, size=11, outliers=False).encode(
    x=alt.X("word_count:Q", title="Words per dialogue line", scale=alt.Scale(domain=[0, 70])),
    y=alt.Y("raw_character_text:N", title=None, sort=q1_order, axis=alt.Axis(labels=False, ticks=False, domain=False)),
    color=color_cond, opacity=opacity_cond
).transform_filter("datum.word_count <= 70").properties(width=410, height=260, title="Dialogue line-length")

q1_row = alt.hconcat(q1_bar, q1_box, spacing=20).properties(
    title=alt.TitleParams(text="Q1 — Word volume and distribution", subtitle="Which characters issue more words, and how are word counts distributed?")
)

q5_total_sentences_domain = [0, int(agg_char["total_sentences"].max() * 1.25)]

q5_lollipop_base = alt.Chart(agg_char)
q5_line = q5_lollipop_base.mark_rule(strokeWidth=2).encode(
    x=alt.X("total_sentences:Q", title="Sentences", scale=alt.Scale(domain=q5_total_sentences_domain), axis=alt.Axis(format="~s")), x2=alt.value(0),
    y=alt.Y("raw_character_text:N", title=None, sort=q5_order, axis=alt.Axis(labelFontSize=11, labelOverlap=False)),
    color=color_cond, opacity=opacity_cond
)
q5_point = q5_lollipop_base.mark_point(filled=True, size=100).encode(
    x=alt.X("total_sentences:Q"), y=alt.Y("raw_character_text:N", sort=q5_order),
    color=color_cond, opacity=opacity_cond, tooltip=["raw_character_text:N", "total_sentences:Q"]
)
q5_label = q5_lollipop_base.mark_text(align="left", dx=8, fontSize=13).encode(
    x=alt.X("total_sentences:Q"),
    y=alt.Y("raw_character_text:N", sort=q5_order),
    text=alt.Text("total_sentences:Q", format=","),
    color=alt.condition(char_selector, alt.value("black"), alt.value("#999999")),
    opacity=alt.condition(char_selector, alt.value(1), alt.value(0.45))
)

q5_lollipop = (q5_line + q5_point + q5_label).add_params(char_selector).properties(width=410, height=260, title="Most spoken sentences")

q5_hist = alt.Chart(df_ep).mark_bar(opacity=0.85).encode(
    x=alt.X("total_sentences:Q", bin=alt.Bin(step=10), title="Sentences per episode"),
    xOffset=alt.XOffset("raw_character_text:N"),
    y=alt.Y("count():Q", title="Episodes"),
    color=alt.Color("raw_character_text:N", scale=color_scale, legend=None),
    tooltip=[
        alt.Tooltip("raw_character_text:N", title="Character"),
        alt.Tooltip("total_sentences:Q", bin=alt.Bin(step=10), title="Sentences/episode"),
        alt.Tooltip("count():Q", title="Episodes")
    ]
).transform_filter(char_selector).properties(width=410, height=260, title="Sentence distribution")

q5_row = alt.hconcat(q5_lollipop, q5_hist, spacing=20).properties(
    title=alt.TitleParams(text="Q5 — Sentence volume and episode distribution", subtitle="Answer Q1 again, but with sentences instead of words.")
)

right_column = alt.vconcat(
    q4_row,
    q1_row,
    q5_row,
    spacing=35
)


# BOTTOM ROW: Q2

q2_heatmap = alt.Chart(df_season).mark_rect().encode(
    x=alt.X("season:O", title="Season", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("raw_character_text:N", title=None, sort=alt.EncodingSortField(field="total_words", op="sum", order="descending"), axis=alt.Axis(orient="right", labelFontSize=10, labelOverlap=False)),
    color=alt.Color("total_words:Q", scale=alt.Scale(scheme="blues", domain=[0, int(df_season["total_words"].max())]), legend=alt.Legend(title="Words", orient="top")),
    opacity=opacity_cond,
    tooltip=["raw_character_text:N", "season:O", "total_words:Q"]
).add_params(char_selector).properties(width=700, height=270, title="Evolution Heatmap")

q2_trend = alt.Chart(df_season).mark_line(point=True).encode(
    x=alt.X("season:O", title="Season", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("total_words:Q", title="Total words", axis=alt.Axis(orient="right")),
    color=alt.Color("raw_character_text:N", scale=color_scale, legend=alt.Legend(title="Characters", orient="right")),
    tooltip=["raw_character_text:N", "season:O", "total_words:Q"]
).transform_filter(char_selector).properties(width=700, height=270, title="Selected Character Trend")

bottom_row = alt.hconcat(
    q2_heatmap,
    q2_trend,
    spacing=35
).properties(
    title=alt.TitleParams(text="Q2 — Word evolution across seasons", subtitle="How have word numbers evolved across seasons? (Shift+click characters above)")
)


# Final Layout

top_section = alt.hconcat(left_column, right_column, spacing=35)

mega_dashboard = alt.vconcat(
    top_section,
    bottom_row,
    spacing=20
).resolve_scale(color="shared").configure_view(strokeWidth=0).configure_scale(bandPaddingOuter=0)

st.altair_chart(mega_dashboard, use_container_width=True)