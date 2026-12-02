from pathlib import Path

import streamlit as st

from config import (
    SEGMENTO_BASSA_ATTIVITA,
    SEGMENTO_FREQUENTI,
    SEGMENTO_SPESA_ELEVATA,
)
from utils import carica_clienti, formatta_euro, recupera_nomi_segmenti

BASE_DIR = Path(__file__).resolve().parent.parent
FILE_CLIENTI = BASE_DIR / "risultati" / "clienti_con_cluster.csv"


clienti = carica_clienti(FILE_CLIENTI)

nomi_segmenti = recupera_nomi_segmenti(clienti)


st.title("Campagne marketing", anchor=False)

st.write(
    "Seleziona un cliente per visualizzare il suo profilo "
    "e individuare una possibile iniziativa commerciale."
)

st.divider()


# Selezione del cliente

elenco_clienti = sorted(clienti["id_cliente"].tolist())

# Recupero il cliente selezionato nella pagina di analisi
cliente_richiesto = st.session_state.get("cliente_da_marketing", "CLI-0005")

# Controllo che il codice esista nel database
if cliente_richiesto not in elenco_clienti:
    cliente_richiesto = elenco_clienti[0]

posizione = elenco_clienti.index(cliente_richiesto)

id_selezionato = st.selectbox("Seleziona il cliente", elenco_clienti, index=posizione)

cliente = clienti.loc[clienti["id_cliente"] == id_selezionato].iloc[0]


# Informazioni del cliente

st.subheader("Profilo cliente", anchor=False)

cluster = int(cliente["cluster"])
segmento = nomi_segmenti.get(cluster, f"Cluster {cluster}")

zona = cliente["zona"]
servizio = cliente["categoria_preferita"]
richieste = int(cliente["richieste_ultimi_6_mesi"])
giorni = int(cliente["giorni_ultima_richiesta"])
spesa = float(cliente["spesa_media_euro"])

st.write(f"**Cliente:** {id_selezionato}")
st.write(f"**Località:** {zona}")
st.write(f"**Servizio preferito:** {servizio}")
st.write(f"**Segmento:** {segmento}")

c1, c2, c3 = st.columns(3)

c1.metric("Richieste negli ultimi 6 mesi", richieste)
c2.metric("Spesa media", formatta_euro(spesa))
c3.metric("Giorni dall'ultima richiesta", giorni)

st.divider()


# Strategie commerciali associate ai segmenti

if segmento == SEGMENTO_FREQUENTI:
    campagna = "Programma servizi ricorrenti"

    obiettivo = "Fidelizzare il cliente e semplificare la programmazione dei servizi."

    proposta = (
        f"Proporre un pacchetto periodico di {servizio.lower()} "
        f"per le strutture gestite a {zona}."
    )

    canale = "Email personalizzata"

    messaggio = (
        f"Buongiorno,\n\n"
        f"vorremmo proporLe una soluzione per organizzare "
        f"con maggiore semplicità i servizi della Sua struttura "
        f"a {zona}.\n\n"
        f"Possiamo valutare insieme un pacchetto periodico "
        f"dedicato a {servizio.lower()}, adattato alle Sue esigenze.\n\n"
        f"Se è di Suo interesse, saremo felici di preparare "
        f"una proposta personalizzata.\n\n"
        f"Il team IstraOps"
    )

elif segmento == SEGMENTO_SPESA_ELEVATA:
    campagna = "Servizi premium su misura"

    obiettivo = (
        "Valorizzare la relazione commerciale attraverso servizi personalizzati."
    )

    proposta = (
        f"Presentare un'offerta premium che includa "
        f"{servizio.lower()} e servizi complementari."
    )

    canale = "Email con proposta commerciale"

    messaggio = (
        f"Buongiorno,\n\n"
        f"IstraOps sta sviluppando nuove soluzioni dedicate "
        f"alle strutture turistiche dell'Istria.\n\n"
        f"Per la Sua attività a {zona}, vorremmo proporLe "
        f"un servizio personalizzato che includa "
        f"{servizio.lower()} e ulteriori opzioni "
        f"di assistenza.\n\n"
        f"Possiamo preparare una proposta in base "
        f"alle necessità della Sua struttura.\n\n"
        f"Il team IstraOps"
    )

elif segmento == SEGMENTO_BASSA_ATTIVITA:
    campagna = "Prepariamo insieme la prossima stagione"

    obiettivo = (
        "Verificare le esigenze del cliente "
        "e favorire un possibile ritorno alla piattaforma."
    )

    proposta = (
        f"Contattare il cliente per verificare il periodo "
        f"di apertura della struttura e proporre "
        f"servizi di {servizio.lower()}."
    )

    canale = "Email di ricontatto"

    messaggio = (
        f"Buongiorno,\n\n"
        f"sta già organizzando la prossima stagione "
        f"turistica della Sua struttura a {zona}?\n\n"
        f"Il team IstraOps può aiutarLa nella gestione "
        f"dei servizi di {servizio.lower()}, "
        f"con soluzioni adattabili al Suo calendario "
        f"di apertura.\n\n"
        f"Se lo desidera, possiamo preparare insieme "
        f"un piano per la prossima stagione.\n\n"
        f"Il team IstraOps"
    )

else:
    st.info("Per questo segmento è necessaria un'analisi commerciale specifica.")
    st.stop()

# Risultato dell'analisi commerciale

st.subheader("Campagna consigliata", anchor=False)

st.success(campagna)

st.write(f"**Obiettivo commerciale:** {obiettivo}")

st.write(f"**Proposta:** {proposta}")

st.write(f"**Canale suggerito:** {canale}")

if segmento == SEGMENTO_BASSA_ATTIVITA:
    st.warning(
        "Un periodo prolungato senza richieste non indica "
        "necessariamente l'abbandono della piattaforma. "
        "Il cliente potrebbe gestire una struttura stagionale."
    )


# Bozza della comunicazione

st.divider()

st.subheader("Messaggio commerciale", anchor=False)

st.write(
    "Bozza personalizzata in base al segmento, alla località e al servizio preferito."
)

testo_email = st.text_area(
    "Testo del messaggio",
    value=messaggio,
    height=280,
)

st.caption(
    "La campagna è una proposta simulata. "
    "Il programma non invia messaggi e non modifica "
    "il database dei clienti."
)
