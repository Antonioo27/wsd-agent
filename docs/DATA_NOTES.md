# Note sui dati — WSD Unified Evaluation Framework

Risultato dell'ispezione dei file scaricati (roadmap, Fase 0). Tutto ciò che è scritto qui è stato verificato sui file il 2026-10-13, salvo dove indicato diversamente.

## 1. Provenienza

| | |
|---|---|
| URL | http://lcl.uniroma1.it/wsdeval/data/WSD_Evaluation_Framework.zip |
| Dimensione | 165.655.083 byte |
| SHA-256 | `d71c4d3e93d265cb31e032ab3db8c0f9186af95a4c7a9a637d66dfef81dfbf47` |
| Data del file sul server | 16 gennaio 2017 |
| Scaricato il | 13 ottobre 2026 |

Per ricreare `data/` da zero:

```bash
mkdir -p data && cd data
curl --fail -L -O http://lcl.uniroma1.it/wsdeval/data/WSD_Evaluation_Framework.zip
sha256sum WSD_Evaluation_Framework.zip        # deve dare l'hash qui sopra
unzip -q WSD_Evaluation_Framework.zip -x 'WSD_Evaluation_Framework/Training_Corpora/SemCor+OMSTI/*'
```

La cartella `SemCor+OMSTI` (1,3 GB scompattata) non è estratta: il progetto non prevede di usarla. Lo zip resta in `data/`, quindi si può estrarre in seguito. Così `data/` occupa 158 MB, di cui 60 MB scompattati.

## 2. Struttura

Tutti i percorsi sono relativi a `data/WSD_Evaluation_Framework/`.

| Percorso | Contenuto |
|---|---|
| `Evaluation_Datasets/<nome>/<nome>.data.xml` | Testo di un dataset |
| `Evaluation_Datasets/<nome>/<nome>.gold.key.txt` | Risposte corrette di quel dataset |
| `Evaluation_Datasets/Scorer.java` | Scorer ufficiale |
| `Training_Corpora/SemCor/` | `semcor.data.xml` e `semcor.gold.key.txt` |
| `Output_Systems_ALL/*.key` | Risposte su ALL di 16 sistemi del paper |
| `Data_Validation/` | Schema XML, script di validazione, `candidatesWN30.txt` |
| `EACL17_WSD_EvaluationFramework.pdf` | Il paper |

I nomi dei dataset sono `senseval2`, `senseval3`, `semeval2007`, `semeval2013`, `semeval2015`, `ALL`.

`Data_Validation/sample-dataset/` è una copia identica di `semeval2015`.

## 3. Formato del file `.data.xml`

```xml
<corpus lang="en" source="semeval2007">
<text id="d000">
<sentence id="d000.s000">
<wf lemma="you" pos="PRON">Your</wf>
<instance id="d000.s000.t000" lemma="refer" pos="VERB">referred</instance>
...
```

- La gerarchia è `corpus` → `text` (documento) → `sentence` → `wf` oppure `instance`.
- `wf` è una parola di contesto e ha solo gli attributi `lemma` e `pos`.
- `instance` è una parola da disambiguare e ha `id`, `lemma` e `pos`. Nessun altro attributo compare nei file.
- L'id ha la forma `documento.frase.token`, per esempio `d000.s000.t002`.
- Le istanze hanno solo quattro PoS: `NOUN`, `VERB`, `ADJ`, `ADV`.
- Le parole di contesto usano anche `.`, `ADP`, `CONJ`, `DET`, `NUM`, `PRON`, `PRT`, `X`.
- I lemmi delle istanze sono sempre in minuscolo. Le espressioni di più parole usano `_` nel lemma e lo spazio nel testo: lemma `point_out`, testo `pointed out`. In ALL sono 342 istanze.
- I file contengono solo caratteri ASCII.

## 4. Formato del file `.gold.key.txt`

```
d000.s000.t000 refer%2:32:01::
d000.s000.t001 research%1:04:00::
```

- Una riga per istanza: id, poi una o più sense key, separati da uno spazio.
- Gli id compaiono nello stesso ordine del file XML, senza duplicati e senza istanze mancanti.
- Un'istanza può avere fino a 3 sense key corrette.
- In ALL gli id hanno il nome del dataset come prefisso (`senseval2.d000.s000.t000`). ALL è esattamente l'unione dei cinque dataset, nell'ordine senseval2, senseval3, semeval2007, semeval2013, semeval2015.

## 5. Statistiche dei dataset

Le tabelle sono generate da `uv run python scripts/dataset_stats.py` (codice in `src/wsd_agent/stats.py`) e incollate senza modifiche, quindi i numeri usano la notazione inglese (virgola per le migliaia, punto per i decimali).

Significato delle colonne:
- **Tokens**: parole di contesto più istanze.
- **Multi-gold**: istanze con più di una gold key.
- **Word types**: coppie (lemma, PoS) diverse fra le istanze.
- **Sense types**: sense key diverse nel gold.
- **Ambiguity** (amb.): numero medio di candidati per istanza, cioè di sensi possibili secondo `candidates()`.
- **1, 2-3, …, 16+**: istanze divise per numero di candidati; "1" sono le istanze con un solo senso possibile.

Documenti, frasi, token, istanze, word types, sense types e ambiguità coincidono con la Tabella 1 del paper; istanze e ambiguità per PoS di ALL con la Tabella 3 (verificato da `tests/test_stats.py`).

### Dimensioni e varietà

| Dataset | Docs | Sentences | Tokens | Instances | Multi-gold | Word types | Sense types | Ambiguity |
|---|---|---|---|---|---|---|---|---|
| senseval2 | 3 | 242 | 5,766 | 2,282 | 103 | 1,093 | 1,335 | 5.41 |
| senseval3 | 3 | 352 | 5,541 | 1,850 | 37 | 977 | 1,167 | 6.78 |
| semeval2007 | 3 | 135 | 3,201 | 455 | 4 | 330 | 375 | 8.49 |
| semeval2013 | 13 | 306 | 8,391 | 1,644 | 12 | 751 | 827 | 4.86 |
| semeval2015 | 4 | 138 | 2,604 | 1,022 | 184 | 512 | 659 | 5.48 |
| ALL | 26 | 1,173 | 25,503 | 7,253 | 340 | 2,808 | 3,669 | 5.84 |
| SemCor | 352 | 37,176 | 802,443 | 226,036 | 656 | 22,436 | 33,362 | 6.83 |

### Istanze e ambiguità per PoS

| Dataset | NOUN (amb.) | VERB (amb.) | ADJ (amb.) | ADV (amb.) |
|---|---|---|---|---|
| senseval2 | 1,066 (4.27) | 517 (10.25) | 445 (3.65) | 254 (3.40) |
| senseval3 | 900 (5.18) | 588 (11.08) | 350 (3.85) | 12 (1.00) |
| semeval2007 | 159 (5.35) | 296 (10.17) | 0 | 0 |
| semeval2013 | 1,644 (4.86) | 0 | 0 | 0 |
| semeval2015 | 531 (4.61) | 251 (9.16) | 160 (4.20) | 80 (2.31) |
| ALL | 4,300 (4.77) | 1,652 (10.37) | 955 (3.81) | 346 (3.07) |
| SemCor | 87,002 (4.57) | 88,334 (10.93) | 31,753 (3.99) | 18,947 (2.84) |

### Istanze per numero di candidati

| Dataset | 1 | 2-3 | 4-7 | 8-15 | 16+ | Max |
|---|---|---|---|---|---|---|
| senseval2 | 442 (19.4%) | 617 (27.0%) | 795 (34.8%) | 320 (14.0%) | 108 (4.7%) | 49 |
| senseval3 | 311 (16.8%) | 447 (24.2%) | 550 (29.7%) | 407 (22.0%) | 135 (7.3%) | 59 |
| semeval2007 | 26 (5.7%) | 116 (25.5%) | 151 (33.2%) | 100 (22.0%) | 62 (13.6%) | 49 |
| semeval2013 | 348 (21.2%) | 423 (25.7%) | 555 (33.8%) | 276 (16.8%) | 42 (2.6%) | 30 |
| semeval2015 | 189 (18.5%) | 253 (24.8%) | 372 (36.4%) | 168 (16.4%) | 40 (3.9%) | 49 |
| ALL | 1,316 (18.1%) | 1,856 (25.6%) | 2,423 (33.4%) | 1,271 (17.5%) | 387 (5.3%) | 59 |
| SemCor | 38,125 (16.9%) | 56,708 (25.1%) | 61,977 (27.4%) | 53,476 (23.7%) | 15,750 (7.0%) | 59 |

Due osservazioni:
- **semeval2007**, il dev set, è il più difficile: ha l'ambiguità più alta (8,49), la quota più bassa di istanze con un solo candidato (5,7%) e la più alta di istanze con 16 o più candidati (13,6%), perché è composto per due terzi da verbi.
- I 12 avverbi di **senseval3** hanno tutti un solo candidato (ambiguità 1,00).

## 6. Coerenza fra XML, gold e WordNet 3.0

`Data_Validation/candidatesWN30.txt` elenca, per ogni lemma e PoS, tutte le sense key di WordNet 3.0. Ogni riga è `lemma<TAB>pos<TAB>key<TAB>key…`, con pos fra `n`, `v`, `a`, `r`. Contiene 155.287 coppie (lemma, PoS) e 206.941 sense key.

Controlli fatti su tutte le 7.253 istanze di ALL, tutti senza eccezioni:

- il lemma dentro la gold key è uguale al lemma dell'istanza;
- la categoria dentro la gold key corrisponde alla PoS dell'istanza;
- ogni gold key è fra i candidati di `candidatesWN30.txt` per quel lemma e quella PoS;
- ogni istanza ha almeno un candidato.

Sugli aggettivi: in ALL 409 istanze su 955 hanno come gold un **aggettivo satellite** (sense key con `%5:`). In `candidatesWN30.txt` i satelliti stanno sotto la PoS `a` insieme agli altri aggettivi.

## 7. SemCor

| | |
|---|---|
| Documenti | 352 (dal paper, Tabella 1) |
| Frasi | 37.176 |
| Token | 802.443 (576.407 parole di contesto + 226.036 istanze) |
| Istanze per PoS | NOUN 87.002, VERB 88.334, ADJ 31.753, ADV 18.947 |
| Istanze con più gold key | 656 |
| Coppie (lemma, PoS) diverse | 22.436 |
| Sense key diverse | 33.362 |

Il formato è identico a quello dei dataset di valutazione. Frasi, token, istanze, coppie e sense key coincidono con la Tabella 1 del paper.

In ALL, 670 istanze hanno una coppia (lemma, PoS) che in SemCor non è mai annotata.

## 8. Scorer ufficiale

Stampa P, R e F1 in percentuale con una cifra decimale.

### Compilazione

Su questa macchina `java` è la versione 21 e `javac` la 25. Compilato senza opzioni, lo scorer non parte (`UnsupportedClassVersionError: class file version 69.0`, mentre Java 21 legge fino alla 65.0). Va quindi compilato per Java 21, mettendo il file compilato in `build/` (ignorata da git) e non dentro `data/`:

```bash
mkdir -p build/scorer
javac --release 21 -d build/scorer data/WSD_Evaluation_Framework/Evaluation_Datasets/Scorer.java
java -cp build/scorer Scorer <file gold> <file del sistema>
```

### Comportamento, dalla lettura del codice

- Il file del sistema ha lo stesso formato del gold: `id sense_key`.
- I campi vanno separati da **un singolo spazio**: lo scorer divide le righe solo sullo spazio, non sulla tabulazione.
- Una riga con il solo id viene scartata con un avviso (`line number N not complete`).
- Gli id non presenti nel gold vengono ignorati.
- Se il sistema dà più risposte per un'istanza, ottiene un credito frazionario: risposte corrette diviso risposte date.
- P = corrette / (corrette + sbagliate), calcolata sulle sole istanze a cui il sistema ha risposto.
- R = corrette / numero di istanze del gold. Un'istanza senza risposta abbassa quindi solo la recall.
- F1 = 2·P·R / (P + R).
- Il confronto delle sense key è sensibile a maiuscole e minuscole.

### Prove eseguite (2026-10-15)

Sul dev set (`semeval2007`, 455 istanze), modificando la riga 3 (`d000.s000.t002 report%2:32:04::`):

| Prova | Atteso | P | R | F1 |
|---|---|---|---|---|
| Gold contro sé stesso | tutto 100 | 100,0 | 100,0 | 100,0 |
| Riga 3 tolta | P = 100, R = 454/455 | 100,0 | 99,8 | 99,9 |
| Riga 3 con un senso sbagliato | P = R = 454/455 | 99,8 | 99,8 | 99,8 |
| Riga 3 con due risposte, una giusta | 454,5/455 | 99,9 | 99,9 | 99,9 |
| Tabulazione al posto dello spazio | file illeggibile | NaN | 0,0 | NaN |

L'ultima prova conferma che un file separato da tabulazioni non viene letto: 451 righe danno l'avviso `not complete`, e le 4 righe con più gold key vengono lette con un id sbagliato e ignorate. Lo scorer non si ferma con un errore: stampa `NaN`.

## 9. Output dei sistemi del paper

`Output_Systems_ALL/` contiene 16 file, uno per sistema, nel formato dello scorer. Tredici rispondono a tutte le 7.253 istanze. Tre si astengono su alcune, omettendo la riga:

| File | Righe |
|---|---|
| `Leskextended.key` | 5.755 |
| `MFS_semcor.key`, `MFS_semcor+omsti.key` | 7.031 |
| `UKB.key` | 7.072 |

Le 222 istanze senza risposta di `MFS_semcor.key` sono tutte fra le 670 con lemma mai annotato in SemCor.

Con lo scorer ufficiale, cinque di questi file danno esattamente i valori della Tabella 4 del paper:

| File | Risposte | Corrette | P | R | F1 | F1 nel paper |
|---|---|---|---|---|---|---|
| `WNFirstsense.key` | 7.253 | 4.728 | 65,2 | 65,2 | 65,2 | 65,2 |
| `MFS_semcor.key` | 7.031 | 4.630 | 65,9 | 63,8 | 64,8 | 64,8 |
| `Leskextended.key` | 5.755 | 3.169 | 55,1 | 43,7 | 48,7 | 48,7 |
| `lesk_emb.key` | 7.253 | 4.622 | 63,7 | 63,7 | 63,7 | 63,7 |
| `IMS_semcor.key` | 7.253 | 4.963 | 68,4 | 68,4 | 68,4 | 68,4 |

## 10. Risultati di letteratura: Tabella 4 del paper

F1 su ALL, trascritta dal PDF incluso nello zip (Raganato et al., 2017).

| Corpus di training | Sistema | Nomi | Verbi | Aggettivi | Avverbi | ALL |
|---|---|---|---|---|---|---|
| SemCor | IMS | 70,4 | 56,1 | 75,6 | 82,9 | 68,4 |
| SemCor | IMS+emb | 71,8 | 55,4 | 76,1 | 82,7 | 69,1 |
| SemCor | IMS-s+emb | 71,9 | 56,9 | 75,9 | 84,7 | 69,6 |
| SemCor | Context2Vec | 71,0 | 57,6 | 75,2 | 82,7 | 69,0 |
| SemCor | MFS | 67,6 | 49,6 | 73,1 | 80,5 | 64,8 |
| SemCor+OMSTI | IMS | 70,5 | 56,9 | 76,8 | 82,9 | 68,8 |
| SemCor+OMSTI | IMS+emb | 71,0 | 53,3 | 77,1 | 82,7 | 68,3 |
| SemCor+OMSTI | IMS-s+emb | 72,0 | 56,5 | 76,6 | 84,7 | 69,7 |
| SemCor+OMSTI | Context2Vec | 71,7 | 55,8 | 77,2 | 82,7 | 69,4 |
| SemCor+OMSTI | MFS | 65,8 | 45,9 | 72,7 | 80,5 | 62,9 |
| nessuno (knowledge-based) | Lesk esteso | 54,1 | 27,9 | 54,6 | 60,3 | 48,7 |
| nessuno (knowledge-based) | Lesk esteso + emb | 69,8 | 51,2 | 51,7 | 80,6 | 63,7 |
| nessuno (knowledge-based) | UKB | 56,7 | 39,3 | 63,9 | 44,0 | 53,2 |
| nessuno (knowledge-based) | UKB gloss | 62,1 | 38,3 | 66,8 | 66,2 | 57,5 |
| nessuno (knowledge-based) | Babelfy | 68,6 | 49,9 | 73,2 | 79,8 | 65,5 |
| nessuno (knowledge-based) | WN 1st sense | 67,6 | 50,3 | 74,3 | 80,9 | 65,2 |

I risultati per singolo dataset sono nella Tabella 2 del paper. I risultati dei lavori successivi (per esempio EWISER) non sono in questo file e vanno presi dai rispettivi paper.

## 11. Conseguenze per le fasi successive

- **Mapping delle sense key (Fase 1).** `candidatesWN30.txt` è il riferimento contro cui verificare i candidati che genereremo con NLTK: l'obiettivo è ottenere gli stessi insiemi.
- **Aggettivi satellite.** Riguardano il 43% degli aggettivi di ALL: la conversione fra `ADJ` e le categorie di WordNet va testata esplicitamente.
- **Istanze con un solo candidato.** Sono 1.316 su 7.253 (18%): si risolvono senza LLM.
- **Dev set.** `semeval2007` è il dataset più ambiguo (8,49 candidati medi) e ha solo nomi e verbi.
- **File di output.** Vanno scritti con uno spazio come separatore.

## 12. WordNet 3.0 (dati di NLTK)

| | |
|---|---|
| Pacchetto | `wordnet` di NLTK, https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip |
| Dimensione | 10.775.600 byte (lo zip resta compresso: NLTK lo legge così) |
| MD5 (pubblicato nell'indice di NLTK) | `b3f38606f626e54c6f060548546f71f0` |
| SHA-256 | `cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59` |
| Versione | `get_version()` restituisce `3.0` |
| Scaricato il | 19 ottobre 2026, con NLTK 3.10.3 |

Per ricrearlo:

```bash
mkdir -p data/nltk_data && chmod 755 data/nltk_data
uv run python -c "import nltk; nltk.download('wordnet', download_dir='data/nltk_data', raise_on_error=True)"
```

Il `chmod` serve perché NLTK 3.10.3 rifiuta di scaricare in una cartella scrivibile dal gruppo (vedi D-007).

Lista di stopword di NLTK (per Simplified Lesk, D-011), scaricata il 27 ottobre 2026 nella stessa cartella:

| | |
|---|---|
| Pacchetto | `stopwords` di NLTK (NLTK lo scompatta anche in `data/nltk_data/corpora/stopwords/`) |
| Dimensione | 37.733 byte |
| MD5 (pubblicato nell'indice di NLTK) | `16da2726eaacf9c9982f68b054445604` |
| SHA-256 (pubblicato nell'indice di NLTK) | `48c0e52d8b52546e827f53761fb30300c0ab94f70660d28bd65ba0a86270946b` |
| Lista inglese | 198 parole, fra cui *be*, *have*, *do*, *can*, *will* |

```bash
uv run python -c "import nltk; nltk.download('stopwords', download_dir='data/nltk_data', raise_on_error=True)"
```

Il lettore va creato indicando la cartella dentro lo zip, `corpora/wordnet.zip/wordnet/`, e la cartella `data/nltk_data` deve stare in `nltk.data.path`: NLTK legge solo da percorsi che conosce.

Confronto con `candidatesWN30.txt` (vedi D-007): con la regola "un candidato per synset, con la prima parola del synset che coincide con il lemma", i candidati di NLTK coincidono con quelli ufficiali in 155.287 coppie (lemma, PoS) su 155.287, ordine compreso.

## 13. Copertura del mapping

Per ogni istanza, le gold key sono tutte fra i candidati prodotti da `candidates()` (`tests/test_coverage.py`):

| Dataset | Istanze | Coperte |
|---|---|---|
| senseval2 | 2.282 | 100% |
| senseval3 | 1.850 | 100% |
| semeval2007 | 455 | 100% |
| semeval2013 | 1.644 | 100% |
| semeval2015 | 1.022 | 100% |
| ALL | 7.253 | 100% |
| SemCor (training) | 226.036 | 100% |

Il limite superiore della recall, per qualsiasi sistema che scelga fra questi candidati, è quindi 100%.

Controllo negativo: con un mapping volutamente sbagliato (aggettivi senza satelliti), 371 istanze di ALL, tutte aggettivi, diventano irrisolvibili e la copertura scende al 94,9%. Sono meno delle 409 istanze con gold satellite perché 38 di queste hanno anche una gold key non satellite.

## 14. Vettori distribuzionali di Basile et al. (per Leskext+emb, D-013)

| | |
|---|---|
| File | `data/basile_dsm/termvectors_en.bin` |
| Fonte | link del README di github.com/pippokill/lesk-wsd-dsm: https://www.dropbox.com/s/e32sqrbz51zfz4x/termvectors_en.bin?dl=1 |
| Dimensione | 160.876.526 byte |
| SHA-256 | `0ac9a4de485a5ae592ecc48f1f6d69b4bbfc5d87b6203c12abacdb29e86672f7` |
| Scaricato il | 27 ottobre 2026 |
| Contenuto | 100.000 parole in minuscolo (forme flesse, non lemmi: ci sono sia *deposit* sia *deposits*), vettori di 400 numeri già normalizzati a lunghezza 1 |

Formato (dal loro `LuceneVectorStore.java`): una stringa `-dimensions`, un intero a 4 byte con la lunghezza dei vettori, poi fino alla fine del file una parola seguita dal suo vettore. Le stringhe sono una lunghezza in formato "variable int" (7 bit per byte) più i byte UTF-8; i numeri sono float a 32 bit big-endian. La lettura consuma il file fino all'ultimo byte.

Discrepanza: l'articolo (Basile et al. 2014, sez. 4.1) descrive vettori LSA a 200 dimensioni calcolati sul British National Corpus; questo file ne ha 400. È il modello indicato dal loro codice, ma non è verificabile che sia quello usato nell'articolo o nel paper del framework.

```bash
mkdir -p data/basile_dsm
curl -L --fail -o data/basile_dsm/termvectors_en.bin "https://www.dropbox.com/s/e32sqrbz51zfz4x/termvectors_en.bin?dl=1"
```

## 15. Modelli Sentence-BERT (per la Fase 3)

Installati e scaricati durante lo step degli embeddings, non usati dalle baseline: serviranno al tool di similarità dell'agente previsto dal brief. Sono in `data/hf_models/` (505 MB), alla revisione fissata:

| Modello | Revisione | Pesi | Dimensioni del vettore |
|---|---|---|---|
| `sentence-transformers/all-MiniLM-L6-v2` | `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` | 90.868.376 byte | 384 |
| `sentence-transformers/all-mpnet-base-v2` | `e8c3b32edf5434bc2275fc9bab85f82640a19130` | 437.971.872 byte | 768 |

Si caricano con `SentenceTransformer("sentence-transformers/<nome>", revision=<revisione>, cache_folder="data/hf_models", device="cpu")`. PyTorch è la versione solo-CPU (indice `pytorch-cpu` in `pyproject.toml`).

