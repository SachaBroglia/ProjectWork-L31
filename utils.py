import pandas as pd
import streamlit as st


# Caricamento dei dati dei clienti
@st.cache_data
def carica_clienti(percorso):
    return pd.read_csv(percorso, encoding="utf-8-sig")


# Recupero dei nomi dei segmenti
def recupera_nomi_segmenti(clienti):
    return clienti.set_index("cluster")["segmento"].to_dict()


# Formattazione degli importi in euro
def formatta_euro(importo):
    return (
        f"{importo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"
    )
