import os
import sys
from datetime import datetime

# Make the src package importable when running via `streamlit run streamlitUI.py`
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from dotenv import load_dotenv
load_dotenv()

import streamlit as st

# Load secrets from Streamlit Cloud (st.secrets) when deployed,
# fall back to .env values already loaded above for local dev
for _key in ["MODEL", "Serper_API_KEY", "AWS_ACCESS_KEY_ID",
             "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]:
    if _key in st.secrets and not os.environ.get(_key):
        os.environ[_key] = st.secrets[_key]
from vacation_planner.crew import VacationPlanner
from vacation_planner.tools.custom_tool import (
    fetch_destination_research,
    fetch_food_research,
    fetch_budget_research,
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Vacation Planner",
    page_icon="✈️",
    layout="wide",
)

# ── Header ───────────────────────────────────────────────────────────────────
st.title("✈️ AI Vacation Planner")
st.markdown(
    "Enter a destination and let AI agents research attractions, food, "
    "itinerary, and budget — all saved as markdown reports."
)
st.divider()

# ── Input ────────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    topic = st.text_input(
        "Vacation Destination",
        placeholder="e.g. Bali, Paris, Kyoto, Rajasthan...",
        label_visibility="visible",
    )
with col2:
    st.write("")  # spacing
    st.write("")
    run_button = st.button(
        "Plan My Vacation",
        type="primary",
        disabled=not bool(topic and topic.strip()),
        use_container_width=True,
    )

# ── Run crew ─────────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

if run_button and topic.strip():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with st.status("Planning your vacation...", expanded=True) as status:

        st.write(f"🔍 Fetching live search data for **{topic}**...")
        destination_research = fetch_destination_research(topic)
        st.write("✅ Destination research fetched.")

        food_research = fetch_food_research(topic)
        st.write("✅ Food & dining research fetched.")

        budget_research = fetch_budget_research(topic)
        st.write("✅ Budget & logistics research fetched.")

        st.write("🤖 Running AI agents — this may take a few minutes...")

        inputs = {
            "topic": topic.strip(),
            "current_year": str(datetime.now().year),
            "destination_research": destination_research,
            "food_research": food_research,
            "budget_research": budget_research,
        }

        try:
            VacationPlanner().crew().kickoff(inputs=inputs)
            status.update(label="Vacation plan ready!", state="complete", expanded=False)
        except Exception as e:
            status.update(label="Something went wrong.", state="error", expanded=True)
            st.exception(e)
            st.stop()

    st.success(f"Your vacation plan for **{topic}** is ready! See the tabs below.")
    st.divider()

    # ── Results tabs ─────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "🏛️ Destinations & Attractions",
        "🍽️ Food & Dining",
        "📅 Day-by-Day Itinerary",
        "💰 Budget & Logistics",
    ])

    output_files = [
        (os.path.join(OUTPUT_DIR, "01_destinations.md"), tab1),
        (os.path.join(OUTPUT_DIR, "02_food_and_dining.md"), tab2),
        (os.path.join(OUTPUT_DIR, "03_itinerary.md"), tab3),
        (os.path.join(OUTPUT_DIR, "04_budget_and_logistics.md"), tab4),
    ]

    for filepath, tab in output_files:
        with tab:
            if os.path.exists(filepath):
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                st.markdown(content, unsafe_allow_html=False)

                st.download_button(
                    label="Download as Markdown",
                    data=content,
                    file_name=os.path.basename(filepath),
                    mime="text/markdown",
                )
            else:
                st.info("Output file was not generated for this section.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("Powered by CrewAI · Amazon Bedrock Nova Pro · Serper Search")
