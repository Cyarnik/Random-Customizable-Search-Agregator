from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
import streamlit as st

def icon_html(icon_name, size=24, style="fluency"):
    url = f"https://img.icons8.com/{style}/{size}/{icon_name}.png"
    return f'<img src="{url}" width="{size}" height="{size}" style="vertical-align: middle; margin-right: 8px; margin-bottom: 3px;">'

st.set_page_config(
    page_title="Custom Search Aggregator",
    page_icon="https://img.icons8.com/fluency/48/search.png",
    layout="wide"
)

st.markdown('''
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

    [data-testid="stSidebar"] {
        background-color: #171717 !important;
        border-right: 1px solid #303134;
    }

    .google-hero {
        text-align: center;
        margin-top: 20px;
        margin-bottom: 24px;
    }
    .google-hero h1 {
        font-size: 42px;
        font-weight: 500;
        letter-spacing: -0.5px;
        margin-bottom: 6px;
        color: #E8EAED;
    }
    .google-hero p {
        color: #9AA0A6;
        font-size: 15px;
        margin: 0;
    }

    .stTextInput input {
        background-color: #303134 !important;
        color: #E8EAED !important;
        border: 1px solid #5F6368 !important;
        border-radius: 28px !important;
        padding: 14px 24px !important;
        font-size: 16px !important;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.28);
        transition: all 0.2s ease;
    }
    .stTextInput input:hover, .stTextInput input:focus {
        background-color: #303134 !important;
        border-color: #8AB4F8 !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.45) !important;
    }

    [data-baseweb="select"] > div {
        background-color: #303134 !important;
        border-color: #5F6368 !important;
        border-radius: 12px !important;
    }

    .stButton > button {
        background-color: #8AB4F8 !important;
        color: #202124 !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 10px 28px !important;
        font-family: 'Google Sans', sans-serif !important;
        font-weight: 500 !important;
        font-size: 14.5px !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #AECBFA !important;
        box-shadow: 0 1px 6px rgba(138, 180, 248, 0.4);
    }

    .google-card {
        background-color: #202124;
        border-bottom: 1px solid #3C4043;
        padding: 18px 8px;
        margin-bottom: 6px;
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
        max-width: 780px;
    }

    .google-chip {
        display: inline-block;
        background-color: #303134;
        color: #8AB4F8;
        border: 1px solid #5F6368;
        font-size: 11.5px;
        font-weight: 500;
        padding: 2px 10px;
        border-radius: 12px;
        margin-left: 8px;
        vertical-align: middle;
    }
</style>
''', unsafe_allow_html=True)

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
        f'''
        <div style='color: #9AA0A6; font-size: 12.5px; line-height: 1.8;'>
            <div>{icon_html('google-logo', 16)} Styled with <a href='https://material.io' target='_blank' style='color: #8AB4F8; text-decoration: none;'>Material Design 3</a></div>
            <div>{icon_html('star', 16)} Icons by <a href='https://icons8.com' target='_blank' style='color: #8AB4F8; text-decoration: none;'>Icons8</a></div>
        </div>
        ''',
        unsafe_allow_html=True
    )

st.markdown(
    f'''
    <div class="google-hero">
        <h1>{icon_html('search', 42)} Custom Search Aggregator</h1>
        <p>Search across specific platforms and merge results from multiple engines.</p>
    </div>
    ''',
    unsafe_allow_html=True
)

_, center_col, _ = st.columns([1, 2.5, 1])
with center_col:
    query = st.text_input(
        "Search query",
        placeholder="Search the web or specific platforms...",
        label_visibility="collapsed"
    )
    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 1])
    with btn_col2:
        search_clicked = st.button("Google-style Search", use_container_width=True)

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

if (search_clicked or query) and query.strip():
    if not engines:
        st.warning("Please select at least one search engine in the left sidebar!")
    else:
        site_filter = MODES[selected_mode]
        final_query = f"{query.strip()} {site_filter}".strip()
        
        st.markdown(
            f"<div style='margin: 16px 0 12px 0; color: #9AA0A6; font-size: 13px;'>"
            f"{icon_html('maintenance', 16)} Query dispatched: <code style='background:#303134; color:#8AB4F8; padding:3px 8px; border-radius:6px;'>{final_query}</code>"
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
                    
                    st.markdown(f'''
                    <div class="google-card">
                        <div class="google-card-url">{item['href']}</div>
                        <div>
                            <a href="{item['href']}" target="_blank" class="google-card-title">{item['title']}</a>
                            {chips_html}
                        </div>
                        <div class="google-card-body">{item['body']}</div>
                    </div>
                    ''', unsafe_allow_html=True)
