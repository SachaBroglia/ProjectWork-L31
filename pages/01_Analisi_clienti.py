# IstraOps - Dashboard di analisi clienti
# Project Work L-31

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from config import DATA_RIFERIMENTO
from utils import carica_clienti, formatta_euro, recupera_nomi_segmenti

BASE_DIR = Path(__file__).resolve().parent.parent
FILE_CLIENTI = BASE_DIR / "risultati" / "clienti_con_cluster.csv"


st.set_page_config(
    page_title="IstraOps | Analisi clienti", page_icon="📊", layout="wide"
)

clienti = carica_clienti(FILE_CLIENTI)

clienti["data_iscrizione"] = pd.to_datetime(clienti["data_iscrizione"], errors="coerce")


# Intestazione

st.title("IstraOps", anchor=False)
st.subheader("Analisi e segmentazione della clientela", anchor=False)

st.caption(
    "Piattaforma di servizi per strutture turistiche in Istria "
    f"| Dati sintetici aggiornati al {DATA_RIFERIMENTO:%d/%m/%Y}"
)

st.divider()


# Filtri

st.sidebar.header("Filtri di analisi")

zona = st.sidebar.selectbox(
    "Località", ["Tutte"] + sorted(clienti["zona"].unique().tolist())
)

categoria = st.sidebar.selectbox(
    "Categoria di servizio",
    ["Tutte"] + sorted(clienti["categoria_preferita"].unique().tolist()),
)

# Intervallo delle date di iscrizione
prima_iscrizione = clienti["data_iscrizione"].min().date()
ultima_iscrizione = clienti["data_iscrizione"].max().date()

periodo = st.sidebar.date_input(
    "Periodo di iscrizione",
    value=(prima_iscrizione, ultima_iscrizione),
    min_value=prima_iscrizione,
    max_value=DATA_RIFERIMENTO,
    format="DD/MM/YYYY",
)

st.sidebar.caption("Il periodo si riferisce all'iscrizione dei clienti.")

# Filtri commerciali

st.sidebar.divider()
st.sidebar.subheader("Comportamento di acquisto")

max_richieste = int(clienti["richieste_ultimi_6_mesi"].max())

max_spesa = (int(clienti["spesa_totale_euro"].max() // 100) + 1) * 100

intervallo_richieste = st.sidebar.slider(
    "Numero di richieste",
    min_value=1,
    max_value=max_richieste,
    value=(1, max_richieste),
)

intervallo_spesa = st.sidebar.slider(
    "Spesa totale negli ultimi 6 mesi (€)",
    min_value=0,
    max_value=max_spesa,
    value=(0, max_spesa),
    step=100,
)

dati_filtrati = clienti.copy()

if zona != "Tutte":
    dati_filtrati = dati_filtrati[dati_filtrati["zona"] == zona]

if categoria != "Tutte":
    dati_filtrati = dati_filtrati[dati_filtrati["categoria_preferita"] == categoria]

# Mantengo solo i clienti iscritti nell'intervallo selezionato

if len(periodo) == 2:
    data_inizio, data_fine = periodo

    dati_filtrati = dati_filtrati[
        dati_filtrati["data_iscrizione"].between(
            pd.Timestamp(data_inizio), pd.Timestamp(data_fine)
        )
    ]

# Applico i filtri su richieste e spesa

dati_filtrati = dati_filtrati[
    dati_filtrati["richieste_ultimi_6_mesi"].between(*intervallo_richieste)
    & dati_filtrati["spesa_totale_euro"].between(*intervallo_spesa)
]

if dati_filtrati.empty:
    st.warning("Nessun cliente corrisponde ai filtri selezionati.")
    st.stop()


# Indicatori aziendali

numero_clienti = len(dati_filtrati)

numero_richieste = dati_filtrati["richieste_ultimi_6_mesi"].sum()

fatturato = dati_filtrati["spesa_totale_euro"].sum()

segmenti = dati_filtrati["cluster"].nunique()


col1, col2, col3, col4 = st.columns(4)

col1.metric("Clienti", numero_clienti)

col2.metric("Richieste", f"{int(numero_richieste):,}".replace(",", "."))

fatturato_formattato = formatta_euro(fatturato)

col3.metric("Fatturato", fatturato_formattato)


col4.metric("Segmenti presenti", segmenti)


# Distribuzione dei gruppi

st.divider()

st.subheader("Distribuzione della clientela", anchor=False)

st.write("Numero di clienti appartenenti ai segmenti individuati attraverso K-Means.")

distribuzione = dati_filtrati.groupby("segmento").size().rename("Clienti")

grafico_distribuzione = px.bar(
    distribuzione.reset_index(),
    x="segmento",
    y="Clienti",
    labels={"segmento": "Segmento", "Clienti": "Numero di clienti"},
)

grafico_distribuzione.update_xaxes(type="category")

st.plotly_chart(
    grafico_distribuzione,
    width="stretch",
    config={"scrollZoom": False},
)


# Analisi visiva dei segmenti

st.divider()
st.subheader("Analisi dei segmenti", anchor=False)

st.write(
    "Confronto tra frequenza delle richieste e spesa media "
    "dei clienti della piattaforma."
)

# Nomi assegnati ai cluster in base ai risultati dell'analisi
nomi_segmenti = recupera_nomi_segmenti(clienti)

dati_grafico = dati_filtrati.copy()

dati_grafico["segmento"] = dati_grafico["cluster"].map(nomi_segmenti)

# Ogni punto rappresenta un cliente
grafico = px.scatter(
    dati_grafico,
    x="richieste_ultimi_6_mesi",
    y="spesa_media_euro",
    color="segmento",
    hover_name="id_cliente",
    hover_data=["zona", "categoria_preferita", "giorni_ultima_richiesta"],
    labels={
        "richieste_ultimi_6_mesi": "Richieste negli ultimi 6 mesi",
        "spesa_media_euro": "Spesa media (€)",
        "segmento": "Segmento",
    },
    opacity=0.7,
)

grafico.update_layout(height=500, legend_title_text="Segmenti IstraOps")

st.plotly_chart(grafico, width="stretch", config={"scrollZoom": False})

st.caption(
    "Il grafico mostra due delle tre variabili utilizzate "
    "da K-Means. La terza è il numero di giorni trascorsi "
    "dall'ultima richiesta."
)


# Valutazione del modello K-Means

st.divider()
st.subheader("Valutazione del modello", anchor=False)

st.write(
    "Prima di scegliere il numero di segmenti, "
    "sono state confrontate tre configurazioni di K-Means."
)

# Recupero i risultati calcolati durante l'analisi
valutazione = pd.read_csv(BASE_DIR / "risultati" / "valutazione_cluster.csv")

valutazione["configurazione"] = "K = " + valutazione["numero_cluster"].astype(str)

# Confronto dell'indice di silhouette
grafico_valutazione = px.bar(
    valutazione,
    x="configurazione",
    y="silhouette",
    text="silhouette",
    labels={
        "configurazione": "Numero di cluster",
        "silhouette": "Indice di silhouette",
    },
)

grafico_valutazione.update_traces(texttemplate="%{text:.4f}", textposition="outside")

st.plotly_chart(
    grafico_valutazione,
    width="stretch",
    config={"scrollZoom": False},
)

# Confronto dell'inerzia (metodo del gomito)
grafico_inerzia = px.line(
    valutazione.sort_values("numero_cluster"),
    x="configurazione",
    y="inerzia",
    markers=True,
    text="inerzia",
    title="Metodo del gomito (Elbow Method)",
    labels={
        "configurazione": "Numero di cluster",
        "inerzia": "Inerzia",
    },
)

grafico_inerzia.update_traces(
    texttemplate="%{text:.2f}",
    textposition="top center",
)

st.plotly_chart(
    grafico_inerzia,
    width="stretch",
    config={"scrollZoom": False},
)
st.caption(
    "L'inerzia diminuisce all'aumentare del numero di cluster, "
    "ma non emerge un punto di gomito netto. "
    "Per questo motivo la scelta della configurazione "
    "si basa principalmente sull'indice di silhouette."
)

# Individuo la configurazione con il valore più alto
migliore = valutazione.loc[valutazione["silhouette"].idxmax()]

st.write(
    f"La configurazione con il valore di silhouette più alto "
    f"è K = {int(migliore['numero_cluster'])}, "
    f"con un indice pari a {migliore['silhouette']:.4f}."
)

st.caption(
    f"La valutazione riguarda l'intero dataset di {len(clienti)} clienti "
    "e non cambia quando vengono applicati i filtri della dashboard."
)


# Profili dei segmenti

st.divider()
st.subheader("Profili dei segmenti", anchor=False)

st.write(
    "Riepilogo delle caratteristiche dei tre gruppi individuati dal modello K-Means."
)

# Carico i profili calcolati durante l'analisi
profili = pd.read_csv(
    BASE_DIR / "risultati" / "profili_cluster.csv", encoding="utf-8-sig"
)

profili["segmento"] = profili["cluster"].map(nomi_segmenti)

# Rendo i nomi delle colonne più leggibili
riepilogo = profili.rename(
    columns={
        "segmento": "Segmento",
        "clienti": "Clienti",
        "percentuale_clienti": "Quota clienti (%)",
        "richieste_medie": "Richieste medie",
        "spesa_media_euro": "Spesa media (€)",
        "giorni_ultima_richiesta_medi": "Giorni dall'ultima richiesta",
        "quota_fatturato_pct": "Quota fatturato (%)",
    }
)

colonne = [
    "Segmento",
    "Clienti",
    "Quota clienti (%)",
    "Richieste medie",
    "Spesa media (€)",
    "Giorni dall'ultima richiesta",
    "Quota fatturato (%)",
]

st.dataframe(riepilogo[colonne], hide_index=True, width="stretch")

st.caption(
    f"I profili si riferiscono all'intero dataset di {len(clienti)} clienti "
    "e non vengono modificati dai filtri della dashboard."
)


# Consultazione dei dati

st.subheader("Dettaglio clienti", anchor=False)

st.write(
    "Seleziona un cliente nella tabella per visualizzare la sua campagna marketing."
)

# Ordino i clienti in base alla spesa totale
tabella_clienti = dati_filtrati.sort_values(
    "spesa_totale_euro", ascending=True
).reset_index(drop=True)

# Permetto di selezionare un cliente
selezione = st.dataframe(
    tabella_clienti,
    hide_index=True,
    width="stretch",
    on_select="rerun",
    selection_mode="single-row",
    key="tabella_clienti",
)

# Apro la pagina marketing del cliente selezionato
if selezione.selection.rows:
    indice = selezione.selection.rows[0]

    id_cliente = tabella_clienti.iloc[indice]["id_cliente"]

    st.session_state["cliente_da_marketing"] = id_cliente

    st.switch_page("pages/04_Campagne_marketing.py")

st.caption(
    "I dati rappresentano una simulazione e non "
    "contengono informazioni personali reali."
)
