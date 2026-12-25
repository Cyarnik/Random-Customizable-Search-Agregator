from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
import streamlit as st

# Helper function to render Icons8 icons cleanly
def icon_html(icon_name, size=24, style="fluency"):
    url = f"https://icons8.com{style}/{size}/{icon_name}.png"
    return f'<img src="{url}" width="{size}" height="{size}" style="vertical-align: middle; margin-right: 10px; margin-bottom: 4px;">'

# 1. Page configuration
st.set_page_config(
    page_title="Material Search Aggregator",
    page_icon="https://icons8.com",
    layout="wide"
)

# 2. Custom Material Design 3 (Material You) CSS Theme
st.markdown("""
<style>
    @import url('https://googleapis.com');

    /* Global Background & Typography */
    html, body, [class*="css"], .stApp {
        font-family: 'Roboto', sans-serif !important;
        background-color: #141218 !important;
        color: #E6E0E9 !important;
    }

    /* Sidebar Surface */
    [data-testid="stSidebar"] {
        background-color: #1D1B20 !important;
        border-right: 1px solid #2B2930;
    }

    /* Material Input Field */
    .stTextInput input {
        background-color: #2B2930 !important;
        color: #E6E0E9 !important;
        border: 1px solid #49454F !important;
        border-radius: 16px !important;
        padding: 14px 18px !important;
        font-size: 16px !important;
        transition: all 0.2s ease;
    }
    .stTextInput input:focus {
        border-color: #D0BCFF !important;
        box-shadow: 0 0 0 2px rgba(208, 188, 255, 0.25) !important;
    }

    /* Selectbox & Multiselect */
    [data-baseweb="select"] > div {
        background-color: #2B2930 !important;
        border-color: #49454F !important;
        border-radius: 12px !important;
    }

    /* Material Pill Button */
    .stButton > button {
        background-color: #D0BCFF !important;
        color: #381E72 !important;
        border: none !important;
        border-radius: 24px !important;
        padding: 10px 28px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        letter-spacing: 0.3px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #EADDFF !important;
        box-shadow: 0 4px 12px rgba(208, 188, 255, 0.35);
        transform: translateY(-1px);
    }

    /* Material Elevated Result Card */
    .material-card {
        background-color: #1D1B20;
        border: 1px solid #36343B;
        border-radius: 20px;
        padding: 20px 24px;
        margin-bottom: 16px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.25);
        transition: border-color 0.2s ease, transform 0.15s ease;
    }
    .material-card:hover {
        border-color: #D0BCFF;
        transform: translateY(-2px);
    }
    .material-card-title {
        font-size: 19px;
        font-weight: 500;
        color: #D0BCFF !important;
        text-decoration: none;
        display: inline-block;
        margin-bottom: 6px;
    }
    .material-card-title:hover {
        text-decoration: underline;
    }
    .material-card-url {
        font-size: 12px;
        color: #938F99;
        margin-bottom: 10px;
        word-break: break-all;
    }
    .material-card-body {
        font-size: 14.5px;
        color: #CAC4D0;
        line-height: 1.5;
    }

    /* Material Chips (Source Badges) */
    .material-chip {
        display: inline-block;
        background-color: #4A4458;
        color: #E8DEF8;
        font-size: 12px;
        font-weight: 500;
        padding: 3px 12px;
        border-radius: 8px;
        margin-left: 8px;
        vertical-align: middle;
    }
</style>
""", unsafe_allow_html=True)

# Header with working Icons8 logo
st.markdown(
    f"<h1 style='font-weight: 500; letter-spacing: -0.5px;'>{icon_html('search', 40)} Custom Search Aggregator</h1>",
    unsafe_allow_html=True
)
st.caption("Material Design 3 • Search across specific platforms and merge engine results.")

# 3. Platform routing presets
MODES = {
    "All Web (No filters)": "",
    "Steam (Games, guides, discussions)": "site:steampowered.com OR site:steamcommunity.com",
    "Fandom (Game & movie wikis)": "site:fandom.com",
    "Reddit (Forums & threads)": "site:reddit.com",
    "Wikipedia (EN + Global)": "site:wikipedia.org",
    "GitHub (Code & repositories)": "site:github.com",
}

# 4. Sidebar settings
with st.sidebar:
    st.markdown(
        f"<h3 style='font-weight: 500;'>{icon_html('settings', 24)} Routing Settings</h3>",
        unsafe_allow_html=True
    )
    
    selected_mode = st.selectbox(
        "Target platform (Where to search?)",
        options=list(MODES.keys())
    )
    
    engines = st.multiselect(
        "Search engines (Who searches?)",
        options=["DuckDuckGo", "Bing", "Brave", "Mojeek"],
        default=["DuckDuckGo", "Bing"],
        help="Selected engines will be queried simultaneously, and duplicate links will be merged."
    )
    
    max_res = st.slider("Results per engine", min_value=3, max_value=15, value=5)

    st.divider()
    st.markdown(
        f"<small style='color: #938F99;'>{icon_html('star', 16)} Icons by <a href='https://icons8.com' target='_blank' style='color: #D0BCFF;'>Icons8</a></small>",
        unsafe_allow_html=True
    )

# 5. Search input field
query = st.text_input("Enter your query:", placeholder="e.g., hollow knight lore or python parser")

# 6. Query function
def fetch_from_engine(engine_name, final_query, limit):
    results = []
    try:
        backend = engine_name.lower()
        raw_data = DDGS().text(final_query, backend=backend, max_results=limit)
        
        for item in raw_data:
            results.append({
                "title": item.get("title", "No title"),
                "href": item.get("href", ""),
                "body": item.get("body", ""),
                "sources": [engine_name]
            })
    except Exception as e:
        st.toast(f"Engine {engine_name} failed to respond: {e}")
    return results

# 7. Execute search
if st.button("Search") and query:
    if not engines:
        st.warning("Please select at least one search engine in the left sidebar!")
    else:
        site_filter = MODES[selected_mode]
        final_query = f"{query} {site_filter}".strip()
        
        st.markdown(
            f"<div style='margin: 10px 0 20px 0; color: #938F99; font-size: 13px;'>"
            f"{icon_html('maintenance', 16)} Active query: <code style='background:#2B2930; color:#D0BCFF; padding:2px 6px; border-radius:6px;'>{final_query}</code>"
            f"</div>",
            unsafe_allow_html=True
        )
        
        with st.spinner(f"Querying: {', '.join(engines)}..."):
            all_results = []
            
            with ThreadPoolExecutor() as executor:
                futures = [
                    executor.submit(fetch_from_engine, eng, final_query, max_res) 
                    for eng in engines
                ]
                for future in futures:
                    all_results.extend(future.result())
            
            # Deduplication
            merged_results = {}
            for item in all_results:
                url = item["href"]
                if url in merged_results:
                    if item["sources"][0] not in merged_results[url]["sources"]:
                        merged_results[url]["sources"].extend(item["sources"])
                else:
                    merged_results[url] = item

            final_list = list(merged_results.values())
            final_list.sort(key=lambda x: len(x["sources"]), reverse=True)

            # 8. Display results as Material Cards
            if not final_list:
                st.error("No results found. Try disabling the platform filter or choosing another engine.")
            else:
                st.success(f"Unique links found: {len(final_list)}")
                
                for item in final_list:
                    chips_html = "".join([f'<span class="material-chip">{src}</span>' for src in item["sources"]])
                    
                    st.markdown(f"""
                    <div class="material-card">
                        <div>
                            <a href="{item['href']}" target="_blank" class="material-card-title">{item['title']}</a>
                            {chips_html}
                        </div>
                        <div class="material-card-url">{item['href']}</div>
                        <div class="material-card-body">{item['body']}</div>
                    </div>
                    """, unsafe_allow_html=True)
