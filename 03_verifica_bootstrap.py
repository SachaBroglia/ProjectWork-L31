import runpy
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent


def main():
    script = runpy.run_path(str(BASE_DIR / "02_analizza_cluster.py"))
    clienti = script["prepara_dati"]()
    variabili = script["VARIABILI"]

    rng = np.random.default_rng(2026)
    vittorie = {3: 0, 4: 0, 5: 0}
    punteggi = {3: [], 4: [], 5: []}

    # Ricampionamento del dataset con reinserimento
    for _ in range(100):
        indici = rng.integers(0, len(clienti), size=len(clienti))
        campione = clienti.iloc[indici]

        dati = StandardScaler().fit_transform(campione[variabili])

        risultati = {}

        for k in (3, 4, 5):
            modello = KMeans(
                n_clusters=k,
                random_state=42,
                n_init=10,
            )

            etichette = modello.fit_predict(dati)
            score = silhouette_score(dati, etichette)

            risultati[k] = score
            punteggi[k].append(score)

        migliore = max(risultati, key=risultati.get)
        vittorie[migliore] += 1

    print("\nRISULTATI BOOTSTRAP")

    for k in (3, 4, 5):
        print(
            f"K={k}: {vittorie[k]} vittorie su 100, "
            f"silhouette media: {np.mean(punteggi[k]):.4f}"
        )


if __name__ == "__main__":
    main()
