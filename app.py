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

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&family=Roboto:wght@400;500&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Roboto', sans-serif !important;
        background-color: #202124 !important;
        color: #E8EAED !important;
    }

    h1, h2, h3 {
        font-family: 'Google Sans', 'Roboto', sans-serif !important;
    }

    /* Hide anchor links on headings */
    [data-testid="stHeaderActionElements"] {
        display: none !important;
    }

    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }
    .stAppDeployButton, #MainMenu, footer {
        display: none !important;
    }

    [data-testid="stSidebar"] {
        background-color: #171717 !important;
        border-right: 1px solid #303134;
    }

    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 80px !important;
        max-width: 100% !important;
    }

    /* Centered Google Hero */
    .google-hero-empty {
        text-align: center;
        margin-top: 18vh;
        margin-bottom: 28px;
    }
    .google-hero-empty h1 {
        font-size: 56px;
        font-weight: 500;
        letter-spacing: -1px;
        margin: 0;
        color: #E8EAED;
    }

    /* Compact Header when results are displayed */
    .google-hero-compact {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 14px;
    }
    .google-hero-compact h2 {
        font-size: 24px;
        font-weight: 500;
        margin: 0;
        color: #E8EAED;
    }

    /* Target ONLY the inner nested horizontal block holding the search pill */
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) {
        background-color: #303134 !important;
        border: 1px solid #5F6368 !important;
        border-radius: 28px !important;
        padding: 4px 6px 4px 20px !important;
        align-items: center !important;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.28);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
        gap: 8px !important;
    }
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])):hover,
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])):focus-within {
        border-color: #8AB4F8 !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.45) !important;
    }

    /* Clean borderless input inside the pill */
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput > div,
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput [data-baseweb="input"],
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput [data-baseweb="base-input"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stTextInput input {
        background-color: transparent !important;
        color: #E8EAED !important;
        border: none !important;
        box-shadow: none !important;
        padding: 8px 4px !important;
        font-size: 16px !important;
        height: 40px !important;
    }

    /* Search button embedded inside the right side of the pill */
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stButton > button {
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
        transition: all 0.15s ease;
    }
    [data-testid="stHorizontalBlock"]:has(.search-pill-anchor):not(:has([data-testid="stHorizontalBlock"])) .stButton > button:hover {
        background-color: #4A4D51 !important;
        border-color: #8AB4F8 !important;
        color: #8AB4F8 !important;
    }

    [data-baseweb="select"] > div {
        background-color: #303134 !important;
        border-color: #5F6368 !important;
        border-radius: 12px !important;
    }

    /* General Buttons (e.g. Close panel) */
    .stButton > button {
        background-color: #303134 !important;
        color: #E8EAED !important;
        border: 1px solid #303134 !important;
        border-radius: 8px !important;
        padding: 0 16px !important;
        height: 36px !important;
        font-family: 'Roboto', sans-serif !important;
        font-size: 14px !important;
    }
    .stButton > button:hover {
        border-color: #5F6368 !important;
        background-color: #3C4043 !important;
    }

    /* Google Result Card */
    .google-card {
        background-color: #202124;
        border-bottom: 1px solid #3C4043;
        padding: 16px 8px;
        margin-bottom: 4px;
        max-width: 720px;
        transition: background-color 0.15s ease;
    }
    .google-card:hover {
        background-color: #292A2D;
        border-radius: 12px;
        padding-left: 16px;
        padding-right: 16px;
    }
    .google-card-url {
        font-size: 13px;
        color: #BDC1C6;
        margin-bottom: 4px;
        word-break: break-all;
    }
    .google-card-title {
        font-family: 'Google Sans', 'Roboto', sans-serif;
        font-size: 20px;
        font-weight: 400;
        color: #8AB4F8 !important;
        text-decoration: none;
        display: inline-block;
        margin-bottom: 6px;
    }
    .google-card-title:hover {
        text-decoration: underline;
    }
    .google-card-body {
        font-size: 14px;
        color: #BDC1C6;
        line-height: 1.58;
    }

    .google-chip {
        display: inline-block;
        background-color: #303134;
        color: #8AB4F8;
        border: 1px solid #5F6368;
        font-size: 11px;
        font-weight: 500;
        padding: 1px 9px;
        border-radius: 12px;
        margin-left: 8px;
        vertical-align: middle;
    }

    /* Bottom Footer with all links grouped on the left */
    .fixed-footer {
        position: fixed;
        bottom: 0;
        left: 0;
        width: 100%;
        background-color: #171717;
        border-top: 1px solid #303134;
        padding: 14px 32px;
        display: flex;
        justify-content: flex-start;
        align-items: center;
        z-index: 999999;
        font-size: 14px;
    }
    .footer-group {
        display: flex;
        gap: 26px;
        flex-wrap: wrap;
    }
    .footer-link {
        color: #9AA0A6 !important;
        text-decoration: none !important;
        cursor: pointer;
    }
    .footer-link:hover {
        color: #E8EAED !important;
        text-decoration: underline !important;
    }

    /* Slide-in Right Drawer */
    @keyframes slideInRight {
        from { transform: translateX(40px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    .right-drawer {
        background-color: #171717;
        border: 1px solid #3C4043;
        border-radius: 16px;
        padding: 24px;
        box-shadow: -6px 6px 24px rgba(0, 0, 0, 0.55);
        animation: slideInRight 0.25s ease-out;
    }
    .right-drawer h3 {
        color: #8AB4F8;
        margin-top: 0;
        font-size: 20px;
        font-weight: 500;
    }
    .right-drawer p, .right-drawer li {
        color: #BDC1C6;
        font-size: 14px;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

params = st.query_params
if "info" in params:
    val = params["info"]
    if val == "streamlit":
        st.session_state.show_streamlit_modal = True
        st.session_state.active_drawer = None
    elif val in ["how", "privacy", "terms"]:
        st.session_state.active_drawer = val
        st.session_state.show_streamlit_modal = False
    st.query_params.clear()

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
    if st.button("Close"):
        st.session_state.show_streamlit_modal = False
        st.rerun()

if st.session_state.show_streamlit_modal:
    streamlit_dialog()

MODES = {
    "All Web (No filters)": "",
    "Steam (Games, guides, discussions)": "site:steampowered.com OR site:steamcommunity.com",
    "Fandom (Game & movie wikis)": "site:fandom.com",
    "Reddit (Forums & threads)": "site:reddit.com",
    "Wikipedia (EN + Global)": "site:wikipedia.org",
    "GitHub (Code & repositories)": "site:github.com",
}

with st.sidebar:
    st.markdown(
        f"<h3 style='font-weight: 500; color: #E8EAED;'>{icon_html('settings', 22)} Routing Settings</h3>",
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
        f"""
        <div style='color: #9AA0A6; font-size: 12.5px; line-height: 1.8;'>
            <div>{icon_html('google-logo', 16)} Styled with <a href='https://material.io' target='_blank' style='color: #8AB4F8; text-decoration: none;'>Material Design 3</a></div>
            <div>{icon_html('star', 16)} Icons by <a href='https://icons8.com' target='_blank' style='color: #8AB4F8; text-decoration: none;'>Icons8</a></div>
        </div>
        """,
        unsafe_allow_html=True
    )

if st.session_state.active_drawer:
    main_area, drawer_area = st.columns([2.4, 1], gap="large")
else:
    main_area = st.container()
    drawer_area = None

if drawer_area:
    with drawer_area:
        drawer_type = st.session_state.active_drawer
        
        if drawer_type == "how":
            st.markdown(f"""
            <div class="right-drawer">
                <h3>{icon_html('info', 22)} How Aggregator Works</h3>
                <p>This meta-search tool queries multiple search backends in parallel without storing personal search histories:</p>
                <ul>
                    <li><b>1. Query Routing:</b> Appends targeted site operators (e.g., <code>site:fandom.com</code> or <code>site:steampowered.com</code>) based on your sidebar selection.</li>
                    <li><b>2. Parallel Fetching:</b> Dispatches simultaneous threads to DuckDuckGo, Bing, Brave, or Mojeek.</li>
                    <li><b>3. Deduplication & Ranking:</b> Merges identical URLs and ranks links found across multiple engines at the top.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        elif drawer_type == "privacy":
            st.markdown(f"""
            <div class="right-drawer">
                <h3>{icon_html('privacy', 22)} Privacy Policy</h3>
                <p>Your searches are private by design:</p>
                <ul>
                    <li><b>Zero Tracking:</b> We do not use advertising cookies, analytics trackers, or user profiling.</li>
                    <li><b>No Query Logs:</b> Search terms are processed in memory and discarded immediately after rendering results.</li>
                    <li><b>Server Proxy:</b> Upstream search engines see the server's IP address rather than your personal device IP.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        elif drawer_type == "terms":
            st.markdown(f"""
            <div class="right-drawer">
                <h3>{icon_html('document', 22)} Terms of Service</h3>
                <p>By using Custom Search Aggregator, you agree to the following:</p>
                <ul>
                    <li><b>Third-Party Content:</b> All links, titles, and snippets are indexed from external search engines. We do not host or control third-party websites.</li>
                    <li><b>Fair Use:</b> Please avoid automated scraping or excessive rapid requests that may trigger upstream rate limits.</li>
                    <li><b>As-Is Availability:</b> Provided free of charge for educational and personal research purposes.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("Close panel", use_container_width=True):
            st.session_state.active_drawer = None
            st.rerun()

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
                search_clicked = st.button("Search →", use_container_width=True)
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
                search_clicked = st.button("Search →", use_container_width=True)

        if not engines:
            st.warning("Please select at least one search engine in the left sidebar (top-left arrow)!")
        else:
            site_filter = MODES[selected_mode]
            final_query = f"{query.strip()} {site_filter}".strip()
            
            st.markdown(
                f"<div style='margin: 12px 0 8px 0; color: #9AA0A6; font-size: 13px;'>"
                f"{icon_html('maintenance', 15)} Query dispatched: <code style='background:#303134; color:#8AB4F8; padding:2px 8px; border-radius:6px;'>{final_query}</code>"
                f"</div>",
                unsafe_allow_html=True
            )
            
            with st.spinner(f"Searching across {', '.join(engines)}..."):
                all_results = []
                
                with ThreadPoolExecutor() as executor:
                    futures = [
                        executor.submit(fetch_from_engine, eng, final_query, max_res) 
                        for eng in engines
                    ]
                    for future in futures:
                        all_results.extend(future.result())
                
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

                if not final_list:
                    st.error("No results found. Try disabling the platform filter or choosing another engine.")
                else:
                    st.caption(f"About {len(final_list)} unique results merged")
                    
                    for item in final_list:
                        chips_html = "".join([f'<span class="google-chip">{src}</span>' for src in item["sources"]])
                        
                        st.markdown(f"""
                        <div class="google-card">
                            <div class="google-card-url">{item['href']}</div>
                            <div>
                                <a href="{item['href']}" target="_blank" class="google-card-title">{item['title']}</a>
                                {chips_html}
                            </div>
                            <div class="google-card-body">{item['body']}</div>
                        </div>
                        """, unsafe_allow_html=True)

st.markdown("""
<div class="fixed-footer">
    <div class="footer-group">
        <a href="?info=streamlit" target="_self" class="footer-link">All about Streamlit</a>
        <a href="?info=how" target="_self" class="footer-link">How Aggregator works</a>
        <a href="?info=privacy" target="_self" class="footer-link">Privacy</a>
        <a href="?info=terms" target="_self" class="footer-link">Terms</a>
    </div>
</div>
""", unsafe_allow_html=True)
