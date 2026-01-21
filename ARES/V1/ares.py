import streamlit as st
from tavily import TavilyClient
from anthropic import Anthropic
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration (à mettre dans tes secrets/env)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

client_tavily = TavilyClient(api_key=TAVILY_API_KEY)
client_anthropic = Anthropic(api_key=ANTHROPIC_API_KEY)

st.set_page_config(page_title="GTM Intelligence Agent", layout="wide")
st.title("🤖 GTM Intelligence Agent")
st.subheader("Transformez une URL en briefing stratégique en 30 secondes")

url = st.text_input("Entrez l'URL de l'entreprise (ex: mistral.ai) :")

if st.button("Générer le Brief GTM"):
    if url:
        with st.spinner("Recherche d'informations sur le web..."):
            # 1. Recherche Web via Tavily
            search_query = f"Latest business news, funding, products and strategy for {url}"
            search_result = client_tavily.search(query=search_query, search_depth="advanced")
            
            # 2. Synthèse par le LLM
            prompt = f"""
            Tu es un expert en Go-To-Market Strategy. 
            Voici les données brutes de recherche pour l'entreprise {url} : 
            {search_result}
            
            Rédige un briefing de vente structuré comprenant :
            1. **Value Proposition** (Ce qu'ils font vraiment)
            2. **Actualités Récentes** (Levées de fonds, partenariats)
            3. **Pain Points potentiels** (Où ont-ils besoin d'aide ?)
            4. **Ice Breaker** (Une phrase d'approche personnalisée pour un CEO)
            """
            
            message = client_anthropic.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            st.markdown(message.content[0].text)
    else:
        st.error("Veuillez entrer une URL.")