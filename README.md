
# IstrApp Analytics

Sistema di analisi e segmentazione della clientela sviluppato nell'ambito del Project Work del corso di laurea L-31 in Informatica per le Aziende Digitali.

## Il contesto

IstraOps è una startup simulata che offre servizi su richiesta ai proprietari di appartamenti turistici e piccole strutture ricettive dell'Istria.

IstrApp Analytics è l'applicazione sviluppata per supportare IstraOps nell'analisi della propria clientela e nella definizione delle strategie commerciali.

La piattaforma opera in cinque località: Rovigno, Pola, Parenzo, Umago e Novigrad.

Il progetto nasce dall'esigenza di comprendere meglio i comportamenti della clientela e individuare gruppi di utenti ai quali proporre servizi e comunicazioni differenziati.

## Obiettivo del progetto

Realizzare un prototipo che permetta di:

- Generare un dataset sintetico di clienti.
- Individuare segmenti con caratteristiche simili tramite Machine Learning.
- Valutare la qualità dei raggruppamenti.
- Esplorare i risultati attraverso una dashboard interattiva.
- Assegnare un segmento a un cliente non presente nel database.

## Dataset

Il database contiene 437 clienti simulati, distribuiti nelle cinque località istriane.

Per ciascun cliente sono disponibili informazioni relative a frequenza delle richieste, spesa, data di iscrizione, ultima richiesta e categoria di servizio preferita.

Tutti i dati sono sintetici e non contengono informazioni personali reali.

## Metodo utilizzato

Per la segmentazione è stato scelto K-Means, un algoritmo di apprendimento non supervisionato.

L'analisi utilizza tre variabili:

1. Numero di richieste negli ultimi sei mesi.
2. Spesa media per richiesta.
3. Giorni trascorsi dall'ultima richiesta.

Le variabili vengono standardizzate prima dell'applicazione dell'algoritmo.

Sono state confrontate tre configurazioni, con 3, 4 e 5 cluster, utilizzando l'indice di silhouette e l'inerzia.
Nella dashboard vengono rappresentati graficamente sia l'indice di silhouette sia l'andamento dell'inerzia attraverso il metodo del gomito. Poiché il confronto non evidenzia un punto di gomito netto, la scelta della configurazione si basa principalmente sull'indice di silhouette.

## Risultati

La configurazione selezionata prevede tre segmenti:

- Clienti operativi frequenti: 220 clienti.
- Clienti a spesa media elevata: 78 clienti.
- Clienti a bassa attività recente: 139 clienti.

La configurazione con tre cluster ha ottenuto il valore di silhouette più alto (0,3503), anche se la differenza rispetto alla configurazione con quattro cluster (0,3483) è minima. Dal punto di vista aziendale, la suddivisione in tre gruppi risulta più semplice da interpretare e permette di definire strategie commerciali differenziate.

Il valore di silhouette ottenuto indica comunque che i gruppi non sono nettamente separati e che alcuni clienti possono presentare caratteristiche simili a quelle di altri segmenti.

I gruppi vengono interpretati considerando la frequenza di utilizzo, la spesa media e l'attività recente.

I nomi dei segmenti vengono assegnati automaticamente sulla base delle caratteristiche medie dei gruppi, senza dipendere dalla numerazione restituita da K-Means. Questo permette di mantenere coerenti le strategie e le campagne commerciali anche nel caso in cui l'algoritmo restituisca una diversa numerazione dei cluster.

## Dashboard

L'applicazione è sviluppata con Streamlit ed è organizzata in cinque pagine:

- Home: presentazione del progetto e indicatori aziendali.
- Analisi clienti: distribuzione, caratteristiche e valutazione dei cluster.
- Analisi territoriale: confronto delle cinque località istriane.
- Gestione nuovi clienti: inserimento manuale o importazione CSV, classificazione automatica tramite K-Means, confronto grafico e registrazione temporanea dei clienti con possibilità di esportazione.
- Campagne marketing: selezione dei clienti e generazione di proposte commerciali personalizzate in base al segmento, alla località e al servizio preferito.

 Le campagne marketing sono elaborate attraverso regole commerciali definite nel programma. Il Machine Learning viene utilizzato per individuare il segmento del cliente, mentre la proposta commerciale viene adattata utilizzando le informazioni disponibili nel database.

Le comunicazioni generate sono bozze e non vengono inviate automaticamente.

## Organizzazione del codice

Il progetto è suddiviso in diversi file, in modo da separare
la generazione dei dati, l'analisi e la visualizzazione dei risultati.

- `01_genera_dati.py`: generazione del dataset sintetico.
- `02_analizza_cluster.py`: preparazione dei dati, clustering
  e salvataggio dei risultati.
- `03_verifica_bootstrap.py`: analisi di sensibilità della scelta
  del numero di cluster mediante 100 ricampionamenti del dataset.
- `Home.py`: pagina iniziale dell'applicazione.
- `pages/`: pagine della dashboard Streamlit.
- `utils.py`: funzioni comuni per il caricamento dei dati,
  il recupero dei segmenti, la formattazione degli importi
  e la validazione dei CSV.
- `config.py`: data di riferimento e nomi dei segmenti.
- `tests/`: test automatici delle principali funzioni.

## Avvio del progetto

Dopo aver scaricato il repository e aperto un terminale nella cartella principale, installare le dipendenze:

```bash
python -m pip install -r requirements.txt
```

Generare il dataset:

```bash
python 01_genera_dati.py
```

Eseguire il clustering:

```bash
python 02_analizza_cluster.py
```

Avviare la dashboard:

```bash
python -m streamlit run Home.py
```

La dashboard viene aperta nel browser attraverso il server locale di Streamlit.

Per riprodurre l'analisi di sensibilità mediante bootstrap,
eseguire facoltativamente:

```bash
python 03_verifica_bootstrap.py
```

Questa verifica non modifica il dataset originale,
il modello salvato o i risultati della dashboard.

## Test e qualità del codice

Per verificare il corretto funzionamento delle principali funzioni
del progetto sono stati realizzati 19 test automatici con pytest.

I test riguardano:

I test riguardano:

- Formattazione degli importi in euro (4 test).
- Assegnazione dinamica dei nomi ai segmenti (1 test).
- Gestione dei segmenti con 3, 4 e 5 cluster (3 test).
- Lettura e validazione dei file CSV (8 test).
- Coerenza dell'assegnazione dei segmenti utilizzando
  differenti seed di K-Means (3 test).

Per installare le dipendenze di sviluppo:

```bash
python -m pip install -r requirements-dev.txt
```

Per eseguire i test:

```bash
python -m pytest tests/ -v
```

La formattazione e la qualità del codice vengono inoltre
verificate attraverso Black e Ruff:

```bash
black --check .
ruff check .
```

Tutti i 19 test automatici sono stati superati.

## Limiti dell'analisi

Il prototipo utilizza dati simulati, pertanto i risultati non rappresentano comportamenti effettivamente osservati nel mercato turistico istriano.

Un ulteriore limite riguarda le modalità di generazione del dataset. La spesa dei clienti è influenzata dalla categoria di servizio, poiché alcuni servizi, come la manutenzione, prevedono importi medi più elevati. Di conseguenza, le caratteristiche dei segmenti individuati possono dipendere in parte dalle regole utilizzate per simulare i dati.

Il modello considera la data dell'ultima richiesta, ma non dispone dello storico completo delle prenotazioni. Non è quindi possibile misurare direttamente la stagionalità mensile dei servizi.

Il filtro temporale della dashboard riguarda la data di iscrizione dei clienti.

Per approfondire la scelta del numero di cluster è stata effettuata un'analisi di sensibilità mediante bootstrap, utilizzando 100 ricampionamenti con reinserimento del dataset originale.

La configurazione con tre cluster ha ottenuto l'indice di silhouette più elevato in 43 casi, quella con quattro cluster in 49 casi e quella con cinque cluster in 8 casi. I valori medi di silhouette sono risultati rispettivamente pari a 0,3559, 0,3597 e 0,3473.

Questi risultati evidenziano una sostanziale vicinanza tra le configurazioni con tre e quattro cluster. È stata mantenuta la configurazione con tre segmenti per il risultato ottenuto sul dataset originale e per la maggiore semplicità di interpretazione e applicazione delle strategie commerciali.

L'analisi costituisce una verifica di sensibilità dei risultati e non una validazione del modello su dati reali indipendenti.

Tra i possibili sviluppi futuri rientrano l'utilizzo di dati reali anonimizzati, l'analisi delle singole prenotazioni e il confronto con altri algoritmi di clustering.
