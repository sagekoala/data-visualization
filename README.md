# Data Visualization — VD, UPC

Projects for the Data Visualization (VD) course at the Universitat
Politècnica de Catalunya (UPC), Barcelona. Spring 2026.

Built with Python, [Vega-Altair](https://altair-viz.github.io/), and
[Streamlit](https://streamlit.io/). Dataset sourced from the
[Simpsons Dataset on Kaggle](https://www.kaggle.com/datasets/prashant111/the-simpsons-dataset/data).

Authors: Brandon Kyle Dukes & Àngela Giribet Bonet

---

## P1 — Simpsons Episodes (`P1-simpsons-episodes/`)

A static explanatory visualization exploring the ratings and viewership
history of The Simpsons across all seasons.

**Questions addressed:**
- How have ratings evolved over time?
- How have viewer numbers evolved over time?
- Is there a correlation between ratings and viewership?
- Are viewer numbers related to the weekday an episode aired?
- Do seasons show any relevant patterns in viewership?

Data was cleaned using OpenRefine. The Colab notebook documents the
full cleaning process so that the raw data can be reproduced to the
clean version step by step. The final multi-view dashboard was
implemented as a Streamlit application.

**To run:**
```bash
cd P1-simpsons-episodes/streamlit
streamlit run BrandonKyleDukes_AngelaGiribetBonet_streamlit.py
```

---

## P2 — Simpsons Scripts (`P2-simpsons-scripts/`)

An interactive visual analytics tool for exploring the dialogue of
The Simpsons — how much each character speaks, how that has changed
across seasons, and how word and sentence counts compare between
characters.

**Questions addressed:**
- Which characters issue the most words, and how are word counts distributed?
- How have word counts per character evolved across seasons?
- How does word distribution compare between two selected characters
  for a chosen season and episode?
- How does sentence count compare across characters?

Cross-interactions are a central feature: selecting a character in any
view updates all other views simultaneously. The final Streamlit
application consolidates all questions into a single dashboard.

**To run:**
```bash
cd P2-simpsons-scripts/streamlit
streamlit run BrandonKyleDukes_AngelaGiribetBonet.py
```

---

## Structure

```
P1-simpsons-episodes/
  colab/          # Colab notebook (cleaning + chart design process)
  data/           # Raw and clean episode data
  streamlit/      # Streamlit app + data
  statement.pdf   # Project instructions

P2-simpsons-scripts/
  colab/          # Colab notebook (chart design process)
  data/           # Raw and clean episode + script lines data
  streamlit/      # Streamlit app + data
  statement.pdf   # Project instructions
```
