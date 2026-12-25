 from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
import streamlit as st

def icon_html(icon_name, size=24, style="fluency"):
    url = f"https://img.icons8.com/{style}/{size}/{icon_name}.png"
    return f'<img src="{url}" width="{size}" height="{size}" style="vertical-align: middle; margin-right: 8px; margin-bottom: 3px;">'

st.set_page_config(
    page_title="Custom Search Aggregator",
    page_icon="https://img.icons8.com/fluency/48/search.png",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "active_drawer" not in st.session_state:
    st.session_state.active_drawer = None
if "show_streamlit_modal" not in st.session_state:
    st.session_state.show_streamlit_modal = False

MODES = {
    "All Web (No filters)": "",
    "Steam (Games, guides, discussions)": "site:steampowered.com OR site:steamcommunity.com",
    "Fandom (Game & movie wikis)": "site:fandom.com",
    "Reddit (Forums & threads)": "site:reddit.com",
    "Wikipedia (EN + Global)": "site:wikipedia.org",
    "GitHub (Code & repositories)": "site:github.com",
    "YouTube (Videos & channels)": "site:youtube.com",
    "StackOverflow (Dev Q&A)": "site:stackoverflow.com",
    "Custom Domain...": "CUSTOM"
}

AVAILABLE_ENGINES = {
    "Auto (Smart Fallback)": "auto",
    "Google": "google",
    "Yandex": "yandex",
    "Bing": "bing",
    "Brave": "brave",
    "DuckDuckGo": "duckduckgo",
    "Startpage": "startpage",
    "Yahoo": "yahoo",
    "Wikipedia": "wikipedia",
    "Mojeek": "mojeek",
    "Grokipedia": "grokipedia"
}

BENCHMARK_ENGINES = [k for k in AVAILABLE_ENGINES.keys() if k != "Auto (Smart Fallback)"]

REGIONS = {
    "Global / Worldwide": "wt-wt",
    "Russia (RU)": "ru-ru",
    "United States (US)": "us-en",
    "United Kingdom (UK)": "uk-en",
    "Germany (DE)": "de-de",
    "Japan (JP)": "jp-jp"
}

TIME_FILTERS = {
    "Any time": None,
    "Past 24 hours": "d",
    "Past week": "w",
    "Past month": "m",
    "Past year": "y"
}

SAFE_SEARCH = {
    "Strict": "strict",
    "Moderate": "moderate",
    "Off (Unfiltered)": "off"
}

FILETYPES = {
    "Any file type": "",
    "PDF Documents (.pdf)": "filetype:pdf",
    "Archives (.zip / .rar)": "(filetype:zip OR filetype:rar)",
    "Spreadsheets (.xlsx / .csv)": "(filetype:xlsx OR filetype:csv)",
    "Presentations (.pptx)": "filetype:pptx",
    "Plain Text / Markdown (.txt / .md)": "(filetype:txt OR filetype:md)"
}

ACCENT_THEMES = {
    "Google Blue": {"primary": "#8AB4F8", "hover": "#AECBFA", "glow": "rgba(138, 180, 248, 0.35)"},
    "Material Purple": {"primary": "#D0BCFF", "hover": "#EADDFF", "glow": "rgba(208, 188, 255, 0.35)"},
    "Emerald Mint": {"primary": "#81C995", "hover": "#A8DAB5", "glow": "rgba(129, 201, 149, 0.35)"},
    "Sunset Peach": {"primary": "#F28B82", "hover": "#F6AEA9", "glow": "rgba(242, 139, 130, 0.35)"}
}

selected_theme_name = st.session_state.get("theme_selector", "Google Blue")
theme = ACCENT_THEMES.get(selected_theme_name, ACCENT_THEMES["Google Blue"])
p_col = theme["primary"]
h_col = theme["hover"]
g_col = theme["glow"]

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&family=Roboto:wght@400;500&display=swap');

    @keyframes fadeUpScale {{
        0% {{ opacity: 0; transform: translateY(18px) scale(0.98); }}
        100% {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    @keyframes cardCascade {{
        0% {{ opacity: 0; transform: translateY(16px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes slideInRight {{
        0% {{ opacity: 0; transform: translateX(45px); }}
        100% {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes gentleFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
    }}

    /* 5-second delayed attention bounce for the Settings (sidebar) toggle button */
    @keyframes settingsAttentionBounce {{
        0% {{
            transform: translateY(0) scale(1);
            box-shadow: 0 0 0 0 {g_col};
        }}
        18% {{
            transform: translateY(-10px) scale(1.22);
            box-shadow: 0 8px 18px {g_col};
            background-color: #3C4043;
            border-color: {p_col};
        }}
        34% {{
            transform: translateY(0) scale(0.95);
        }}
        50% {{
            transform: translateY(-7px) scale(1.15);
            box-shadow: 0 6px 14px {g_col};
        }}
        68% {{
            transform: translateY(0) scale(0.98);
        }}
        82% {{
            transform: translateY(-3px) scale(1.06);
        }}
        100% {{
            transform: translateY(0) scale(1);
            box-shadow: 0 0 0 0 transparent;
        }}
    }}

    /* Target Streamlit's top-left sidebar expand/collapse button (both old and new Streamlit versions) */
    [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"],
    button[kind="headerNoPadding"] {{
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        background-color: #2B2D30 !important;
        transition: border-color 0.2s ease, background-color 0.2s ease !important;
        animation: settingsAttentionBounce 1.15s cubic-bezier(0.28, 0.84, 0.42, 1) 5s 2 !important;
    }}
    [data-testid="stExpandSidebarButton"]:hover,
    [data-testid="collapsedControl"]:hover {{
        border-color: {p_col} !important;
        background-color: #3C4043 !important;
    }}

    html, body, [class*="css"], .stApp {{
        font-family: 'Roboto', sans-serif !important;
        background-color: #202124 !important;
        color: #E8EAED !important;
    }}

    h1, h2, h3 {{
        font-family: 'Google Sans', 'Roboto', sans-serif !important;
    }}

    [data-testid="stHeaderActionElements"] {{
        display: none !important;
    }}
    header[data-testid="stHeader"] {{
        background-color: transparent !important;
    }}
    .stAppDeployButton, #MainMenu, footer {{
        display: none !important;
    }}

    [data-testid="stSidebar"] {{
        background-color: #171717 !important;
        border-right: 1px solid #303134;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), width 0.35s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}

    [data-testid="stSidebar"] [data-baseweb="tag"] {{
        background-color: #303134 !important;
        border: 1px solid {p_col} !important;
        color: {p_col} !important;
        border-radius: 14px !important;
        transition: transform 0.15s ease, background-color 0.15s ease;
    }}
    [data-testid="stSidebar"] [data-baseweb="tag"]:hover {{
        transform: scale(1.04);
        background-color: #3C4043 !important;
    }}

    [data-testid="stExpander"] {{
        background-color: #202124 !important;
        border: 1px solid #303134 !important;
        border-radius: 14px !important;
        margin-bottom: 10px !important;
        transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
    }}
    [data-testid="stExpander"]:hover {{
        border-color: {p_col} !important;
        box-shadow: 0 2px 10px rgba(0,0,0,0.3) !important;
    }}

    .block-container {{
        padding-top: 2rem !important;
        padding-bottom: 85px !important;
        max-width: 100% !important;
    }}

    .google-hero-empty {{
        text-align: center;
        margin-top: 10vh;
        margin-bottom: 24px;
        animation: fadeUpScale 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .google-hero-empty h1 {{
        font-size: 54px;
        font-weight: 500;
        letter-spacing: -1px;
        margin: 0;
        color: #E8EAED;
    }}
    .google-hero-empty img {{
        animation: gentleFloat 3.5s ease-in-out infinite;
    }}

    .google-hero-compact {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 14px;
        animation: fadeUpScale 0.35s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .google-hero-compact h2 {{
        font-size: 24px;
        font-weight: 500;
        margin: 0;
        color: #E8EAED;
    }}

    /* Search Pill Container */
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) {{
        background-color: #303134 !important;
        border: 1px solid #5F6368 !important;
        border-radius: 28px !important;
        padding: 4px 6px 4px 20px !important;
        align-items: center !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.32);
        transition: border-color 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s cubic-bezier(0.22, 1, 0.36, 1), transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
        gap: 8px !important;
        animation: fadeUpScale 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])):hover,
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])):focus-within {{
        border-color: {p_col} !important;
        box-shadow: 0 4px 16px {g_col} !important;
        transform: translateY(-1px);
    }}

    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput > div,
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput [data-baseweb="input"],
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput [data-baseweb="base-input"] {{
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput input {{
        background-color: transparent !important;
        color: #E8EAED !important;
        border: none !important;
        box-shadow: none !important;
        padding: 8px 4px !important;
        font-size: 16px !important;
        height: 40px !important;
    }}

    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stButton > button {{
        background-color: #3C4043 !important;
        color: #E8EAED !important;
        border: 1px solid #5F6368 !important;
        border-radius: 22px !important;
        padding: 0 18px !important;
        height: 38px !important;
        font-family: 'Google Sans', 'Roboto', sans-serif !important;
        font-weight: 500 !important;
        font-size: 14px !important;
        white-space: nowrap !important;
        transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stButton > button:hover {{
        background-color: #4A4D51 !important;
        border-color: {p_col} !important;
        color: {p_col} !important;
        transform: scale(1.03);
    }}
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stButton > button:active {{
        transform: scale(0.97);
    }}

    [data-baseweb="select"] > div, [data-testid="stSidebar"] .stTextInput input {{
        background-color: #2B2D30 !important;
        border-color: #494C50 !important;
        border-radius: 12px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }}
    [data-baseweb="select"] > div:hover, [data-testid="stSidebar"] .stTextInput input:focus {{
        border-color: {p_col} !important;
    }}

    .stButton > button {{
        background-color: #303134 !important;
        color: #E8EAED !important;
        border: 1px solid #3C4043 !important;
        border-radius: 12px !important;
        padding: 0 16px !important;
        height: 36px !important;
        font-family: 'Roboto', sans-serif !important;
        font-size: 14px !important;
        transition: all 0.2s ease !important;
    }}
    .stButton > button:hover {{
        border-color: {p_col} !important;
        color: {p_col} !important;
        background-color: #3C4043 !important;
        transform: translateY(-1px);
    }}

    /* Startup Engine Probe Box */
    .probe-panel {{
        background-color: #171717;
        border: 1px solid #303134;
        border-radius: 18px;
        padding: 16px 20px;
        margin-top: 26px;
        animation: fadeUpScale 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .probe-header {{
        font-family: 'Google Sans', 'Roboto', sans-serif;
        font-size: 13.5px;
        color: #9AA0A6;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .probe-grid {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .probe-chip {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 14px;
        font-size: 12.5px;
        font-weight: 500;
        border: 1px solid #3C4043;
        background-color: #202124;
        opacity: 0;
        animation: cardCascade 0.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .probe-ok {{
        border-color: rgba(129, 201, 149, 0.45);
        color: #81C995;
    }}
    .probe-warn {{
        border-color: rgba(253, 214, 99, 0.45);
        color: #FDD663;
    }}
    .probe-err {{
        border-color: rgba(242, 139, 130, 0.45);
        color: #F28B82;
    }}

    .google-card {{
        background-color: #202124;
        border-bottom: 1px solid #3C4043;
        padding: 16px 12px;
        margin-bottom: 6px;
        max-width: 740px;
        border-radius: 12px;
        opacity: 0;
        animation: cardCascade 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        transition: background-color 0.2s ease, transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease;
    }}
    .google-card:hover {{
        background-color: #292A2D;
        transform: translateX(6px);
        box-shadow: -3px 0 0 0 {p_col};
    }}
    .google-card-url {{
        font-size: 12.5px;
        color: #9AA0A6;
        margin-bottom: 4px;
        word-break: break-all;
    }}
    .google-card-title {{
        font-family: 'Google Sans', 'Roboto', sans-serif;
        font-size: 20px;
        font-weight: 400;
        color: {p_col} !important;
        text-decoration: none;
        display: inline-block;
        margin-bottom: 6px;
        transition: color 0.15s ease;
    }}
    .google-card-title:hover {{
        color: {h_col} !important;
        text-decoration: underline;
    }}
    .google-card-body {{
        font-size: 14px;
        color: #BDC1C6;
        line-height: 1.58;
    }}

    .google-chip {{
        display: inline-block;
        background-color: #303134;
        color: {p_col};
        border: 1px solid #5F6368;
        font-size: 11px;
        font-weight: 500;
        padding: 1px 9px;
        border-radius: 12px;
        margin-left: 8px;
        vertical-align: middle;
        transition: transform 0.15s ease;
    }}
    .google-card:hover .google-chip {{
        border-color: {p_col};
    }}

    /* Fixed Bottom Bar with Smooth Underline & Lift Animations */
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) {{
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        width: 100% !important;
        background-color: #171717 !important;
        border-top: 1px solid #303134 !important;
        padding: 12px 32px !important;
        z-index: 999990 !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 26px !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) > [data-testid="stColumn"] {{
        width: auto !important;
        flex: none !important;
        min-width: auto !important;
        display: flex !important;
        align-items: center !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) [data-testid="stVerticalBlock"] {{
        gap: 0 !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stElementContainer:has(.footer-bar-anchor) {{
        display: none !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton {{
        margin: 0 !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton > button {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: #9AA0A6 !important;
        padding: 4px 2px !important;
        margin: 0 !important;
        height: 28px !important;
        min-height: 28px !important;
        line-height: 20px !important;
        font-family: 'Google Sans', 'Roboto', sans-serif !important;
        font-size: 14px !important;
        font-weight: 400 !important;
        border-radius: 0 !important;
        position: relative !important;
        overflow: visible !important;
        transition: color 0.22s ease, transform 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton > button::after {{
        content: '' !important;
        position: absolute !important;
        bottom: 1px !important;
        left: 0 !important;
        width: 100% !important;
        height: 2px !important;
        background-color: {p_col} !important;
        transform: scaleX(0) !important;
        transform-origin: left center !important;
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton > button:hover {{
        background: transparent !important;
        border: none !important;
        color: {p_col} !important;
        text-decoration: none !important;
        transform: translateY(-2px) !important;
        box-shadow: none !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton > button:hover::after {{
        transform: scaleX(1) !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.footer-bar-anchor) .stButton > button:active {{
        transform: translateY(0px) scale(0.97) !important;
        color: {h_col} !important;
    }}

    /* Slide-in Right Drawer */
    .right-drawer {{
        background-color: #171717;
        border: 1px solid #3C4043;
        border-radius: 18px;
        padding: 24px;
        box-shadow: -6px 6px 24px rgba(0, 0, 0, 0.55);
        animation: slideInRight 0.32s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .right-drawer h3 {{
        color: {p_col};
        margin-top: 0;
        font-size: 20px;
        font-weight: 500;
    }}
    .right-drawer p, .right-drawer li {{
        color: #BDC1C6;
        font-size: 14px;
        line-height: 1.65;
    }}
    .drawer-badge {{
        display: inline-block;
        background-color: #2B2D30;
        color: {p_col};
        border: 1px solid {p_col};
        font-size: 12px;
        font-weight: 500;
        padding: 3px 10px;
        border-radius: 12px;
        margin-bottom: 12px;
    }}
</style>
""", unsafe_allow_html=True)

@st.dialog("About Streamlit")
def streamlit_dialog():
    st.markdown(f"### {icon_html('code', 24)} Built with Streamlit", unsafe_allow_html=True)
    st.write(
        "This search aggregator is powered by **Streamlit** — an open-source Python framework "
        "designed to turn pure Python scripts into interactive web applications in minutes."
    )
    st.markdown("""
- **Pure Python Backend:** No complex HTML/JS routing needed for server-side scraping.
- **Multithreaded Execution:** Queries multiple search engines simultaneously.
- **Open Source:** Hosted directly from GitHub via Streamlit Community Cloud.
""")
    if st.button("Close", key="close_modal_btn"):
        st.session_state.show_streamlit_modal = False
        st.rerun()

if st.session_state.show_streamlit_modal:
    streamlit_dialog()

def fetch_from_engine(engine_label, final_query, limit, region_code="wt-wt", safesearch_lvl="moderate", timelimit_code=None):
    results = []
    backend = AVAILABLE_ENGINES.get(engine_label, engine_label.lower())
    try:
        raw_data = DDGS(timeout=8).text(
            final_query,
            region=region_code,
            safesearch=safesearch_lvl,
            timelimit=timelimit_code,
            backend=backend,
            max_results=limit
        )
        
        for item in raw_data:
            results.append({
                "title": item.get("title", "No title"),
                "href": item.get("href", ""),
                "body": item.get("body", ""),
                "sources": [engine_label]
            })
        if results:
            return results, "ok", f"{engine_label}: {len(results)}"
        else:
            return [], "warn", f"{engine_label}: 0"
    except Exception:
        return [], "err", f"{engine_label}: blocked/err"

# Run startup probe for ALL engines with query="google", limit=10 once per session
if "startup_probe" not in st.session_state:
    with st.spinner("Probing all 10 search engines with test query 'google' (10 results each)..."):
        probe_results = []
        with ThreadPoolExecutor(max_workers=len(BENCHMARK_ENGINES)) as executor:
            futures = [
                executor.submit(fetch_from_engine, eng, "google", 10)
                for eng in BENCHMARK_ENGINES
            ]
            for future in futures:
                _, state, label = future.result()
                probe_results.append((state, label))
        st.session_state.startup_probe = probe_results

alive_default_engines = [
    label.split(":")[0]
    for state, label in st.session_state.startup_probe
    if state == "ok"
]
if not alive_default_engines:
    alive_default_engines = ["Bing", "Brave", "Google"]

with st.sidebar:
    st.markdown(
        f"<h3 style='font-weight: 500; color: #E8EAED; margin-bottom: 14px;'>{icon_html('settings', 24)} Aggregator Settings</h3>",
        unsafe_allow_html=True
    )

    with st.expander("🌐 Routing & Engines", expanded=True):
        selected_mode = st.selectbox(
            "Target platform",
            options=list(MODES.keys()),
            help="Restrict results to a specific website or platform."
        )
        
        custom_domain = ""
        if selected_mode == "Custom Domain...":
            custom_domain = st.text_input(
                "Enter domain(s)",
                placeholder="e.g. habr.com or dtf.ru",
                help="Separate multiple domains with commas."
            )

        engines = st.multiselect(
            "Active search engines",
            options=list(AVAILABLE_ENGINES.keys()),
            default=alive_default_engines,
            help="Automatically pre-selected based on startup health check."
        )

        max_res = st.slider("Results per engine", min_value=3, max_value=20, value=10)

    with st.expander("🎯 Precision Filters", expanded=False):
        selected_region = st.selectbox(
            "Search region / language",
            options=list(REGIONS.keys())
        )
        
        selected_time = st.selectbox(
            "Freshness (Time limit)",
            options=list(TIME_FILTERS.keys())
        )
        
        selected_filetype = st.selectbox(
            "File format",
            options=list(FILETYPES.keys())
        )

        exact_phrase = st.toggle(
            "Exact phrase match",
            value=False,
            help="Wraps your query in quotes to force exact word order."
        )

    with st.expander("🛡️ Domain & Noise Control", expanded=False):
        excluded_domains = st.text_input(
            "Exclude domains (Blacklist)",
            placeholder="pinterest.com, quora.com",
            help="Comma-separated domains to filter out from results."
        )
        
        selected_safe = st.select_slider(
            "SafeSearch filter",
            options=list(SAFE_SEARCH.keys()),
            value="Moderate"
        )

    with st.expander("🎨 Appearance & Behavior", expanded=False):
        st.selectbox(
            "Material Accent Color",
            options=list(ACCENT_THEMES.keys()),
            key="theme_selector"
        )
        
        consensus_only = st.toggle(
            "Consensus mode only",
            value=False,
            help="Show ONLY links found by 2 or more search engines simultaneously."
        )

        show_debug = st.toggle(
            "Show dispatched query bar",
            value=True,
            help="Displays the exact compiled search string above results."
        )

        show_engine_status = st.toggle(
            "Show engine health status",
            value=True,
            help="Shows how many links each selected engine returned."
        )

    st.divider()
    st.markdown(
        f"""
        <div style='color: #9AA0A6; font-size: 12.5px; line-height: 1.8;'>
            <div>{icon_html('google-logo', 16)} Styled with <a href='https://material.io' target='_blank' style='color: {p_col}; text-decoration: none;'>Material Design 3</a></div>
            <div>{icon_html('star', 16)} Icons by <a href='https://icons8.com' target='_blank' style='color: {p_col}; text-decoration: none;'>Icons8</a></div>
        </div>
        """,
        unsafe_allow_html=True
    )

if st.session_state.active_drawer:
    main_area, drawer_area = st.columns([2.35, 1.05], gap="large")
else:
    main_area = st.container()
    drawer_area = None

if drawer_area:
    with drawer_area:
        drawer_type = st.session_state.active_drawer
        
        if drawer_type == "how":
            st.markdown(f"""
            <div class="right-drawer">
                <span class="drawer-badge">Open-Source Meta-Search</span>
                <h3>{icon_html('info', 22)} How Aggregator Works</h3>
                <p>This is a free, open-source meta-search aggregator that merges results from multiple search engines in real time:</p>
                <ul>
                    <li><b>1. Startup Engine Probe:</b> Automatically tests all 10 backends on page load with <code>"google"</code> (10 results) to see which engines are responsive from this cloud server.</li>
                    <li><b>2. Smart Query Routing:</b> Injects platform operators (like <code>site:fandom.com</code>, <code>site:steampowered.com</code>, or custom domains) along with file type and time filters.</li>
                    <li><b>3. Deduplication & Consensus:</b> Removes duplicate URLs and boosts links confirmed by multiple engines at once.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        elif drawer_type == "privacy":
            st.markdown(f"""
            <div class="right-drawer">
                <span class="drawer-badge">Free Public Project</span>
                <h3>{icon_html('privacy', 22)} Privacy Disclaimer</h3>
                <p><b>Privacy is NOT guaranteed.</b> Please keep the following in mind when using this tool:</p>
                <ul>
                    <li><b>Public Cloud Hosting:</b> This is a free, open-source hobby project hosted on public cloud infrastructure (Streamlit Community Cloud) — not a hardened anonymity network.</li>
                    <li><b>Upstream Search Engines:</b> Your search queries are forwarded directly to third-party search providers, which process requests under their own policies.</li>
                    <li><b>No Sensitive Data:</b> Avoid entering passwords, private tokens, or confidential personal data into the search bar. Still, it's open-source and pretty awesome to experiment with!</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        elif drawer_type == "terms":
            st.markdown(f"""
            <div class="right-drawer">
                <span class="drawer-badge">Community & Open Source</span>
                <h3>{icon_html('document', 22)} Terms of Use</h3>
                <p>This free public project is provided "as is" for fun, research, and everyday searching:</p>
                <ul>
                    <li><b>Free & Open Source:</b> Anyone can inspect, fork, or self-host the source code directly from GitHub.</li>
                    <li><b>No Guarantees:</b> Because it relies on free public endpoints, uptime, speed, and privacy are not guaranteed.</li>
                    <li><b>Third-Party Links:</b> All search results belong to their respective external websites. Have fun exploring!</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("Close panel ✕", key="close_drawer_btn", use_container_width=True):
            st.session_state.active_drawer = None
            st.rerun()

with main_area:
    current_query = st.session_state.get("search_input", "").strip()

    if not current_query:
        st.markdown(
            f"""
            <div class="google-hero-empty">
                <h1>{icon_html('search', 52)} Aggregator</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

        _, center_col, _ = st.columns([1.2, 2.2, 1.2])
        with center_col:
            in_col, btn_col = st.columns([4.5, 1.3], vertical_alignment="center")
            with in_col:
                st.markdown('<span class="search-pill-anchor" style="display:none;"></span>', unsafe_allow_html=True)
                query = st.text_input(
                    "Search query",
                    key="search_input",
                    placeholder="Search the web or specific platforms...",
                    label_visibility="collapsed"
                )
            with btn_col:
                search_clicked = st.button("Search →", key="hero_search_btn", use_container_width=True)

            chips_markup = []
            for idx, (state, label) in enumerate(st.session_state.startup_probe):
                delay = idx * 0.04
                icon_dot = "🟢" if state == "ok" else ("🟡" if state == "warn" else "🔴")
                css_cls = f"probe-{state}"
                chips_markup.append(
                    f'<span class="probe-chip {css_cls}" style="animation-delay:{delay:.2f}s;">{icon_dot} {label}</span>'
                )

            st.markdown(
                f"""
                <div class="probe-panel">
                    <div class="probe-header">
                        <span>Startup Engine Probe • Test query: <code>"google"</code> (max 10)</span>
                        <span>{len(alive_default_engines)}/{len(BENCHMARK_ENGINES)} online</span>
                    </div>
                    <div class="probe-grid">
                        {"".join(chips_markup)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.write("")
            _, retest_col, _ = st.columns([1.3, 1.4, 1.3])
            with retest_col:
                if st.button("Re-test all engines ↻", key="retest_engines_btn", use_container_width=True):
                    del st.session_state["startup_probe"]
                    st.rerun()
    else:
        st.markdown(
            f"""
            <div class="google-hero-compact">
                {icon_html('search', 28)} <h2>Aggregator</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
        search_col, _ = st.columns([3.4, 1.6])
        with search_col:
            in_col, btn_col = st.columns([4.8, 1.2], vertical_alignment="center")
            with in_col:
                st.markdown('<span class="search-pill-anchor" style="display:none;"></span>', unsafe_allow_html=True)
                query = st.text_input(
                    "Search query",
                    key="search_input",
                    label_visibility="collapsed"
                )
            with btn_col:
                search_clicked = st.button("Search →", key="results_search_btn", use_container_width=True)

        if not engines:
            st.warning("Please select at least one search engine in the left sidebar (top-left arrow)!")
        else:
            base_q = f'"{query.strip()}"' if exact_phrase else query.strip()
            
            site_filter = ""
            if selected_mode == "Custom Domain..." and custom_domain.strip():
                domains = [d.strip() for d in custom_domain.split(",") if d.strip()]
                if len(domains) == 1:
                    site_filter = f"site:{domains[0]}"
                elif len(domains) > 1:
                    site_filter = "(" + " OR ".join([f"site:{d}" for d in domains]) + ")"
            elif MODES[selected_mode] != "CUSTOM":
                site_filter = MODES[selected_mode]

            ft_filter = FILETYPES[selected_filetype]
            
            excl_filter = ""
            if excluded_domains.strip():
                bad_domains = [d.strip() for d in excluded_domains.split(",") if d.strip()]
                excl_filter = " ".join([f"-site:{d}" for d in bad_domains])

            final_query = " ".join(part for part in [base_q, site_filter, ft_filter, excl_filter] if part).strip()
            
            if show_debug:
                st.markdown(
                    f"<div style='margin: 12px 0 8px 0; color: #9AA0A6; font-size: 13px; animation: fadeUpScale 0.3s ease;'>"
                    f"{icon_html('maintenance', 15)} Query dispatched: <code style='background:#303134; color:{p_col}; padding:2px 8px; border-radius:6px;'>{final_query}</code>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            
            region_code = REGIONS[selected_region]
            safesearch_lvl = SAFE_SEARCH[selected_safe]
            timelimit_code = TIME_FILTERS[selected_time]

            with st.spinner(f"Searching across {', '.join(engines)}..."):
                all_results = []
                engine_statuses = []
                
                with ThreadPoolExecutor() as executor:
                    futures = [
                        executor.submit(
                            fetch_from_engine,
                            eng,
                            final_query,
                            max_res,
                            region_code,
                            safesearch_lvl,
                            timelimit_code
                        ) 
                        for eng in engines
                    ]
                    for future in futures:
                        res_batch, state, status_msg = future.result()
                        all_results.extend(res_batch)
                        icon_dot = "✅" if state == "ok" else ("⚠️" if state == "warn" else "❌")
                        engine_statuses.append(f"{icon_dot} {status_msg}")

                if show_engine_status and engine_statuses:
                    st.caption("Engine status: " + "  •  ".join(engine_statuses))
                
                merged_results = {}
                for item in all_results:
                    url = item["href"]
                    if url in merged_results:
                        if item["sources"][0] not in merged_results[url]["sources"]:
                            merged_results[url]["sources"].extend(item["sources"])
                    else:
                        merged_results[url] = item

                final_list = list(merged_results.values())
                
                if consensus_only:
                    final_list = [x for x in final_list if len(x["sources"]) >= 2]

                final_list.sort(key=lambda x: len(x["sources"]), reverse=True)

                if not final_list:
                    st.error("No results found. DuckDuckGo or Mojeek often block datacenter IPs — try enabling Bing, Brave, Google, or Yandex in the sidebar.")
                else:
                    st.caption(f"About {len(final_list)} unique results merged")
                    
                    for idx, item in enumerate(final_list):
                        delay = min(idx * 0.05, 0.6)
                        chips_html = "".join([f'<span class="google-chip">{src}</span>' for src in item["sources"]])
                        
                        st.markdown(f"""
                        <div class="google-card" style="animation-delay: {delay:.2f}s;">
                            <div class="google-card-url">{item['href']}</div>
                            <div>
                                <a href="{item['href']}" target="_blank" class="google-card-title">{item['title']}</a>
                                {chips_html}
                            </div>
                            <div class="google-card-body">{item['body']}</div>
                        </div>
                        """, unsafe_allow_html=True)

f_col1, f_col2, f_col3, f_col4 = st.columns(4)
with f_col1:
    st.markdown('<span class="footer-bar-anchor" style="display:none;"></span>', unsafe_allow_html=True)
    if st.button("All about Streamlit", key="btn_footer_streamlit"):
        st.session_state.show_streamlit_modal = True
        st.session_state.active_drawer = None
        st.rerun()

with f_col2:
    if st.button("How Aggregator works", key="btn_footer_how"):
        st.session_state.active_drawer = None if st.session_state.active_drawer == "how" else "how"
        st.rerun()

with f_col3:
    if st.button("Privacy", key="btn_footer_privacy"):
        st.session_state.active_drawer = None if st.session_state.active_drawer == "privacy" else "privacy"
        st.rerun()

with f_col4:
    if st.button("Terms", key="btn_footer_terms"):
        st.session_state.active_drawer = None if st.session_state.active_drawer == "terms" else "terms"
        st.rerun()
