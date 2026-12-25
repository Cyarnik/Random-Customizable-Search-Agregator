from concurrent.futures import ThreadPoolExecutor
from ddgs import DDGS
import streamlit as st

# Helper function to render Icons8 icons cleanly
def icon_html(icon_name, size=24, style="fluency"):
    url = f"https://icons8.com{style}/{size}/{icon_name}.png"
    return f'<img src="{url}" width="{size}" height="{size}" style="vertical-align: middle; margin-right: 8px; margin-bottom: 3px;">'

# 1. Page configuration (using an Icons8 URL as the browser tab favicon)
st.set_page_config(
    page_title="Multi-Instance Search",
    page_icon="https://icons8.com",
    layout="wide"
)

# Header with Icons8 logo
st.markdown(
    f"<h1>{icon_html('spiderweb', 42)} Custom Search Aggregator</h1>",
    unsafe_allow_html=True
)
st.caption("Search across specific instances and platforms, and merge the results.")

# 2. Platform routing presets (Mode -> search operator)
MODES = {
    "All Web (No filters)": "",
    "Steam (Games, guides, discussions)": "site:steampowered.com OR site:steamcommunity.com",
    "Fandom (Game & movie wikis)": "site:fandom.com",
    "Reddit (Forums & threads)": "site:reddit.com",
    "Wikipedia (EN + Global)": "site:wikipedia.org",
    "GitHub (Code & repositories)": "site:github.com",
}

# 3. Sidebar settings interface
with st.sidebar:
    st.markdown(
        f"<h3>{icon_html('settings', 24)} Routing Settings</h3>",
        unsafe_allow_html=True
    )
    
    selected_mode = st.selectbox(
        "Where to search?",
        options=list(MODES.keys())
    )
    
    engines = st.multiselect(
        "Which engines to combine?",
        options=["DuckDuckGo", "Bing", "Brave", "Mojeek"],
        default=["DuckDuckGo", "Bing"],
        help="Selected engines will be queried simultaneously, and duplicate links will be merged."
    )
    
    max_res = st.slider("Results per engine", min_value=3, max_value=15, value=5)

    st.divider()
    st.markdown(
        f"<small>{icon_html('icons8-new-logo', 18)} Icons by <a href='https://icons8.com' target='_blank'>Icons8</a></small>",
        unsafe_allow_html=True
    )

# 4. Search input field
query = st.text_input("Enter your query:", placeholder="e.g., hollow knight lore or python parser")

# 5. Function to query a specific search engine via ddgs
def fetch_from_engine(engine_name, final_query, limit):
    results = []
    try:
        # Convert engine name to lowercase format expected by the library
        backend = engine_name.lower()
        raw_data = DDGS().text(final_query, backend=backend, max_results=limit)
        
        for item in raw_data:
            results.append({
                "title": item.get("title", "No title"),
                "href": item.get("href", ""),
                "body": item.get("body", ""),
                "sources": [engine_name]  # Track which engine found this link
            })
    except Exception as e:
        # If one engine fails or rate-limits, others continue working
        st.toast(f"Engine {engine_name} failed to respond: {e}")
    return results

# 6. Execute search
if st.button("Search", type="primary") and query:
    if not engines:
        st.warning("Please select at least one search engine in the left sidebar!")
    else:
        # Build final query with selected platform filter
        site_filter = MODES[selected_mode]
        final_query = f"{query} {site_filter}".strip()
        
        st.markdown(
            f"{icon_html('wrench', 16)} <small>Actual query sent to engines: <code>{final_query}</code></small>",
            unsafe_allow_html=True
        )
        
        with st.spinner(f"Querying: {', '.join(engines)}..."):
            all_results = []
            
            # Run requests to all selected engines CONCURRENTLY using threads
            with ThreadPoolExecutor() as executor:
                futures = [
                    executor.submit(fetch_from_engine, eng, final_query, max_res) 
                    for eng in engines
                ]
                for future in futures:
                    all_results.extend(future.result())
            
            # 7. Deduplication (merge identical URLs found by multiple engines)
            merged_results = {}
            for item in all_results:
                url = item["href"]
                if url in merged_results:
                    if item["sources"][0] not in merged_results[url]["sources"]:
                        merged_results[url]["sources"].extend(item["sources"])
                else:
                    merged_results[url] = item

            final_list = list(merged_results.values())
            
            # Sort: rank links found by MULTIPLE engines at the top
            final_list.sort(key=lambda x: len(x["sources"]), reverse=True)

            # 8. Display results
            if not final_list:
                st.error("No results found. Try disabling the platform filter or choosing another engine.")
            else:
                st.success(f"Unique links found: {len(final_list)}")
                
                for item in final_list:
                    # Render source badges, e.g., [DuckDuckGo] [Bing]
                    badges = " ".join([f"`[{src}]`" for src in item["sources"]])
                    
                    st.markdown(
                        f"### {icon_html('external-link', 20)} [{item['title']}]({item['href']}) {badges}",
                        unsafe_allow_html=True
                    )
                    st.write(item["body"])
                    st.caption(item["href"])
                    st.divider()
