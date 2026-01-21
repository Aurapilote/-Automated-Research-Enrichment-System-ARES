import streamlit as st
import pandas as pd
from tavily import TavilyClient
from anthropic import Anthropic
import os
from dotenv import load_dotenv
import time

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

client_tavily = TavilyClient(api_key=TAVILY_API_KEY)
client_anthropic = Anthropic(api_key=ANTHROPIC_API_KEY)

st.set_page_config(page_title="ARES | GTM Batch Intelligence", layout="wide")

# --- Charger le CSS externe ---
def load_css(file_path):
    with open(file_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("Styles/bubbles.css")

# --- UI ---
st.title("🤖 ARES : GTM Intelligence Agent")
st.subheader("Batch Processing Mode")

# --- Session State ---
if 'briefs' not in st.session_state:
    st.session_state.briefs = {}
if 'processed' not in st.session_state:
    st.session_state.processed = False

# --- Fonction de génération ---
def generate_brief(url):
    try:
        search_query = f"Latest business news, funding, products and strategy for {url}"
        search_result = client_tavily.search(query=search_query, search_depth="advanced")
        
        prompt = f"""
        Tu es un expert en Go-To-Market Strategy. 
        Données brutes pour {url} : {search_result}
        
        Rédige un briefing de vente structuré (Markdown) :
        - **Value Prop**
        - **Actualités/Funding**
        - **Pain Points**
        - **Ice Breaker**
        """
        
        message = client_anthropic.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as e:
        return f"Erreur pour {url}: {str(e)}"

# --- Upload ---
uploaded_file = st.file_uploader("📂 Upload ton fichier Excel ou CSV (URLs en 1ère colonne)", type=["csv", "xlsx"])

if uploaded_file is not None:
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    
    urls = df.iloc[:, 0].tolist()
    st.info(f"📊 **{len(urls)} entreprises** détectées.")
    
    if st.button("🚀 Lancer l'analyse") or st.session_state.processed:
        
        # Traitement
        if not st.session_state.processed:
            progress_bar = st.progress(0)
            status = st.empty()
            
            for i, url in enumerate(urls):
                status.text(f"⏳ Analyse de {url} ({i+1}/{len(urls)})...")
                st.session_state.briefs[url] = generate_brief(url)
                progress_bar.progress((i + 1) / len(urls))
                time.sleep(0.5)
            
            status.empty()
            progress_bar.empty()
            st.session_state.processed = True
            st.rerun()
        
        # --- Grille de bulles (4 colonnes) ---
        st.markdown("---")
        st.subheader("📋 Résultats")
        
        NUM_COLS = 4
        urls_list = list(st.session_state.briefs.keys())
        
        for row_start in range(0, len(urls_list), NUM_COLS):
            cols = st.columns(NUM_COLS)
            for col_idx, col in enumerate(cols):
                url_idx = row_start + col_idx
                if url_idx < len(urls_list):
                    url = urls_list[url_idx]
                    company_name = url.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]
                    
                    with col:
                        with st.expander(f"🏢 {company_name}"):
                            st.markdown(st.session_state.briefs[url])

# --- Reset button ---
if st.session_state.processed:
    if st.button("🔄 Nouvelle analyse"):
        st.session_state.briefs = {}
        st.session_state.processed = False
        st.rerun()