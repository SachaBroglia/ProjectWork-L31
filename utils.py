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


# Errori di validazione dei clienti importati
class ErroreValidazioneCSV(ValueError):
    pass


# Lettura e validazione del CSV di un nuovo cliente
def leggi_cliente_csv(file_csv):
    dati_csv = pd.read_csv(
        file_csv,
        sep=None,
        engine="python",
        encoding="utf-8-sig",
    )

    dati_csv.columns = dati_csv.columns.str.strip()

    colonne = [
        "richieste_ultimi_6_mesi",
        "spesa_media_euro",
        "giorni_ultima_richiesta",
    ]

    mancanti = [colonna for colonna in colonne if colonna not in dati_csv.columns]

    if mancanti:
        raise ErroreValidazioneCSV(
            "Il file non contiene tutte le colonne richieste: " + ", ".join(mancanti)
        )

    if len(dati_csv) != 1:
        raise ErroreValidazioneCSV("Il file deve contenere esattamente un cliente.")

    record = dati_csv.iloc[0]

    richieste = float(str(record["richieste_ultimi_6_mesi"]).replace(",", "."))

    spesa = float(str(record["spesa_media_euro"]).replace(",", "."))

    giorni = float(str(record["giorni_ultima_richiesta"]).replace(",", "."))

    valori_validi = (
        richieste.is_integer()
        and giorni.is_integer()
        and 1 <= richieste <= 100
        and 1 <= spesa <= 500
        and 0 <= giorni <= 365
    )

    if not valori_validi:
        raise ErroreValidazioneCSV(
            "I valori del cliente non sono validi. "
            "Controlla richieste, spesa e giorni."
        )

    return dati_csv, int(richieste), spesa, int(giorni)
