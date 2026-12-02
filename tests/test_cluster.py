import runpy
from pathlib import Path

import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent

script = runpy.run_path(str(BASE_DIR / "02_analizza_cluster.py"))
assegna_nomi_segmenti = script["assegna_nomi_segmenti"]


def test_assegnazione_segmenti():
    clienti = pd.DataFrame(
        {
            "cluster": [2, 0, 1],
            "richieste_ultimi_6_mesi": [18, 12, 6],
            "spesa_media_euro": [65, 150, 70],
            "giorni_ultima_richiesta": [24, 42, 112],
        }
    )

    nomi = assegna_nomi_segmenti(clienti)

    assert nomi[2] == "Clienti operativi frequenti"
    assert nomi[0] == "Clienti a spesa media elevata"
    assert nomi[1] == "Clienti a bassa attività recente"


@pytest.mark.parametrize("k", [3, 4, 5])
def test_numero_segmenti(k):
    clienti = pd.DataFrame(
        {
            "cluster": [2, 0, 1, 3, 4],
            "richieste_ultimi_6_mesi": [18, 12, 6, 9, 10],
            "spesa_media_euro": [65, 150, 70, 80, 90],
            "giorni_ultima_richiesta": [24, 42, 112, 50, 60],
        }
    ).head(k)

    nomi = assegna_nomi_segmenti(clienti)

    assert len(nomi) == k
    assert clienti["cluster"].map(nomi).notna().all()

    for cluster in range(3, k):
        assert nomi[cluster] == f"Segmento da analizzare {cluster}"
