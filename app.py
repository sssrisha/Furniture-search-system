"""Streamlit comparison dashboard for the WANDS Furniture Semantic Search System."""

from html import escape
import time
from typing import Any, Callable, Sequence

import pandas as pd
import streamlit as st

from data import load_products

ALL_CLASSES = "All classes"
TOP_K_DISPLAY = 10
FILTER_POOL_K = 50
DESCRIPTION_PREVIEW_LEN = 220


@st.cache_resource(show_spinner="Loading WANDS product catalog...")
def get_catalog() -> tuple[dict[int, dict[str, Any]], list[str]]:
    """Load the real WANDS catalog once and index it by integer product_id."""
    products_df = load_products()
    catalog: dict[int, dict[str, Any]] = {}
    classes: set[str] = set()

    for _, row in products_df.iterrows():
        raw_id = row.get("product_id")
        if pd.isna(raw_id):
            continue
        try:
            product_id = int(raw_id)
        except (TypeError, ValueError):
            continue

        product_class = (
            "" if pd.isna(row.get("product_class")) else str(row["product_class"]).strip()
        )
        if product_class:
            classes.add(product_class)

        raw_rating = row.get("average_rating")
        try:
            rating = None if pd.isna(raw_rating) else float(raw_rating)
        except (TypeError, ValueError):
            rating = None

        raw_count = row.get("rating_count")
        try:
            rating_count = None if pd.isna(raw_count) else int(float(raw_count))
        except (TypeError, ValueError):
            rating_count = None

        name = "" if pd.isna(row.get("product_name")) else str(row["product_name"]).strip()
        description = (
            ""
            if pd.isna(row.get("product_description"))
            else str(row["product_description"]).strip()
        )

        catalog[product_id] = {
            "product_id": product_id,
            "product_name": name or f"Product #{product_id}",
            "product_description": description,
            "product_class": product_class,
            "average_rating": rating,
            "rating_count": rating_count,
        }

    return catalog, sorted(classes)


@st.cache_resource(show_spinner=False)
def _load_bm25_fn() -> Callable[[str, int], list[int]]:
    from bm25 import bm25_search

    return bm25_search


@st.cache_resource(show_spinner=False)
def _load_dense_fn() -> Callable[[str, int], list[int]]:
    from dense import dense_search

    return dense_search


@st.cache_resource(show_spinner=False)
def _load_hybrid_fn() -> Callable[[str, int], list[int]]:
    from hybrid import hybrid_search

    return hybrid_search


@st.cache_resource(show_spinner=False)
def _load_rerank_fn() -> Callable[[str, int], list[int]]:
    from rerank import rerank_search

    return rerank_search


def run_search_method(
    loader: Callable[[], Callable[[str, int], list[int]]],
    query: str,
    k: int,
) -> tuple[list[int], float | None, str | None]:
    """Execute one search method and measure wall-clock latency."""
    try:
        search_fn = loader()
        start = time.perf_counter()
        result_ids = search_fn(query, k)
        latency_ms = (time.perf_counter() - start) * 1000.0
        return [int(pid) for pid in result_ids], latency_ms, None
    except Exception as exc:
        return [], None, str(exc)


def filter_ranked_products(
    ranked_ids: Sequence[int],
    catalog: dict[int, dict[str, Any]],
    product_class: str,
    minimum_rating: float,
    limit: int = TOP_K_DISPLAY,
) -> list[tuple[int, dict[str, Any]]]:
    """Filter ranked product IDs by class and minimum rating, preserving original rank."""
    matched: list[tuple[int, dict[str, Any]]] = []
    for rank, product_id in enumerate(ranked_ids, start=1):
        product = catalog.get(int(product_id))
        if product is None:
            continue

        if product_class != ALL_CLASSES and product["product_class"] != product_class:
            continue

        rating = product["average_rating"]
        if minimum_rating > 0 and (rating is None or rating < minimum_rating):
            continue

        matched.append((rank, product))
        if len(matched) >= limit:
            break

    return matched


def _truncate_description(text: str, max_len: int = DESCRIPTION_PREVIEW_LEN) -> str:
    if not text:
        return "No description available."
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1].rsplit(" ", 1)[0] + "…"


def render_product_card(rank: int, product: dict[str, Any]) -> None:
    """Render one real WANDS product card with rank, class, rating, and description."""
    with st.container(border=True):
        name = escape(product["product_name"])
        category = escape(product["product_class"] or "Unclassified")
        description = escape(_truncate_description(product["product_description"]))
        product_id = product["product_id"]

        st.markdown(
            f'<div class="rank-row">'
            f'<span class="rank-badge">#{rank}</span>'
            f'<span class="product-id">ID {product_id}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
        st.markdown(f"**{name}**")
        st.markdown(f'<span class="category-tag">{category}</span>', unsafe_allow_html=True)
        st.caption(description)

        rating = product["average_rating"]
        rating_count = product["rating_count"]
        if rating is None:
            st.caption("Average rating: unavailable")
        elif rating_count is not None and rating_count > 0:
            st.caption(f"★ {rating:.2f} / 5 ({rating_count:,} ratings)")
        else:
            st.caption(f"★ {rating:.2f} / 5")


def render_method_section(
    title: str,
    subtitle: str,
    ranked_ids: Sequence[int],
    latency_ms: float | None,
    error: str | None,
    catalog: dict[int, dict[str, Any]],
    product_class: str,
    minimum_rating: float,
) -> None:
    """Render one search method comparison column."""
    st.markdown(f"### {title}")
    if latency_ms is not None:
        st.caption(f"{subtitle} · {latency_ms:.0f} ms")
    else:
        st.caption(subtitle)

    if error:
        st.error(f"Unavailable: {error}")
        return

    filtered = filter_ranked_products(
        ranked_ids,
        catalog,
        product_class,
        minimum_rating,
        limit=TOP_K_DISPLAY,
    )
    if not filtered:
        st.info("No matching products found for these filters.")
        return

    for rank, product in filtered:
        render_product_card(rank, product)


def reset_controls() -> None:
    st.session_state["product_class"] = ALL_CLASSES
    st.session_state["minimum_rating"] = 0.0
    st.session_state["search_query"] = ""
    st.session_state["submitted_query"] = ""


def main() -> None:
    st.set_page_config(
        page_title="Furniture Semantic Search",
        page_icon="🛋️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
        :root { color-scheme: light; }
        .stApp {
            background: linear-gradient(180deg, #f7f5f0 0%, #fbfaf7 420px, #fbfaf7 100%);
            color: #202c29;
            font-family: 'DM Sans', sans-serif;
        }
        .block-container { max-width: 1560px; padding-top: 2rem; padding-bottom: 3rem; }
        h1, h2, h3 { color: #20332e; }
        h1 { font-family: 'Playfair Display', Georgia, serif; letter-spacing: -0.035em; }
        .eyebrow {
            color: #6b7d73; font-size: .76rem; font-weight: 700;
            letter-spacing: .16em; text-transform: uppercase;
        }
        .hero-copy { color: #56635d; font-size: 1.05rem; max-width: 760px; }
        .live-banner {
            background: #edf3ee; border: 1px solid #d4e3d7; border-radius: 12px;
            color: #2c4a3a; padding: .8rem 1rem; margin: .9rem 0 1rem;
        }
        .rank-row {
            display: flex; align-items: center; justify-content: space-between;
            margin-bottom: .35rem;
        }
        .rank-badge {
            background: #29483b; color: #fff; border-radius: 999px;
            font-size: .74rem; font-weight: 700; padding: .16rem .58rem;
        }
        .product-id {
            color: #6c7771; font-size: .72rem; font-weight: 500;
        }
        .category-tag {
            background: #edf3ee; border-radius: 20px; color: #365243;
            display: inline-block; font-size: .74rem; font-weight: 600;
            padding: .22rem .58rem; margin: .2rem 0 .35rem;
        }
        [data-testid="stForm"] {
            background: #fff; border: 1px solid #e9e7e0; border-radius: 16px;
            padding: .75rem; box-shadow: 0 8px 28px rgba(35, 49, 43, .06);
        }
        [data-testid="stFormSubmitButton"] button, button[kind="primary"] {
            background: #29483b; border: 0; border-radius: 10px; color: #fff;
            min-height: 2.8rem;
        }
        [data-testid="stFormSubmitButton"] button:hover, button[kind="primary"]:hover {
            background: #20392f; color: #fff;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #fff; border-color: #e4e1d8 !important; border-radius: 14px;
        }
        [data-testid="stCaptionContainer"] { color: #525f59; }
        @media (max-width: 1100px) {
            .block-container { padding: 1.1rem 1rem 2rem; }
            [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .75rem; }
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 48% !important; min-width: 48% !important;
            }
        }
        @media (max-width: 700px) {
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 100% !important; min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="eyebrow">WANDS Furniture Catalog · 42,994 Products</div>', unsafe_allow_html=True)
    st.title("Furniture Semantic Search")
    st.markdown(
        '<p class="hero-copy">Compare lexical retrieval, dense vector search, hybrid reciprocal rank fusion, '
        "and cross-encoder reranking side by side on the real WANDS catalog.</p>",
        unsafe_allow_html=True,
    )

    try:
        catalog, classes = get_catalog()
    except Exception as exc:
        st.error(f"Could not load WANDS dataset from data/: {exc}")
        return

    st.markdown(
        f'<div class="live-banner"><strong>Live search connected:</strong> '
        f"showing real WANDS products ({len(catalog):,} indexed items, {len(classes):,} product classes).</div>",
        unsafe_allow_html=True,
    )

    st.session_state.setdefault("product_class", ALL_CLASSES)
    st.session_state.setdefault("minimum_rating", 0.0)
    st.session_state.setdefault("search_query", "")
    st.session_state.setdefault("submitted_query", "")

    with st.form("furniture_search", clear_on_submit=False):
        search_column, button_column = st.columns([5, 1])
        with search_column:
            st.text_input(
                "Search furniture",
                placeholder="e.g. small couch for a reading corner",
                key="search_query",
                label_visibility="collapsed",
            )
        with button_column:
            search_submitted = st.form_submit_button("Search", use_container_width=True)

    if search_submitted:
        st.session_state["submitted_query"] = st.session_state["search_query"].strip()

    class_options = [ALL_CLASSES] + classes
    filter_columns = st.columns([2, 3, 1])
    with filter_columns[0]:
        st.selectbox("Product class", class_options, key="product_class")
    with filter_columns[1]:
        st.slider(
            "Minimum rating",
            min_value=0.0,
            max_value=5.0,
            step=0.5,
            key="minimum_rating",
            help="Filters live WANDS results by actual average_rating.",
        )
    with filter_columns[2]:
        st.markdown("<div style='height: 1.8rem'></div>", unsafe_allow_html=True)
        st.button("Clear filters", on_click=reset_controls, use_container_width=True)

    query = st.session_state.get("submitted_query", "").strip()
    selected_class = st.session_state["product_class"]
    min_rating = st.session_state["minimum_rating"]

    if not query:
        st.info("Enter a furniture search query above to compare BM25, Dense, Hybrid, and Reranked results.")
        return

    pool_k = FILTER_POOL_K if (selected_class != ALL_CLASSES or min_rating > 0) else TOP_K_DISPLAY
    st.markdown("## Search comparison")
    st.caption(
        f'Results for “{query}” · showing up to {TOP_K_DISPLAY} items per method '
        f"(candidate pool: {pool_k})"
    )

    methods = (
        ("BM25", "Lexical keyword scoring", _load_bm25_fn),
        ("Dense Search", "Semantic BGE-small + Qdrant", _load_dense_fn),
        ("Hybrid Search", "Reciprocal rank fusion", _load_hybrid_fn),
        ("Hybrid + Cross-Encoder Reranking", "ms-marco-MiniLM-L-6-v2", _load_rerank_fn),
    )

    comparison_columns = st.columns(4, gap="medium")
    for column, (title, subtitle, loader) in zip(comparison_columns, methods):
        with column:
            with st.spinner(f"Running {title}..."):
                ranked_ids, latency_ms, error = run_search_method(loader, query, pool_k)
            render_method_section(
                title=title,
                subtitle=subtitle,
                ranked_ids=ranked_ids,
                latency_ms=latency_ms,
                error=error,
                catalog=catalog,
                product_class=selected_class,
                minimum_rating=min_rating,
            )

    st.divider()
    st.caption("Furniture Semantic Search · WANDS dataset · Live comparison dashboard")


if __name__ == "__main__":
    main()
