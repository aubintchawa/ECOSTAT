import streamlit as st
import pandas as pd
import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="EcoStat - Analyse Eau", layout="wide") # "wide" utilise tout l'écran

st.title("💧 EcoStat : Système de Collecte & Analyse Descriptive")
st.markdown("---")

# --- BARRE LATÉRALE (SIDEBAR) POUR LES OPTIONS ---
st.sidebar.header("⚙️ Paramètres")
devise = st.sidebar.selectbox("Devise pour le coût", ["FCFA", "Euros", "Dollars"])
prix_litre = st.sidebar.number_input(f"Prix du litre ({devise})", min_value=0.0, value=2.0)

# Initialisation de la base de données
if 'db' not in st.session_state:
    st.session_state.db = pd.DataFrame(columns=["Date", "Quantité", "Source", "Coût Estimé"])
else:
    # Assurer que la colonne "Coût Estimé" existe (pour compatibilité avec anciennes sessions)
    if "Coût Estimé" not in st.session_state.db.columns:
        st.session_state.db["Coût Estimé"] = st.session_state.db["Quantité"] * prix_litre

# --- MISE EN PAGE : 2 COLONNES ---
col_saisie, col_stats = st.columns([1, 2])

with col_saisie:
    st.subheader("📥 Collecte des données")
    with st.form("form_saisie", clear_on_submit=True):
        date = st.date_input("Date de l'enregistrement", datetime.date.today())
        quantite = st.number_input("Quantité (Litres)", min_value=0.1, step=0.5)
        source = st.selectbox("Usage", ["Boisson", "Douche", "Cuisine", "Lavage", "Jardin"])
        
        bouton_valider = st.form_submit_button("Enregistrer")

    if bouton_valider:
        cout = quantite * prix_litre
        nouvelle_ligne = pd.DataFrame({
            "Date": [date], 
            "Quantité": [quantite], 
            "Source": [source],
            "Coût Estimé": [cout]
        })
        st.session_state.db = pd.concat([st.session_state.db, nouvelle_ligne], ignore_index=True)
        st.success("Donnée ajoutée avec succès !")

with col_stats:
    st.subheader("📊 Analyse Descriptive en Temps Réel")
    
    if not st.session_state.db.empty:
        # Métriques rapides
        m1, m2, m3 = st.columns(3)
        total_l = st.session_state.db['Quantité'].sum()
        m1.metric("Volume Total", f"{total_l} L")
        m2.metric("Coût Total", f"{st.session_state.db['Coût Estimé'].sum():.2f} {devise}")
        m3.metric("Moyenne/Jour", f"{(total_l / len(st.session_state.db)):.1f} L")

        # Graphiques
        tab1, tab2 = st.tabs(["📈 Évolution Temporelle", "🍕 Répartition par Source"])
        
        with tab1:
            # On groupe par date pour voir l'évolution
            df_time = st.session_state.db.groupby("Date")["Quantité"].sum()
            st.line_chart(df_time)
            
        with tab2:
            df_source = st.session_state.db.groupby("Source")["Quantité"].sum()
            st.bar_chart(df_source)

    else:
        st.info("Le tableau de bord s'affichera ici dès la première saisie.")

# --- SECTION BAS DE PAGE : TABLEAU ET EXPORT ---
st.markdown("---")
if not st.session_state.db.empty:
    st.subheader("📋 Historique complet")
    st.dataframe(st.session_state.db, use_container_width=True)
    
    # Option de téléchargement (Créativité +1)
    csv = st.session_state.db.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Télécharger les données (CSV)", csv, "donnees_eau.csv", "text/csv")
