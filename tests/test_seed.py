import runpy
from pathlib import Path

import pytest
from sklearn.cluster import KMeans

BASE_DIR = Path(__file__).resolve().parent.parent

script = runpy.run_path(str(BASE_DIR / "02_analizza_cluster.py"))


@pytest.mark.parametrize("seed", [7, 42, 123])
def test_segmenti_seed_diversi(seed):
    clienti = script["prepara_dati"]()
    dati, _ = script["normalizza_dati"](clienti)

    modello = KMeans(
        n_clusters=3,
        random_state=seed,
        n_init=10,
    )

    clienti["cluster"] = modello.fit_predict(dati)

    nomi = script["assegna_nomi_segmenti"](clienti)

    medie = clienti.groupby("cluster").mean(numeric_only=True)

    premium = medie["spesa_media_euro"].idxmax()

    inattivi = medie.drop(premium)["giorni_ultima_richiesta"].idxmax()

    assert len(nomi) == 3
    assert nomi[premium] == "Clienti a spesa media elevata"
    assert nomi[inattivi] == "Clienti a bassa attività recente"
    assert clienti["cluster"].map(nomi).notna().all()
