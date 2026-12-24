"""Streamlit demo dashboard for the furniture search project.

The catalog and all three result panels are sample placeholders. Replace the
demo result source with the project's search functions when they are available.
"""

from html import escape
from typing import Any, Sequence

import streamlit as st


SAMPLE_PRODUCTS: list[dict[str, Any]] = [
    {
        "product_id": 1001,
        "name": "Haven Two-Seat Sofa",
        "description": "A compact, softly upholstered sofa imagined for a quiet reading nook.",
        "category": "Sofas",
        "rating": 4.8,
        "image": (
            "https://images.unsplash.com/photo-1555041469-a586c61ea9bc"
            "?auto=format&fit=crop&w=900&q=85"
        ),
    },
    {
        "product_id": 1002,
        "name": "Morrow Lounge Chair",
        "description": "A relaxed accent chair with a curved silhouette and a warm, minimal look.",
        "category": "Chairs",
        "rating": 4.6,
        "image": (
            "https://images.unsplash.com/photo-1567538096630-e0c55bd6374c"
            "?auto=format&fit=crop&w=900&q=85"
        ),
    },
    {
        "product_id": 1003,
        "name": "Alder Round Coffee Table",
        "description": "A simple centerpiece with a generous surface for books and everyday essentials.",
        "category": "Tables",
        "rating": 4.7,
        "image": (
            "https://images.unsplash.com/photo-1499933374294-4584851497cc"
            "?auto=format&fit=crop&w=900&q=85"
        ),
    },
    {
        "product_id": 1004,
        "name": "Rowan Storage Cabinet",
        "description": "A versatile storage piece designed to keep a living space feeling considered.",
        "category": "Storage",
        "rating": 4.5,
        "image": (
            "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0"
            "?auto=format&fit=crop&w=900&q=85"
        ),
    },
]

ALL_CLASSES = "All classes"


def filter_sample_products(
    products: Sequence[dict[str, Any]],
    product_class: str,
    minimum_rating: float,
) -> list[dict[str, Any]]:
    """Filter demo listings while safely handling missing metadata."""
    filtered: list[dict[str, Any]] = []

    for product in products:
        category = str(product.get("category") or "")
        if product_class != ALL_CLASSES and category != product_class:
            continue

        try:
            rating = float(product.get("rating"))
        except (TypeError, ValueError):
            rating = None

        if minimum_rating > 0 and (rating is None or rating < minimum_rating):
            continue
        filtered.append(product)

    return filtered


def render_product_card(product: dict[str, Any]) -> None:
    """Render one clearly identified sample product."""
    with st.container(border=True):
        image_url = product.get("image")
        if image_url:
            st.image(image_url, caption="Sample product image", use_container_width=True)
        else:
            st.markdown('<div class="image-placeholder">Image unavailable</div>', unsafe_allow_html=True)

        name = escape(str(product.get("name") or "Sample furniture item"))
        description = escape(str(product.get("description") or "No sample description available."))
        category = escape(str(product.get("category") or "Uncategorized"))

        st.markdown(f"**{name}**")
        st.markdown(f'<span class="category-tag">{category}</span>', unsafe_allow_html=True)
        st.caption(description)

        try:
            rating = float(product.get("rating"))
        except (TypeError, ValueError):
            rating = None

        if rating is None:
            st.caption("Demo rating: not available")
        else:
            st.caption(f"Demo rating: {rating:.1f} / 5")

        st.caption("Sample placeholder")


def render_method_section(title: str, products: Sequence[dict[str, Any]]) -> None:
    """Render a comparison panel; wire its product source to search later."""
    st.markdown(f"### {title}")
    st.caption("Sample placeholders · not live search results")

    if not products:
        st.info("No sample products match these filters.")
        return

    for product in products:
        render_product_card(product)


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
        .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
        h1, h2, h3 { color: #20332e; }
        h1 { font-family: 'Playfair Display', Georgia, serif; letter-spacing: -0.035em; }
        .eyebrow {
            color: #6b7d73; font-size: .76rem; font-weight: 700;
            letter-spacing: .16em; text-transform: uppercase;
        }
        .hero-copy { color: #6c7771; font-size: 1.05rem; max-width: 680px; }
        .demo-banner {
            background: #edf3ee; border: 1px solid #dce8df; border-radius: 12px;
            color: #405d4d; padding: .8rem 1rem; margin: .9rem 0 1rem;
        }
        .category-tag {
            background: #edf3ee; border-radius: 20px; color: #456151;
            display: inline-block; font-size: .75rem; font-weight: 600;
            padding: .25rem .6rem; margin: .25rem 0 .35rem;
        }
        .image-placeholder {
            align-items: center; background: #edf0eb; border-radius: 10px;
            color: #66736a; display: flex; height: 190px; justify-content: center;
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
            background: #fff; border-color: #e9e7e0 !important; border-radius: 14px;
        }
        @media (max-width: 850px) {
            .block-container { padding: 1.1rem 1rem 2rem; }
            [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .75rem; }
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 100% !important; min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="eyebrow">Thoughtful finds for better living</div>', unsafe_allow_html=True)
    st.title("Furniture Semantic Search")
    st.markdown(
        '<p class="hero-copy">Describe the space you have in mind and explore furniture '
        "across three search approaches.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="demo-banner"><strong>Demo mode:</strong> listings, ratings, and '
        "result panels below are sample placeholders. No live search or evaluation "
        "metrics are connected.</div>",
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
                placeholder="e.g. A small, comfortable couch for a reading corner",
                key="search_query",
                label_visibility="collapsed",
            )
        with button_column:
            search_submitted = st.form_submit_button("Search", use_container_width=True)

    if search_submitted:
        st.session_state["submitted_query"] = st.session_state["search_query"].strip()

    class_options = [ALL_CLASSES] + sorted(
        {
            str(product["category"])
            for product in SAMPLE_PRODUCTS
            if product.get("category")
        }
    )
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
            help="Ratings shown here are sample values for the demo.",
        )
    with filter_columns[2]:
        st.markdown("<div style='height: 1.8rem'></div>", unsafe_allow_html=True)
        st.button("Clear filters", on_click=reset_controls, use_container_width=True)

    query = st.session_state.get("submitted_query", "")
    if query:
        st.caption(f'Query entered: “{escape(query)}” · demo panels are not query-ranked.')

    filtered_products = filter_sample_products(
        SAMPLE_PRODUCTS,
        st.session_state["product_class"],
        st.session_state["minimum_rating"],
    )
    st.markdown("## Search comparison")
    st.caption("Each panel uses the same filtered demo catalog until live search is integrated.")
    comparison_columns = st.columns(3, gap="large")
    method_titles = ("BM25 Search", "Hybrid Search", "Hybrid + Reranking")
    for column, title in zip(comparison_columns, method_titles):
        with column:
            render_method_section(title, filtered_products)

    st.divider()
    st.caption("Furniture Semantic Search · Streamlit demo")


if __name__ == "__main__":
    main()
