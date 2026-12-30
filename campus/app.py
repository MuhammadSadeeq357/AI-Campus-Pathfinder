"""Streamlit dashboard. Run with:  streamlit run app.py"""
import time

import pandas as pd
import streamlit as st

from campus.graph import CampusGraph
from campus.plot import draw_map
from campus.search import AStar, Dijkstra, walking_minutes

st.set_page_config(page_title="AI Campus Pathfinder", layout="wide")
graph = CampusGraph.from_csv()
names = {graph.name(n): n for n in graph.ids}

st.title("AI Campus Pathfinding & Smart Route Optimizer")
with st.sidebar:
    start = names[st.selectbox("Origin", list(names), index=0)]
    goal = names[st.selectbox("Destination", list(names), index=list(names.values()).index("ENG"))]
    algorithm = st.radio("Algorithm", ["A*", "Dijkstra"])
    congestion = st.slider("Crowd level (0 = empty, 100 = peak hour)", 0, 100, 0) / 100
    speed = st.slider("Walking speed (m/s)", 0.8, 2.0, 1.3, 0.1)
    step_free = st.checkbox("Step-free route (avoid stairs)")
    labels = {f"{graph.name(p.source)} - {graph.name(p.target)}": (p.source, p.target)
              for p in graph.paths.itertuples()}
    blocked = [labels[x] for x in st.multiselect("Blocked paths (construction)", list(labels))]
    animate = st.button("Animate route")

conditions = dict(congestion=congestion, step_free=step_free, blocked=blocked)
results = {cls.name: cls(graph).search(start, goal, **conditions) for cls in (AStar, Dijkstra)}
result = results[algorithm]
canvas_col, info_col = st.columns([2, 1])

with info_col:
    if not result.found:
        st.error("No route is available under these conditions.")
    else:
        st.metric("Distance", f"{graph.real_distance(result.route):.0f} m")
        st.metric("Estimated walking time", f"{walking_minutes(result.cost, speed):.1f} min")
        st.subheader("Directions")
        st.markdown("\n".join(f"{i}. {graph.name(n)}" for i, n in enumerate(result.route, 1)))
    st.subheader("Algorithm comparison")
    st.dataframe(pd.DataFrame(
        [{"Algorithm": k, "Nodes explored": len(r.explored),
          "Cost": round(r.cost, 1) if r.found else None} for k, r in results.items()]),
        hide_index=True)

with canvas_col:
    canvas = st.empty()
    if animate and result.found:
        for step in range(len(result.route)):
            canvas.pyplot(draw_map(graph, result.route, blocked, steps=step))
            time.sleep(0.5)
    canvas.pyplot(draw_map(graph, result.route, blocked))

with st.expander("Data: locations, paths and adjacency matrix"):
    st.dataframe(graph.locations, hide_index=True)
    st.dataframe(graph.paths, hide_index=True)
    st.dataframe(pd.DataFrame(graph.adjacency_matrix(**conditions),
                              index=graph.ids, columns=graph.ids).round(0))
