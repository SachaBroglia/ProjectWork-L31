from io import BytesIO

import pytest

from utils import ErroreValidazioneCSV, leggi_cliente_csv

INTESTAZIONE = (
    "richieste_ultimi_6_mesi;" "spesa_media_euro;" "giorni_ultima_richiesta\n"
)


def crea_csv(contenuto):
    return BytesIO(contenuto.encode("utf-8"))


@pytest.mark.parametrize("spesa", ["75.50", "75,50"])
def test_csv_valido(spesa):
    file_csv = crea_csv(INTESTAZIONE + f"12;{spesa};30\n")

    dati, richieste, spesa_media, giorni = leggi_cliente_csv(file_csv)

    assert len(dati) == 1
    assert richieste == 12
    assert spesa_media == 75.50
    assert giorni == 30


def test_colonne_mancanti():
    file_csv = crea_csv("richieste_ultimi_6_mesi;spesa_media_euro\n12;75\n")

    with pytest.raises(ErroreValidazioneCSV):
        leggi_cliente_csv(file_csv)


def test_piu_clienti():
    file_csv = crea_csv(INTESTAZIONE + "12;75;30\n8;50;20\n")

    with pytest.raises(ErroreValidazioneCSV):
        leggi_cliente_csv(file_csv)


def test_valore_non_numerico():
    file_csv = crea_csv(INTESTAZIONE + "abc;75;30\n")

    with pytest.raises(ValueError):
        leggi_cliente_csv(file_csv)


@pytest.mark.parametrize(
    "riga",
    ["-5;75;30", "12;600;30", "12;75;2.5"],
)
def test_valori_non_validi(riga):
    file_csv = crea_csv(INTESTAZIONE + riga + "\n")

    with pytest.raises(ErroreValidazioneCSV):
        leggi_cliente_csv(file_csv)
