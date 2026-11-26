# Registro delle decisioni

Ogni decisione significativa di design viene registrata qui. Formato:

```
## D-NNN — Titolo breve (AAAA-MM-GG)
**Contesto**: perché serviva decidere.
**Opzioni considerate**: A / B / C con pro e contro.
**Decisione**: cosa abbiamo scelto.
**Motivazione**: perché.
**Conseguenze**: cosa implica (dipendenze, limiti, cose da ricordare nel report).
```

---

## D-001 — Framework di orchestrazione: LangGraph (2026-10-12)
**Contesto**: la traccia d'esame chiede un agente LLM; nella proposta iniziale avevo indicato LangChain.
**Decisione**: LangGraph.
**Motivazione**: indicazione esplicita del prof. Tamburini ("usi LangGraph che è più flessibile").

## D-002 — Benchmark: WSD Unified Evaluation Framework (2026-10-12)
**Contesto**: serve un dataset condiviso con risultati di letteratura con cui confrontarsi.
**Decisione**: Raganato et al. (EACL 2017), http://lcl.uniroma1.it/wsdeval/ — WordNet 3.0, Senseval-2/3, SemEval-2007/2013/2015, ALL.
**Motivazione**: indicazione del professore.
**Conseguenze**: **non usare XL-WSD** (vincolo esplicito del professore).

## D-003 — Ambiente Python: uv con Python 3.12 (2026-10-12)
**Contesto**: serve un ambiente isolato con dipendenze a versioni fissate, riproducibile da chi valuta il progetto.
**Opzioni considerate**:
- A. **uv** (`pyproject.toml` + `uv.lock`). Pro: già installato (0.11.19); il lockfile fissa anche le dipendenze transitive, con hash; veloce; fissa la versione di Python. Contro: uno strumento in più da saper spiegare; chi riproduce deve avere uv.
- B. **venv + pip + `requirements.txt`**. Pro: solo libreria standard, noto a tutti. Contro: il pinning delle dipendenze transitive è manuale; nessun lockfile vero.
- C. **conda/mamba**. Pro: gestisce anche dipendenze non Python. Contro: non installato, pesante; Java c'è già e la GPU non c'è, quindi il suo vantaggio qui non serve.

**Decisione**: A, con Python 3.12 (sul sistema è presente la 3.12.3).
**Motivazione**: il lockfile soddisfa la regola "versioni fissate" senza lavoro manuale.
**Conseguenze**:
- le dipendenze dirette si fissano con `==` in `pyproject.toml`; quelle transitive le fissa `uv.lock`, che va su git;
- `requires-python = ">=3.12,<3.13"`: una sola versione minore di Python, per riproducibilità;
- i comandi si lanciano con `uv run …` (es. `uv run pytest`); l'ambiente si ricrea con `uv sync`;
- quando ci saranno dipendenze reali, esportare anche un `requirements.txt` (`uv export`) per chi non usa uv.

## D-004 — Struttura del repo: layout `src/` (2026-10-12)
**Contesto**: serve decidere dove vive il codice, prima di scriverne.
**Opzioni considerate**:
- A. **Layout `src/`** (pacchetto installabile `wsd_agent` in `src/wsd_agent/`, test in `tests/`). Pro: i test importano il pacchetto installato e non la cartella corrente; cresce bene per fasi; standard. Contro: un po' più di cerimonia iniziale.
- B. **Pacchetto piatto** alla radice. Pro: più semplice da leggere. Contro: import ambigui fra test e script.
- C. **Script numerati e notebook**. Pro: lineare da raccontare. Contro: difficile da testare, codice duplicato, riproducibilità più debole.

**Decisione**: A.
**Motivazione**: testabilità e confini netti fra dati, baseline, tool e agente.
**Conseguenze**:
- il pacchetto è installato in modalità modificabile da `uv sync` (build backend `uv_build`);
- i sottopacchetti (dati, WordNet, baseline, tool, agente, valutazione) si creano solo quando arriva la loro fase;
- cartelle previste e non ancora create: `scripts/`, `data/` (fuori da git), `results/`.

## D-005 — `results/` fuori da git (2026-10-13)
**Contesto**: ogni run produrrà file in `results/` (predizioni, output dello scorer, configurazione, log); serve decidere se versionarli.
**Opzioni considerate**:
- A. **Tutto su git**. Pro: ogni numero del report è tracciabile da chi clona. Contro: il repo si riempie di file voluminosi o provvisori.
- B. **Niente su git**. Pro: repo pulito. Contro: i risultati vivono solo sul disco locale; i numeri del report non sono verificabili dal repository.
- C. **Misto** (su git solo gli artefatti piccoli e definitivi). Pro: tracciabilità senza rumore. Contro: serve una regola su cosa è "definitivo".

**Decisione**: B.
**Motivazione**: scelta di Antonio, per tenere il repository pulito.
**Conseguenze**:
- `results/` è in `.gitignore`; la cartella nasce con il primo run;
- i risultati non hanno copia remota: vanno salvati a parte se servono oltre la vita del disco locale;
- le tabelle finali vanno riportate nel report, che resta l'unica fonte dei numeri per chi legge il repository;
- la collocazione della cache delle risposte LLM si decide in Fase 3.

## D-006 — Rappresentazione dei dati in Python: dataclass (2026-10-15)
**Contesto**: il loader dei file `.data.xml` deve produrre strutture usate da baseline, tool e agente.
**Opzioni considerate**:
- A. **Classi `dataclass`** (`Token`, `Sentence`, `Document`, `Instance`, `Corpus`). Pro: struttura esplicita, errori di battitura segnalati dall'editor, facile da testare, nessuna dipendenza. Contro: più codice da scrivere.
- B. **Tabella pandas** (una riga per parola). Pro: statistiche immediate. Contro: dipendenza pesante; ricostruire la frase attorno a un'istanza è scomodo.
- C. **Dizionari semplici**. Pro: minimo codice. Contro: nessun controllo sui nomi dei campi.

**Decisione**: A, con il parser XML della libreria standard (`xml.etree.ElementTree`).
**Motivazione**: l'agente lavora istanza per istanza con la sua frase di contesto; una struttura esplicita è anche più facile da spiegare.
**Conseguenze**:
- codice in `src/wsd_agent/corpus.py`; le classi sono immutabili (`frozen=True`);
- ogni `Instance` tiene un riferimento alla sua `Sentence` e la propria posizione (`index`), così il contesto è sempre a portata di mano;
- se serviranno tabelle per le statistiche, si costruiranno a partire da questi oggetti.

## D-007 — Candidati WordNet: NLTK, con `candidatesWN30.txt` come riferimento (2026-10-19)
**Contesto**: per ogni (lemma, PoS) servono i sensi candidati con sense key, definizioni ed esempi.
**Opzioni considerate**:
- A. **NLTK per tutto**, con `candidatesWN30.txt` usato solo nei test come riferimento. Pro: una sola fonte per candidati, definizioni, esempi e relazioni; prevista dal brief. Contro: vanno gestite le particolarità di NLTK.
- B. **Candidati da `candidatesWN30.txt`**, NLTK solo per definizioni ed esempi. Pro: candidati ufficiali per costruzione. Contro: due fonti da tenere allineate; NLTK serve comunque.
- C. **Lettura diretta dei file di WordNet**, senza NLTK. Pro: controllo totale. Contro: riscrivere ciò che NLTK fa già.

**Decisione**: A, con NLTK 3.10.3 e i dati di WordNet 3.0 in `data/nltk_data/`.
**Motivazione**: un solo codice; il file ufficiale fa da arbitro nei test.
**Conseguenze**:
- NLTK 3.10.3 rifiuta di scaricare in una cartella scrivibile dal gruppo (controllo di sicurezza `nltk/pathsec.py`). `data/nltk_data/` va resa privata con `chmod 755` prima del download (scelta di Antonio fra tre opzioni; le altre erano `~/nltk_data` e il download manuale con `curl`, che aggira il controllo);
- `wn.lemmas(lemma, pos)` da solo non basta: in 158 casi su 155.287 restituisce sense key duplicate (forme ridotte che portano allo stesso synset, es. `abcs` → `abc`) o in più (synset che contengono la stessa parola con e senza maiuscola, es. `Earth` ed `earth`). La regola "un candidato per synset, con la prima parola del synset che coincide con il lemma" riproduce `candidatesWN30.txt` in tutti i 155.287 casi, ordine compreso.

## D-008 — Statistiche descrittive: modulo + script (2026-10-20)
**Contesto**: le statistiche dei dataset servono per il report e, con le stesse suddivisioni (per PoS e per numero di candidati), per l'analisi dei risultati in Fase 4.
**Opzioni considerate**:
- A. **Modulo + script**: `src/wsd_agent/stats.py` calcola, `scripts/dataset_stats.py` stampa tabelle Markdown. Pro: funzioni testate contro il paper, riusabili. Contro: due file.
- B. **Solo uno script**. Pro: il più semplice. Contro: niente test; da riscrivere in Fase 4.
- C. **Notebook Jupyter**. Pro: visivo. Contro: difficile da testare, nuova dipendenza, confronto in git scomodo.

**Decisione**: A.
**Motivazione**: le suddivisioni per PoS e per numero di candidati torneranno nell'analisi degli errori.
**Conseguenze**:
- definizioni come in Raganato et al. (2017): *word types* = coppie (lemma, PoS) diverse; *sense types* = sense key diverse nel gold; ambiguità = candidati totali / istanze. Verificate contro le Tabelle 1 e 3 del paper (`tests/test_stats.py`);
- fasce di polisemia: 1, 2-3, 4-7, 8-15, 16+ candidati;
- nasce la cartella `scripts/` per i comandi da lanciare a mano.

## D-009 — Run: una cartella per run, scorer ufficiale lanciato da Python (2026-10-27)
**Contesto**: ogni sistema deve salvare le sue risposte nel formato dello scorer ed essere valutato; `CLAUDE.md` chiede di registrare configurazione, versioni e data di ogni run.

**Organizzazione dei run in `results/`**:
- A. **Una cartella per run** (`predictions.key`, `score.txt`, `config.json`). Pro: ogni run è completo e autonomo. Contro: molte cartelle col tempo.
- B. **File piatti più un registro CSV**. Pro: tutto in vista. Contro: le configurazioni complesse stanno male in una riga; rilanciare sovrascrive.
- C. **Solo il file delle predizioni**. Pro: minimo. Contro: non rispetta `CLAUDE.md`.

**Come chiamare lo scorer**:
- A. **Lanciare `Scorer.java` da Python**. Pro: numeri ufficiali. Contro: serve Java; una sola cifra decimale.
- B. **Riscriverlo in Python**. Pro: veloce, più decimali, suddivisioni per PoS. Contro: va verificato contro l'ufficiale e non lo sostituisce.
- C. **Entrambi**. Contro: lavoro in più che serve solo in Fase 4.

**Decisione**: A + A.
**Motivazione**: run tracciabili uno per uno; i numeri vengono sempre dallo scorer ufficiale.
**Conseguenze**:
- codice in `src/wsd_agent/predictions.py`; cartelle `results/<data>_<ora>_<sistema>_<dataset>/` (l'ora evita di sovrascrivere un run rilanciato lo stesso giorno);
- `config.json` registra sistema, dataset, parametri, punteggio, data e versioni (Python, pacchetto, NLTK, Java, commit git e se c'erano modifiche non committate, `git_dirty`). I run da citare nel report vanno fatti con `git_dirty: false`;
- lo scorer viene compilato da solo in `build/scorer/` se manca, con `--release` pari alla versione del `java` installato;
- un output dello scorer con `NaN` o con righe "not complete" è trattato come errore, non come punteggio;
- uno scorer Python, verificato contro quello ufficiale, si valuterà in Fase 4 per le suddivisioni per PoS e polisemia.

## D-010 — Baseline MFS su SemCor: riproduzione esatta del paper (2026-10-27)
**Contesto**: l'MFS calcolato su SemCor richiede tre scelte che il paper non descrive: cosa fare con i lemmi mai visti in SemCor, come contare le righe di SemCor con più gold key, come sciogliere i pareggi. Le abbiamo ricostruite confrontando le nostre risposte con `Output_Systems_ALL/MFS_semcor.key`.

**Lemmi mai visti in SemCor** (670 istanze di ALL), punteggi su ALL con lo scorer ufficiale:
- A. **Come il paper**: un solo candidato → quello; più candidati → nessuna risposta (448 risposte, 222 astensioni). F1 64,8.
- B. **Astensione su tutti**. F1 60,4.
- C. **Ripiego sul primo senso di WordNet**. F1 65,5.

**Righe con più gold key**: contare tutte le sense key della riga (con questo conteggio la risposta del paper è sempre fra i sensi più frequenti) oppure solo la prima (18 risposte del paper non sarebbero fra i più frequenti).

**Pareggi** (190 istanze di ALL), quante scelte del paper riproduce ciascuna regola:

| Regola | Pareggi riprodotti |
|---|---|
| Ordine di WordNet | 78 / 190 |
| Ordine alfabetico delle sense key (min / max) | 87 / 96 |
| Prima / ultima apparizione in SemCor | 73 / 104 |
| Ordine di una `HashMap` di Java (primo / ultimo massimo) | 72 / 106 |
| **Ordine di un dizionario di CPython 2.7, primo massimo** | **190 / 190** |

**Decisione**: A, senza parametri; tutte le sense key; pareggi con l'ordine di un dizionario di CPython 2.7.
**Motivazione**: scelta di Antonio: riprodurre esattamente il sistema del paper.
**Conseguenze**:
- codice in `src/wsd_agent/baselines.py` (`SemCorMFS`, `wn_first_sense`); la classe `_Python2DictOrder` riproduce la funzione di hash delle stringhe e la tabella di un dizionario di CPython 2.7 (64 bit);
- le risposte su ALL sono identiche a `MFS_semcor.key` (7.031 su 7.031) e quelle del primo senso a `WNFirstsense.key` (7.253 su 7.253), verificato da `tests/test_baselines.py`;
- su ALL: MFS P 65,9, R 63,8, F1 64,8; primo senso di WordNet F1 65,2, come la Tabella 4 del paper;
- il paper usava quindi, con ogni probabilità, un programma in Python 2: è una deduzione dai dati, non un'informazione del paper;
- la variante C (ripiego sul primo senso) non è implementata; se servirà come fallback dell'agente si deciderà in Fase 3.

## D-011 — Simplified Lesk (2026-10-27)
**Contesto**: il Simplified Lesk delle slide lascia aperti alcuni dettagli che cambiano il risultato.
**Scelte di Antonio** (opzioni scartate fra parentesi):
1. **Lemmi** da entrambe le parti (non le parole così come sono scritte).
2. **Parole ignorate**: la lista di stopword inglesi di NLTK (198 parole); in più il contesto contiene solo le parole marcate dal dataset come NOUN, VERB, ADJ, ADV (non una lista scritta da noi).
3. **Contesto**: la frase (non una finestra di k parole, né le frasi vicine).
4. **Sovrapposizione**: numero di parole diverse in comune (non contando le ripetizioni).
5. **Pareggi e zero sovrapposizioni**: vince il senso che viene prima nell'ordine di WordNet, quindi senza sovrapposizioni la risposta è il primo senso (non l'MFS su SemCor, che si astiene su 222 istanze).

**Dettagli di implementazione** (`src/wsd_agent/lesk.py`):
- nelle definizioni non conosciamo la categoria grammaticale delle parole, e `morphy()` senza categoria prova prima il nome e si ferma: *was* → *wa*, *costs* resta *costs*. Ogni parola delle definizioni è quindi sostituita da tutte le sue forme base (nome, verbo, aggettivo, avverbio) più sé stessa;
- il lemma da disambiguare è tolto dalle firme: molti esempi contengono la parola stessa ("The team **reported** …") e darebbero un punto a ogni senso che la contiene;
- i lemmi di più parole del dataset (es. `point_out`) restano interi, quindi non combaciano con le parole singole delle definizioni.

**Risultati** (scorer ufficiale; il paper non riporta il Simplified Lesk): senseval2 64,3; senseval3 60,8; semeval2007 52,1; semeval2013 61,3; semeval2015 65,9; **ALL 62,2**.

**Analisi su ALL**: delle 5.937 istanze con più candidati, 3.947 (66%) non hanno nessuna parola in comune con alcun senso e ricevono il primo senso; delle 1.990 con sovrapposizioni, 1.800 si decidono su una sola parola. Dove la risposta di Lesk è diversa dal primo senso (1.342 istanze) ha ragione Lesk in 317 casi e il primo senso in 537: il saldo, −220 istanze, è esattamente la differenza fra 65,2 e 62,2.

## D-012 — Extended Lesk (2026-10-27)
**Contesto**: estendere la firma di Simplified Lesk con le definizioni dei synset collegati, come il Lesk esteso del paper (Banerjee e Pedersen 2003, con pesi tf-idf). Le varianti sono state confrontate solo sul dev set (semeval2007).

**Prove sul dev set** (F1 con ripiego sul primo senso; riferimento: primo senso 55,2, Simplified Lesk 52,1):

| Firma | Istanze ambigue con coincidenze | Conteggio | Pesi idf |
|---|---|---|---|
| Solo il senso | 161 / 429 | 52,1 | 52,3 |
| + iperonimi | 207 / 429 | 47,7 | — |
| + iperonimi e iponimi | 282 / 429 | 48,8 | 47,9 |
| + tutte le relazioni | 287 / 429 | 48,8 | 47,3 |

Estendere aumenta le coincidenze ma peggiora l'F1. Due correzioni provate e scartate: dividere il punteggio per la lunghezza della firma (peggiora, fino a 40,9); abbandonare il primo senso solo con almeno 2 o 3 parole in comune (si avvicina a 55,2 solo perché Lesk smette di decidere). In ogni configurazione, quando Lesk sceglie un senso diverso dal primo ha ragione meno spesso del primo senso (con iperonimi e iponimi: 36 contro 65).

**Scelte di Antonio** (opzioni scartate fra parentesi):
1. **Relazioni**: iperonimi e iponimi, comprese le istanze (non tutte le relazioni, non solo gli iperonimi).
2. **Pesi**: due varianti, conteggio e idf (non una sola). idf(w) = log(N / df(w)), con N = 117.659 synset e df(w) = numero di definizioni (con esempi) che contengono w.
3. **Soglia**: nessuna.
4. **Confronto**: firma estesa contro le parole della frase (non l'originale di Banerjee e Pedersen, che estende anche le parole del contesto con le definizioni di tutti i loro sensi: più indizi, ma rumore dai sensi sbagliati e centinaia di confronti per istanza).
5. **Senza ripiego**: se nessun senso ha parole in comune, nessuna risposta (salvo un solo candidato). È la variante confrontabile con il Lesk esteso del paper, che si astiene; quella con ripiego non è tenuta.

**Risultati** (scorer ufficiale):

| Dataset | Conteggio | idf | Paper (Lesk esteso) |
|---|---|---|---|
| senseval2 | 50,4 | 49,1 | 50,6 |
| senseval3 | 44,3 | 43,1 | 44,5 |
| semeval2007 | 33,6 | 32,5 | 32,0 |
| semeval2013 | 52,6 | 50,4 | 53,6 |
| semeval2015 | 52,1 | 50,6 | 51,0 |
| ALL | 48,6 (P 61,4, R 40,2) | 47,1 | 48,7 (P 55,1, R 43,7) |

**Conseguenze**:
- codice in `src/wsd_agent/lesk.py` (`ExtendedLesk`, `gloss_idf`); Simplified Lesk resta con il ripiego sul primo senso (D-011);
- l'F1 è vicina a quella del paper, ma non è lo stesso sistema: il paper risponde a 5.755 istanze, noi a 4.746, con precision più alta e recall più bassa. Il codice del paper non è disponibile, quindi non è riproducibile risposta per risposta;
- i pesi idf peggiorano su tutti i dataset;
- le firme estese restano materiale utile per l'agente (Fase 3): un LLM può valutare una coincidenza invece di contarla.

## D-013 — Similarità semantica: il Lesk esteso + embeddings del paper (2026-10-27)
**Contesto**: lo step "similarità semantica contesto ↔ gloss" della roadmap. Prima prova, sul dev set: Sentence-BERT da solo (frase contro definizione, coseno). F1 da 40,0 (MiniLM, sola definizione) a 44,0 (MPNet, definizione + esempi), contro 55,2 del primo senso: la sola somiglianza ignora quanto un senso è comune.

**Opzioni considerate**: (A) solo embeddings; (B) embeddings più una variante combinata con la frequenza dei sensi; (C) solo la variante combinata; poi, su richiesta di Antonio, (D) **solo il metodo del paper**, il "Lesk esteso + embeddings" (Leskext+emb, Basile, Caputo e Semeraro, COLING 2014), che combina proprio somiglianza e frequenza.

**Decisione**: D. Per i vettori, (A) quelli originali del loro repository (scartati: Sentence-BERT, che non è il loro metodo; vettori pubblici word2vec/GloVe). Per il contesto, (A) il documento intero, la loro configurazione migliore (scartata: la frase).
**Motivazione**: scelta di Antonio: riprodurre il metodo del paper.

**Il metodo** (`src/wsd_agent/lesk_emb.py`), dall'articolo e dal loro codice (`RevisedLesk.java`), dove l'articolo non dice abbastanza:
- definizione estesa: definizione del senso (peso 2) + definizioni di tutti i synset collegati a distanza 1, tranne i contrari (peso 1); ogni parola pesa h × IGF × peso, con IGF = 1 + log₂(|S| / gf), calcolato fra i sensi della parola;
- vettore della definizione = somma pesata dei vettori delle parole; vettore del contesto = somma dei vettori delle parole di contenuto del documento, senza la parola da disambiguare; entrambi normalizzati;
- punteggio = 0,5 × coseno + 0,5 × p(s | w), con p(s | w) = (t + 1) / (#w + |S|) sui conteggi di WordNet;
- come nel loro codice: parole così come sono scritte, in minuscolo (i vettori sono indicizzati per forma, non per lemma); solo le 33 stopword di Lucene 3.6.

**Differenze inevitabili dal sistema del paper**:
- niente BabelNet (licenza; il loro codice usa BabelNet 1.1): solo le definizioni di WordNet, non quelle di Wikipedia, e le relazioni di WordNet;
- usiamo la sola definizione del synset, senza esempi, assumendo che le "glosse" di BabelNet per WordNet siano le definizioni (non verificato);
- vettori: il file del loro repository ha 400 dimensioni, l'articolo ne descrive 200;
- la loro probabilità per gli aggettivi tratta separatamente principali e satelliti; noi li consideriamo insieme;
- la tokenizzazione di Lucene è approssimata con un'espressione regolare.

**Risultati** (scorer ufficiale, risponde sempre):

| Dataset | Nostro | Paper |
|---|---|---|
| senseval2 | 70,4 | 63,0 |
| senseval3 | 66,4 | 63,7 |
| semeval2007 | 56,5 | 56,7 |
| semeval2013 | 67,5 | 66,2 |
| semeval2015 | 70,1 | 64,6 |
| ALL | **67,8** | 63,7 |

**Analisi su ALL**: contesto = frase 66,8; contesto = 5 parole per lato (il default del loro codice) 66,5; solo somiglianza 54,0; solo frequenza 65,1 (≈ primo senso). Il contesto spiega circa 1,3 punti della differenza con il paper; il resto non è verificabile (BabelNet, versione dei vettori). È la prima baseline sopra il primo senso (+2,6), e solo grazie alla combinazione: la somiglianza da sola è molto sotto, la frequenza da sola è il primo senso.

**Conseguenze**:
- nuova dipendenza di dati: `data/basile_dsm/termvectors_en.bin` (sezione 14 di `DATA_NOTES.md`);
- `Document.instances()` in `corpus.py`, perché il contesto è il documento;
- sentence-transformers e PyTorch (CPU) restano installati per il tool di similarità dell'agente (Fase 3), non usati dalle baseline;
- per l'agente: combinare un indizio di significato e uno di frequenza batte entrambi, ed è ciò che l'LLM dovrà fare con i tool.

## D-014 — Naive Bayes su SemCor, in versione minima (2026-10-27)
**Contesto**: il paper non riporta Naive Bayes. Opzioni: (A) versione minima, con scelte fissate subito, più i sistemi supervisionati del paper come righe di riferimento; (B) niente Naive Bayes, solo le righe del paper; (C) versione completa con varianti esplorate.
**Decisione**: A.
**Motivazione**: è il metodo supervisionato delle slide del corso sulla WSD; costa poco perché riusa il conteggio su SemCor dell'MFS; il tempo resta per la Fase 3.

**Il metodo** (`src/wsd_agent/naive_bayes.py`): ŝ = argmax log P(s) + Σⱼ log P(fⱼ | s), con P(s) = count(s, w) / count(w) e P(fⱼ | s) = (count(fⱼ, s) + 1) / (count(s) + |V|). Senza contesto si riduce all'MFS.

**Scelte** (fissate con Antonio):
1. feature: lemmi delle parole di contenuto della frase, senza stopword NLTK né la parola stessa, ognuna una volta (il contesto di Simplified Lesk);
2. smoothing +1, **ignorando le parole mai viste con quel lemma in SemCor**. Con lo smoothing "da manuale" ogni parola mai vista favorisce i sensi con pochi esempi (denominatore più piccolo): su *reported* sceglierebbe il #3, senza alcun indizio a favore. Dev set, con ripiego sul primo senso per i lemmi mai visti: 38,5 senza la correzione, 57,8 con; con +0,1 invece di +1: 54,1;
3. tutte le sense key delle righe di SemCor;
4. lemmi mai visti in SemCor: come l'MFS (un solo candidato → quello; altrimenti nessuna risposta), così la differenza con l'MFS misura solo il contributo del contesto;
5. sensi mai visti in SemCor: P(s) = 0, mai scelti;
6. pareggi: il senso che viene prima in WordNet.

**Risultati** (scorer ufficiale): senseval2 66,5; senseval3 67,6; semeval2007 57,0; semeval2013 63,5; semeval2015 67,9; **ALL 65,7** (P 66,8, R 64,7, 7.031 risposte). Rispetto all'MFS (64,8 su ALL, stesse risposte date) il contesto aggiunge 0,9 punti.

**Righe di riferimento del paper**: IMS, IMS-s+emb e Context2Vec addestrati su SemCor, valutati con il nostro scorer dai file di `Output_Systems_ALL/` (per ogni dataset, le righe con il suo prefisso). Le 18 F1 coincidono con le Tabelle 2 e 4 (ALL: 68,4, 69,6, 69,0).

## D-015 — Modello LLM: Gemma 4 26B sull'API gratuita di Google AI Studio (2026-10-28)
**Contesto**: niente API dell'università e nessuna spesa. Account Google AI Studio, piano gratuito (limiti per progetto, letti dalla pagina dei limiti di AI Studio il 2026-10-27; Google li dichiara "non garantiti"):

| Modello | Richieste/min | Token/min | Richieste/giorno |
|---|---|---|---|
| Gemma 4 26B / 31B | 30 | 16K | 14.400 |
| Gemini 3.5 / 3.1 Flash Lite | 15 | 250K | 500 |
| Gemini Flash (2.5, 3, 3.6, 3.8), 2.5 Flash Lite | 5–10 | 250K | 20 |
| Modelli Pro | 0 | 0 | 0 |

Il carico: dev set 429 istanze polisemiche, ALL 5.937; l'agente fa più chiamate per istanza. Solo i Gemma hanno una quota giornaliera sufficiente.

Opzioni: (A) Gemma 4 26B (`gemma-4-26b-a4b-it`); (B) Gemma 4 31B (`gemma-4-31b-it`); (C) Gemini 3.5 Flash Lite; (D) modello locale.

**Prova di affidabilità** (2026-10-27, esplorativa, fuori dal repo): prime 50 istanze polisemiche del dev set, prompt diretto (frase con la parola tra parentesi quadre, sensi numerati con definizione ed esempi, "rispondi solo con il numero"), temperatura 0, al più 5 tentativi per istanza, i due modelli in parallelo, 67,5 minuti in tutto.

| | Gemma 4 31B | Gemma 4 26B |
|---|---|---|
| Istanze con risposta | 34/50 | 49/50 |
| …al primo tentativo | 12 | 28 |
| Richieste inviate / fallite | 157 / 123 (500: 99, 503: 24) | 86 / 37 (500: 32, 504: 5) |
| Latenza delle risposte, mediana / max | 35 s / 93 s | 43 s / 147 s |
| Risposte nel formato richiesto | 34/34 | 49/49 |
| Corrette | 23/50 | **38/50** |

Sulle stesse 50 istanze: primo senso di WordNet 29, MFS SemCor 29, Naive Bayes 24, Lesk esteso + embeddings 34. Il 26B risponde "1" in 30 casi su 49; rispetto al primo senso è giusto dove il primo senso sbaglia 13 volte, il contrario 3. Con 50 istanze l'incertezza è di circa ±12 punti: è un segnale, non un risultato.
Una prova precedente di 5 chiamate per modello: Flash Lite 3.5 5/5 (anche output JSON con schema e tool calling); i Gemma riescono nel tool calling ma l'output JSON con schema ha sempre dato errore 500.

**Decisione**: A, Gemma 4 26B come modello principale. Il 31B è scartato (un'istanza su tre senza risposta). Gemini 3.5 Flash Lite resta il ripiego, usabile solo sul dev set (500 richieste al giorno); il modello locale è il piano B se l'API gratuita diventa inutilizzabile.
**Motivazione**: è l'unico con quota sufficiente che risponda in modo affidabile dopo i tentativi; formatta sempre bene la risposta; sul campione è il più accurato.

**Conseguenze**:
- il collo di bottiglia è la lentezza del server (≈ 0,75 istanze al minuto in sequenza), non la quota: servono tentativi con attesa crescente, cache su disco e richieste in parallelo; il prossimo passo misura quanto parallelismo il server regge;
- niente output JSON con schema: risposte in testo, validate dal codice;
- i limiti e i modelli disponibili possono cambiare: ogni run registra il modello e la data in `config.json`.

**Aggiornamento (2026-10-29): parallelismo e ragionamento interno.**
Prova di parallelismo (esplorativa): istanze polisemiche 51–100 del dev set, stesso prompt, al più 30 richieste al minuto in totale. Con 5 e con 10 richieste contemporanee il server ha dato gli stessi errori, e a temperatura 0 le risposte sono identiche nei due giri (46/46). Le 46 risposte riuscite arrivano in 7,5 minuti con 5 richieste e in 2,4 con 10. Le altre 4 istanze (*live*, *consider*, *make*, *thing*) scadono sempre dopo 180 s.
La causa: Gemma 4 **ragiona prima di rispondere** (testo di "pensiero" non mostrato nella risposta, `thoughts_token_count` nei metadati). Su *consider* oscilla fra il senso 2 ("give careful consideration to") e il 5 ("think about carefully; weigh") finché il server lo interrompe; anche nei casi normali sono ≈ 1.500 token e ≈ 38 s per rispondere "2". L'API accetta per Gemma 4 solo `thinking_level` HIGH (il default) e MINIMAL (ragionamento spento); `thinking_budget` e il livello LOW danno errore 400.

| Stesse 50 istanze | Ragionamento acceso (HIGH, 10 in parallelo) | Ragionamento spento (MINIMAL, 5 in parallelo) |
|---|---|---|
| Istanze con risposta | 46/50 | 50/50 |
| Latenza mediana | 10 s (fino a 180 s) | 0,7 s |
| Durata | 17 min | 2,7 min |
| Corrette | 38/50 | 38/50 |

Sulle 46 istanze con entrambe le risposte, le due modalità scelgono lo stesso senso 42 volte. Sulle 4 istanze bloccate, la modalità spenta risponde ma sbaglia tutte e 4.
Opzioni: (A) ragionamento sempre spento; (B) sempre acceso, con un tetto di lunghezza e ripiego sulla modalità spenta; (C) spento come default per lo sviluppo, e il ragionamento come **variabile dell'esperimento**, misurata sul dev set completo nella baseline con prompt diretto.
**Decisione**: C.
**Motivazione**: 50 istanze non bastano per dire se il ragionamento aiuta. Misurarlo sul dev set costa circa un'ora di run in più, gratis, e dà un risultato da discutere ("il ragionamento interno dell'LLM aiuta la WSD a grana fine?").
**Conseguenze**: `thinking_level` è un parametro registrato nel `config.json` di ogni run; con il ragionamento acceso servono un tetto alla lunghezza della risposta e un timeout, perché i casi in cui il modello oscilla non blocchino il run.

**Risultati sul dev set (2026-10-29)**: `scripts/run_llm_direct.py`, Gemma 4 26B, prompt diretto (D-016), `max_output_tokens` 4096, scorer ufficiale.

| Modalità | P | R | F1 | Senza risposta | Durata | Run in `results/` |
|---|---|---|---|---|---|---|
| Ragionamento spento (MINIMAL, 5 in parallelo) | 77,1 | 76,9 | **77,0** | 1 (risposta non valida) | 39 min | `2026-10-29_104734_llm-direct-minimal_semeval2007` |
| Ragionamento acceso (HIGH, 10 in parallelo) | 85,4 | 77,4 | **81,2** | 43 (ragionamento tagliato a 4096 token) | 36 min | `2026-10-29_104756_llm-direct-high_semeval2007` |

Il primo lancio aveva lasciato 4 istanze (MINIMAL) e 2 (HIGH) senza risposta per errori del server ripetuti, con F1 76,7 e 80,9 (cartelle `2026-10-29_100052_…` e `2026-10-29_103652_…`, che contengono anche durata, richieste e token di quel lancio). Rilanciando gli stessi comandi sono state ritentate solo quelle; tutto il resto è venuto dalla cache. I run ufficiali sono quelli completati. Le 43 istanze tagliate non sono state ritentate: la risposta vuota è un comportamento del modello, non un guasto, ed è in cache.
- Confronto appaiato sulle 386 istanze polisemiche con una risposta in entrambe le modalità: MINIMAL 310 corrette, HIGH 326; stessa risposta 346 volte; HIGH giusto dove MINIMAL sbaglia 26 volte, il contrario 10 (McNemar esatto, bilaterale: p = 0,011).
- Le 43 istanze tagliate sono quelle difficili: 35 verbi, mediana 10 sensi (6 sul dev set); MINIMAL ne indovina 14 (33%).
- Token di ragionamento (HIGH): 530.670 in tutto, mediana 655 per istanza; mediana 515 quando la risposta è giusta, 1.331 quando è sbagliata. Un ragionamento lungo segnala incertezza.
- Ripiegare su MINIMAL quando HIGH non risponde dà 366/455 corrette (P ≈ R ≈ 80,5): **non** migliora la F1 di HIGH (81,2), perché su quelle istanze MINIMAL sbaglia due volte su tre.
- Una risposta non valida (MINIMAL) segnala un errore di annotazione: in "they [line] the pockets of political insiders" il dataset annota *line* come nome (gold `line%1:10:01::`), ma è un verbo; il modello lo dice invece di dare un numero.
- Limite da riportare: SemEval-2007 è pubblico dal 2007 e potrebbe essere nei dati di addestramento del modello (contaminazione), non verificabile.

## D-016 — Baseline LLM con prompt diretto: le scelte (2026-10-29)
**Contesto**: la prima baseline con l'LLM, senza tool: una chiamata per istanza, con il prompt della prova di affidabilità (D-015).
**Decisioni** (le raccomandate, scelte da Antonio):
1. **Ordine dei sensi**: quello di WordNet. Il modello può quindi sfruttare l'indizio implicito "il senso 1 è il più frequente". Mescolarli con seed fisso sarà un'ablation (Fase 4). Scartato per ora: ordine mescolato.
2. **Istanze con un solo candidato**: risposte senza chiamare il modello. Non c'è nulla da scegliere, e si risparmiano chiamate. Scartato: mandarle comunque.
3. **Risposta non valida o assente** (non è un numero di senso, è fuori intervallo, o tutti i tentativi falliscono): nessuna risposta per l'istanza, senza ripiego, così precisione e recall misurano solo il modello. Il ripiego arriverà con l'agente. Scartato: ripiego sul primo senso.
4. **Cache delle risposte**: `cache/llm.jsonl`, esclusa da git. La chiave è l'impronta SHA-256 di modello, temperatura, `thinking_level`, `max_output_tokens` e prompt; si salvano solo le risposte arrivate, mai gli errori. Scartato: cache dentro `results/`, perché vale per tutti i run.

**Implementazione**:
- `src/wsd_agent/llm.py`: client con cache, limite di 30 richieste al minuto condiviso fra i thread, tentativi ripetuti e richieste in parallelo;
- `src/wsd_agent/direct_prompt.py`: prompt e lettura della risposta. La risposta deve essere solo il numero; si accettano anche "5." e "Sense 5", non "2 or 5";
- `scripts/run_llm_direct.py`: salva il run con `outcomes.jsonl`, una riga per istanza con risposta grezza, tentativi, latenza e token di ragionamento;
- `max_output_tokens` = 4096 in entrambe le modalità: con HIGH taglia i ragionamenti che oscillano, con MINIMAL non ha effetto.
Si usa direttamente la libreria `google-genai`. Se l'agente userà questo client o l'integrazione di LangChain si decide allo step dell'architettura.

## D-017 — I tool dell'agente (2026-10-29)
**Contesto**: lo step "tool wrappati per LangGraph", prima di scegliere l'architettura del grafo.
**Decisioni** (le raccomandate, scelte da Antonio):
1. **Cinque tool**, tutti locali, deterministici e gratuiti:
   - `sense_frequency`: conteggi dei sensi in SemCor (MFS);
   - `lesk_overlap`: parole in comune fra frase e definizione ed esempi (Simplified Lesk);
   - `lesk_emb_scores`: 0,5 · coseno(gloss, documento) + 0,5 · p(s|w), Basile et al. 2014 (D-013);
   - `semcor_examples(sense)`: fino a 2 frasi di SemCor annotate con quel senso, con la parola tra parentesi quadre e tagliate a 40 parole intorno a essa;
   - `related_senses(sense)`: sinonimi, iperonimi con definizione, fino a 5 iponimi.

   Scartati per ora: Naive Bayes, che si sovrappone a frequenza ed esempi, e la similarità Sentence-BERT, troppo debole da sola (40–44 sul dev set). Si possono aggiungere se l'ablation mostra che manca qualcosa.
2. **Output in testo compatto**, una riga per senso numerata come nel prompt. Scartato: JSON. Motivo: è più leggibile per il modello e corto, e il piano gratuito ha 16K token al minuto. Lunghezze misurate sulle 429 istanze polisemiche del dev set, in parole (mediana / massimo): prompt diretto 172 / 1.008; `sense_frequency` 19 / 105; `lesk_overlap` 23 / 109; `lesk_emb_scores` 47 / 305; `semcor_examples` 55 / 101; `related_senses` 24 / 58.
3. **Due livelli** (`src/wsd_agent/tools.py`): la classe `WSDTools` restituisce dati (dataclass), è testabile senza LLM e chiamabile da una pipeline; `langchain_tools(tools, instance)` crea i wrapper `@tool` di LangChain **legati a un'istanza**, così il modello non deve passare frase o lemma, solo il numero del senso dove serve. Un numero di senso inesistente diventa un messaggio per il modello, non un'eccezione. Scartato: solo wrapper `@tool`.

**Nota**: la "frequenza" di `lesk_emb_scores` viene dai conteggi di WordNet, che a loro volta derivano in gran parte da SemCor. Quindi non è un indizio del tutto indipendente da `sense_frequency`.

**Dipendenze**: `langgraph==1.2.18`, che porta con sé `langchain-core` 1.7.1 (versioni verificate su PyPI il 2026-10-29). `langchain-google-genai` 4.4.2 è compatibile con il nostro `google-genai` 2.33.0, riconosce i modelli Gemma e passa `thinking_level`: se usarlo si decide con l'architettura.

## D-018 — Architettura del grafo: ibrida, un'istanza per esecuzione (2026-10-29)
**Contesto**: dal prompt diretto (D-015, D-016) all'agente LangGraph con i tool di D-017. Vincoli: 30 richieste al minuto, 16K token al minuto, 14.400 richieste al giorno; ALL ha 5.937 istanze polisemiche; esame a metà novembre.
Opzioni:
- (A) **pipeline**: tutti i tool sempre nel prompt, una chiamata;
- (B) **ReAct**: il modello sceglie i tool in un ciclo, 2–5 chiamate per istanza, ≈ 18.000 richieste su ALL;
- (C) **ibrida**: risposta veloce, poi un router; approfondimento con i tool solo in caso di disaccordo.

**Dato a supporto** (dev set, 429 istanze polisemiche, run di D-015): la risposta veloce (ragionamento spento) coincide con MFS e con Lesk+emb in 202 casi, ed è giusta in 179 (89%); con il ragionamento acceso, su quelle stesse istanze, 173. Nelle 227 in disaccordo è giusta in 145 (64%). Composizione del disaccordo:
- 114 casi in cui il modello è giusto e i due tool sbagliati;
- 31 in cui sono giusti il modello e un tool;
- 34 in cui il modello è sbagliato e un tool giusto;
- 48 in cui sbagliano tutti.

Fra i 202 casi d'accordo, 23 sono errori comuni a tutti e tre.
**Decisione**: C, un'istanza per esecuzione del grafo. Scartato: una frase per esecuzione, perché richiede risposte multiple da validare e rende meno pulito il confronto con il prompt diretto.
**Grafo** (versione 1): prepara (candidati e tool, in locale) → risposta veloce (prompt diretto, ragionamento spento) → router (arco condizionale: risposta = MFS = Lesk+emb?) → accetta, oppure approfondimento (una chiamata con prompt e indizi dei tool) → validazione. Nello stato resta la strada presa da ogni istanza (accettata / approfondita), per l'analisi.
**Versione 2, se c'è tempo**: l'approfondimento come ciclo ReAct, in cui il modello sceglie i tool. Il confronto con la versione 1 risponde alla domanda "conviene lasciar scegliere i tool al modello?".
**Rischio principale**: l'approfondimento può correggere al più 82 errori (34 + 48), ma può rovinare 145 risposte giuste (114 + 31). Il prompt deve presentare gli indizi come informazione da pesare, non come voti da seguire. Il router è stato derivato sul dev set: la regola è semplice e senza soglie, e la valutazione finale avviene sugli altri dataset.
**Costo stimato**: dev set 227 chiamate nuove (le risposte veloci sono già in cache); ALL ≈ 9.100 richieste.
**Client LLM** (stessa data): opzioni (a) il nostro `llm.py` per la versione 1, e il client LangChain `ChatGoogleGenerativeAI` solo per la versione 2 (ReAct), dove serve il tool calling nativo; (b) client LangChain subito per tutto; (c) tool calling aggiunto a mano al nostro client. **Decisione**: (a). **Motivazione**: la versione 1 fa solo chiamate "testo in, testo out"; la risposta veloce usa lo stesso prompt del prompt diretto, quindi stessa chiave di cache: le 429 risposte del dev set sono gratis e identiche a quelle della baseline, e il confronto agente contro prompt diretto è pulito. LangGraph non impone un client: un nodo è una funzione Python. Con la versione 2 servirà un adattatore della nostra cache su disco per LangChain (`BaseCache`) e il suo `InMemoryRateLimiter`.

## D-019 — Agente ibrido, versione 1: i dettagli (2026-10-29)
**Contesto**: realizzazione della versione 1 di D-018 (`src/wsd_agent/agent.py`, `scripts/run_agent.py`).
**Decisioni** (le raccomandate, scelte da Antonio):
1. **Esempio e sinonimi per tutti i sensi** nel prompt di approfondimento. Scartato: solo per i sensi "proposti" (risposta veloce, MFS, Lesk+emb) più i 3 più frequenti in SemCor. Motivo: mostrarli solo per alcuni sensi è già un suggerimento implicito, e su 229 istanze in disaccordo del dev set ne escluderebbe il senso giusto in 26 (11%). Lunghezza del prompt in parole (mediana / massimo): 638 / 3.449 contro 491 / 1.704.
2. **La risposta veloce non viene mostrata** nell'approfondimento: il modello decide da capo con gli indizi, per evitare che si ancori alla prima risposta. La variante "prima avevi scelto X" si potrà provare sul dev set.
3. **Ragionamento nell'approfondimento**: prima spento, poi acceso come secondo run (come D-015). La risposta veloce ha sempre il ragionamento spento: è la stessa richiesta del prompt diretto, quindi la stessa voce di cache.
4. **Risposta d'approfondimento non valida o assente**: si tiene la risposta veloce (strada `fallback`).

**Dettagli di realizzazione**:
- il voto MFS del router viene da `sense_frequency`: il senso con più occorrenze in SemCor; nei pareggi vince il senso che viene prima in WordNet; per una parola mai vista in SemCor non c'è voto, e l'istanza va in approfondimento. Le istanze in disaccordo sul dev set diventano così 229, contro le 227 calcolate con la baseline MFS, che spezza i pareggi come il paper;
- il prompt di approfondimento è il prompt diretto senza l'ultima riga, seguito dagli indizi. Gli indizi sono preceduti da "*Each one is imperfect: weigh it, do not just follow the majority*" e, dopo la frequenza, da "*Frequent senses are not always the right ones*";
- per gli esempi: una frase di SemCor per senso. Se una frase è annotata con due sensi, compare per entrambi;
- le istanze girano in parallelo (`--workers`). La risposta veloce e l'approfondimento usano lo stesso client con `LLM.with_config`, quindi condividono cache e limite di 30 richieste al minuto. Il nodo `prepare` gira un'istanza alla volta, perché il lettore WordNet di NLTK carica i file in modo pigro e non è sicuro con più thread: la prima prova in parallelo si è fermata con un errore dentro `lemma_from_key`;
- ogni run salva `outcomes.jsonl`, con la strada di ogni istanza e tutte le risposte, e `graph.mmd`, il grafo in formato Mermaid.

**Prova su 20 istanze del dev set**: 12 accettate, 8 approfondite, una delle quali ha cambiato risposta. Su *make* ("We have [made] no such statement") l'approfondimento ha confermato il 16, che è giusto, nonostante frequenza e Lesk+emb puntino ad altri sensi.

**Correzione (2026-10-30): ordine degli iperonimi.** Rilanciando i run per recuperare tre approfondimenti falliti, sono partite più richieste del previsto: 8 prompt di approfondimento su 429 cambiavano da un'esecuzione all'altra. La causa è che NLTK tiene le relazioni di un synset in un `set`, e l'ordine di un set di stringhe cambia a ogni avvio di Python (randomizzazione degli hash). Così l'ordine degli iperonimi nel prompt variava, ad esempio per *woman*: "female, female person; adult, grownup" oppure "adult, grownup; female, female person". Per gli iponimi, di cui si mostrano al massimo 5, cambiava addirittura quali venivano mostrati. Ora `related_senses` li ordina per nome del synset. Verifica: i 429 prompt costruiti con tre valori diversi di `PYTHONHASHSEED` sono identici, e il rilancio dopo il commit ha inviato zero richieste. Scartato: fissare `PYTHONHASHSEED` negli script, che nasconde il problema invece di risolverlo. Il caso è istruttivo anche per il modello: per *ownership* (d001.s009.t000), con ragionamento acceso, un ordine degli iperonimi faceva superare i 4096 token, l'altro dava una risposta (giusta).

**Risultati sul dev set (2026-10-30)**: `scripts/run_agent.py`, commit c782026, scorer ufficiale. Le risposte veloci vengono tutte dalla cache del prompt diretto.

| Sistema | Giuste su 455 | P | R | F1 |
|---|---|---|---|---|
| Prompt diretto, ragionamento spento | 350 | 77,1 | 76,9 | 77,0 |
| Agente v1, approfondimento spento | 355 | 78,2 | 78,0 | 78,1 |
| Prompt diretto, ragionamento acceso | 352 | 85,4 | 77,4 | 81,2 |
| Agente v1, approfondimento acceso | 371 | 81,7 | 81,5 | 81,6 |

- **Strade**: 200 accettate (178 giuste, 89%), 229 approfondite, 26 monosemiche. Un'istanza resta senza risposta: *line*, l'errore di PoS del dataset (D-016), per cui il modello rifiuta due volte di scegliere un senso nominale per un verbo.
- **Approfondimento spento**: cambia risposta in 26 casi su 229, con 12 corrette, 7 guastate e 7 sbagliate prima e dopo. Tende a scegliere il senso indicato da entrambi i tool, quasi sempre il senso 1, nonostante il prompt chieda di non seguire la maggioranza.
- **Approfondimento acceso**: sulle 229 istanze la risposta veloce era giusta in 146 casi, quella finale in 167. Corregge 28 risposte e ne guasta 7; le risposte guastate sono come prima casi in cui MFS e Lesk+emb indicano entrambi il senso 1 (*have*, *yell*, *pleasure*). In 55 casi su 229 il ragionamento supera i 4096 token e si tiene la risposta veloce: sono istanze con mediana di 11 sensi. Gli indizi allungano il ragionamento invece di accorciarlo.
- **Token di ragionamento**: 460 mila sulle 229 istanze approfondite, contro 531 mila del prompt diretto acceso su 429 istanze: solo il 13% in meno, perché si approfondiscono proprio i casi difficili.
- **Indizi deboli dove servono**: sulle 229 istanze approfondite l'MFS ha ragione in 41 casi e Lesk+emb in 53.
- **Confronti appaiati (McNemar esatto)**:
  - agente acceso contro prompt diretto acceso: 36 contro 17, p = 0,013. Gran parte del vantaggio viene dal fallback: il prompt diretto lascia 43 istanze senza risposta;
  - agente acceso contro prompt diretto acceso con ripiego sulla risposta spenta nelle 43 istanze tagliate (calcolato, 366 giuste, F1 80,5): 24 contro 19, p = 0,54, quindi nessuna differenza dimostrabile;
  - agente acceso contro agente spento: 22 contro 6, p = 0,004;
  - agente spento contro prompt diretto spento: 12 contro 7, p = 0,36.
- **Conclusione**: l'architettura funziona. Il router è una buona misura di fiducia, e con il ragionamento acceso l'approfondimento usa davvero gli indizi. Il vantaggio rispetto all'alternativa semplice, "ragiona sempre e, se ti blocchi, usa la risposta veloce", non è però dimostrabile sul dev set. I punti d'attacco per una versione 2 sono i 55 tagli a 4096 token e la tendenza a seguire i tool quando sono d'accordo.

Run ufficiali: `results/2026-10-30_104602_agent-v1-deep-minimal_semeval2007` e `results/2026-10-30_104635_agent-v1-deep-high_semeval2007`. I run precedenti (2026-10-29_230148, 2026-10-29_232418, 2026-10-30_083833, 2026-10-30_084121, 2026-10-30_101201, 2026-10-30_101249) sono quelli prima del recupero dei fallimenti e della correzione.

## D-020 — Agente ibrido, versione 2: approfondimento ReAct (2026-10-30)
**Contesto**: nella v1 (D-019) il codice decide quali indizi dare al modello; è un *workflow* più che un *agente*. La v2 lascia scegliere i tool al modello, come previsto in D-018. Il resto del grafo resta uguale: preparazione, risposta veloce, router, 200 istanze accettate. Cambia solo il nodo di approfondimento, così v1 e v2 si confrontano sulle stesse 229 istanze. Client: `ChatGoogleGenerativeAI` di LangChain con `ToolNode` e `tools_condition`, come deciso in D-018.

**Verifiche preliminari** (2026-10-30):
- la documentazione ufficiale ("Run Gemma with the Gemini API") conferma il function calling su `gemma-4-26b-a4b-it`;
- la prova su *note* con ragionamento spento: il modello chiama `sense_frequency`, legge il risultato e risponde. La chiamata porta una *thought signature* da rimandare al giro successivo;
- con ragionamento acceso, sulla stessa istanza, il modello **non chiama alcun tool** e risponde dopo 879 token;
- limiti del modello letti dall'API: 262.144 token in ingresso, **32.768 in uscita**.

**Misura sui 55 approfondimenti tagliati a 4096 token nella v1**: stessi prompt, limite 8192, 19 minuti. Esiti:
- 20 risposte, di cui 10 giuste (la risposta veloce sugli stessi casi: 7);
- 33 di nuovo tagliate;
- 2 fallite per errori dell'API.

Le risposte arrivano dopo una mediana di 5.044 token di ragionamento, cioè 2–3 minuti. Il modello non converge: oscilla fra sensi vicini. Sono gli indizi a scatenarlo: sulle stesse 55 istanze il prompt diretto acceso viene tagliato solo 17 volte.

Giuste su 55 con ciascuna rete di sicurezza:

| Rete di sicurezza | Giuste su 55 |
|---|---|
| Risposta veloce (v1) | 26 |
| Risposta forzata con ragionamento spento (stima dalla v1) | 24 |
| Limite 8192, poi risposta veloce | 29 |
| Ragionamento senza indizi (prompt diretto acceso), poi risposta veloce | 32 |

**Decisioni** (le raccomandate, scelte da Antonio):
1. **Giro tagliato**: si passa al ragionamento senza indizi (prompt diretto acceso, in cache sul dev); se anche quello è tagliato, si tiene la risposta veloce. Scartato il limite 8192: più lento e meno efficace. Avvertenza: la catena è scelta guardando il dev, il guadagno va confermato su ALL.
2. **Uso dei tool**: al primo giro il modello deve chiamare almeno un tool (`function_calling_config` in modalità `ANY`), ma sceglie lui quale; dai giri successivi è libero.
3. **Ragionamento nel ciclo**: acceso; al massimo 4 chiamate ai tool per istanza. Un run con ragionamento spento, se resta tempo.

**Monitoraggio richiesto da Antonio**: quali tool chiama il modello, e quanto peso dà a ciascuno. Il timore è che segua sempre il senso più frequente. Il "peso" non si misura direttamente; si misura in modo indiretto. Per ogni istanza si registrano:
- la sequenza delle chiamate: tool, argomenti, ordine;
- il numero di giri e i token di ragionamento per giro.

Nell'analisi si confrontano:
- per ogni tool, la frequenza con cui la risposta finale coincide con il senso indicato dal tool, nelle istanze in cui il tool è stato chiamato e in quelle in cui non lo è stato;
- la **frequenza con cui la risposta segue l'MFS** (risposta = voto di `sense_frequency`) con la **frequenza con cui l'MFS è giusto** (41 casi su 229 approfondite nella v1). Se la prima supera di molto la seconda, il modello si fida troppo della frequenza;
- la frequenza delle risposte "senso 1" con la frequenza del gold "senso 1", perché anche l'ordine dei sensi in WordNet segue la frequenza.

Se emerge una dipendenza eccessiva, i rimedi possibili sono un'ablation senza `sense_frequency` o un ordine dei sensi rimescolato.

**Client LangChain: cache e limite di richieste** (2026-10-30, `src/wsd_agent/chat.py`):
- `DiskCache` è una cache di LangChain (`BaseCache`) salvata in `cache/chat.jsonl`, nello stesso formato a righe JSON della nostra. La chiave è l'hash della chiave di LangChain, che contiene la conversazione fino a quel punto (LangChain azzera gli id dei messaggi) e le impostazioni del modello, compresi tool e `tool_choice`; della chiave API compare solo un segnaposto. Dalla conversazione si tolgono i metadati d'uso e di risposta, che non vengono inviati al modello: quando una risposta arriva dalla cache, LangChain vi aggiunge `total_cost: 0`, e senza questa pulizia il giro successivo di una conversazione rigiocata avrebbe una chiave diversa. Il problema l'ha trovato un test e la correzione è verificata con l'API. Il ciclo su *note* fatto girare due volte ha inviato 2 richieste la prima volta e 0 la seconda;
- `SharedRateLimiter` adatta il nostro `RateLimiter` all'interfaccia di LangChain, così le chiamate del prompt diretto e quelle del ciclo ReAct restano insieme sotto il limite di 30 al minuto. Scartato l'`InMemoryRateLimiter` di LangChain (citato in D-018), che avrebbe un conteggio separato. I tentativi ripetuti sono quelli di LangChain (`max_retries=6`) e non passano dal limitatore;
- anche il timeout e il numero di tentativi fanno parte della chiave: se si cambiano, le risposte vengono richieste di nuovo.

**Misura con il limite massimo** (32.768 token) sui 33 casi ancora tagliati a 8192, interrotta su richiesta di Antonio dopo 27 casi. Esiti: 24 tagliati di nuovo, dopo circa 12 minuti di ragionamento ciascuno; 3 risposte, dopo circa 9.200 token di ragionamento. Alzare il limite non risolve: su questi casi il modello non converge.

**Implementazione del nodo ReAct** (2026-10-30, `build_react_graph` in `src/wsd_agent/agent.py`). Il grafo v1 resta intatto: i passi in comune (preparazione, risposta veloce, router, accettazione) sono in una funzione usata da entrambi, e il diagramma della v1 è identico a quello salvato nei run. Rilanciata dalla cache, la v1 dà esiti identici byte per byte con 0 richieste.
- **Stato**: il campo `messages` raccoglie la conversazione. Con il riduttore `add_messages` ogni nodo aggiunge messaggi invece di sostituirli. La conversazione salvata è anche la fonte del monitoraggio: tool chiamati, argomenti, motivo di fine e token di ragionamento di ogni giro.
- **Nodi**:
  - `agent`: chiama Gemma con la conversazione e i 5 tool;
  - `tools`: il `ToolNode` di LangGraph;
  - `validate`: legge il numero del senso;
  - `no_evidence`: il prompt diretto acceso.
- **Archi**: dopo `agent` c'è `tools_condition` di LangGraph. Se l'ultima risposta chiama tool si va a `tools`; altrimenti si va a `validate`, che riconosce il giro tagliato (`finish_reason` = `MAX_TOKENS`).
- **Uso dei tool**, con tre versioni del modello legate ai tool (`bind_tools`):
  - al primo giro `tool_choice="any"`, cioè almeno un tool;
  - poi libero;
  - quando le chiamate fatte sono 4, `tool_choice="none"`: il modello deve rispondere.

  Il limite è controllato prima di ogni giro. Se in un solo giro il modello chiede più tool insieme, il `ToolNode` li esegue tutti, quindi il totale può superare 4. Il monitoraggio lo mostra.
- **Tool legati all'istanza con `InjectedState`**: i tool sono definiti una volta sola e ricevono l'istanza dallo stato del grafo. Il modello non vede questo argomento: lo schema inviato contiene solo `sense`, ed è verificato. Scartata l'alternativa di costruire tool e `ToolNode` per ogni istanza. Il `ToolNode` esegue le chiamate di un giro in parallelo, quindi i tool prendono il lucchetto di WordNet (NLTK non regge più thread insieme).
- **Errori dell'API**: dopo i tentativi di LangChain, un errore del server, un timeout o la quota esaurita portano l'istanza a `no_evidence` con stato `error`. Un errore di richiesta sbagliata (400, autenticazione, modello inesistente) ferma il run, come in `llm.py`: è un bug, non sfortuna.
- **Errori dei tool** (argomento non valido, tool inesistente): il `ToolNode` li restituisce al modello come messaggio, e il modello può correggersi.

**Prima prova** (prime 60 istanze del dev, 23 nel ciclo, ragionamento acceso, 2026-10-30). Il ciclo funziona: il modello sceglie i tool da solo, di solito 3-5 per istanza. L'ordine tipico è `lesk_overlap` → `lesk_emb_scores` → `semcor_examples` sui sensi in dubbio. `sense_frequency` non è mai stato chiamato. Sono emersi tre problemi:
1. **Quota dei token**: 18 istanze su 23 sono finite in errore 429. La quota superata non era quella delle richieste ma quella dei **token in ingresso al minuto**: 16.000 nel piano gratuito, come dice il messaggio d'errore. Nel ciclo ogni giro rimanda tutta la conversazione: mediana 1.317 token per richiesta, fino a 5.353.
2. **Il limite di 4 chiamate non teneva**: alcune istanze ne hanno fatte 5-6, una per giro. LangChain invia correttamente `mode NONE` (verificato sulla richiesta), ma il modello lo ignora: `ANY` obbliga a chiamare un tool, `NONE` non lo impedisce.
3. **Bug di langchain-google-genai 4.4.2** (`_function_utils.py`, righe 418-421): quando prepara una richiesta, la libreria riscrive sul posto lo schema dei tool senza argomenti, da `{"properties": {}, "type": "object"}` a `{}`. Lo schema fa parte della chiave della cache, quindi dopo la prima richiesta di un processo tutte le chiavi cambiavano. Rigiocando la prova in un processo nuovo, solo 2 giri su ~69 venivano ritrovati in cache. La regola "stesso input → nessuna nuova chiamata" era violata.

**Correzioni** (scelte di Antonio: A e 1):
- **A. Limitatore anche sui token** (`TokenLimiter` in `llm.py`, condiviso fra prompt diretti e ciclo): prima di ogni richiesta non in cache si stimano i token in ingresso, e si aspetta finché la somma degli ultimi 60 secondi resta sotto 15.000. La stima è stata tarata sui dati veri:
  - **3,5 caratteri per token**: sui 429 prompt diretti del dev il rapporto va da 3,55 a 5,0, quindi la stima non sottostima mai;
  - **più 3 × i token di ragionamento dei giri precedenti**: quel ragionamento torna al modello con le *thought signature* e viene conteggiato in ingresso. Misurato: circa 2,3 token per token di ragionamento. Sui 52 giri rigiocati, la stima va da 1,15 a 1,42 volte il valore reale.

  Scartata l'opzione B, cioè un ritmo fisso di una richiesta ogni 12 secondi: stessa sicurezza, ma circa il doppio del tempo.
- **Errore 429 → attesa e nuovo tentativo**: dopo un 429 il ciclo aspetta 60 s e ripete lo stesso giro, fino a 5 volte, come già fa `llm.py`. Prima andava al ripiego, e così il risultato dipendeva dal carico dell'API in quel minuto.
- **1. Ultimo giro senza tool**: dopo 4 chiamate il modello riceve il messaggio "You have used all your tool calls. Answer now with the number of the sense only." e nessun tool dichiarato. Verificato con una richiesta: l'API accetta la conversazione con le chiamate passate e il modello risponde con un numero. In più, nel grafo, dopo l'ultimo giro si va sempre a `validate`: se il modello chiedesse ancora un tool, la risposta sarebbe "non valida" e si andrebbe al ripiego, senza proseguire il ciclo. Scartate `NONE` più messaggio (il modello ignora `NONE`) e lo stop nel grafo (si perderebbe il lavoro del ciclo).
- **Bug della libreria**: `FreeTierChat` (`chat.py`) lega gli schemi già nella forma finale, così la riscrittura non cambia nulla. La richiesta inviata è la stessa, e un test verifica che la chiave non cambi dopo la preparazione di una richiesta. Le 69 risposte della prima prova non vengono riusate: la chiave ora contiene il nome della nuova classe.

**Seconda prova**, con le correzioni (stesse 60 istanze, 17 minuti, 107 richieste): 0 errori. Delle 23 istanze nel ciclo, 22 hanno dato una risposta e 1 è stata tagliata (ripiego). Rigiocata in un nuovo processo: 0 richieste, esiti identici. Monitoraggio:
- **chiamate**: 19 istanze su 23 usano tutte e 4 le chiamate; il limite viene quasi sempre raggiunto. Il primo tool è sempre `lesk_overlap`, poi `lesk_emb_scores`, poi `semcor_examples` sui due sensi in dubbio (37 chiamate in tutto). `related_senses` è stato chiamato 2 volte, `sense_frequency` 1;
- **dipendenza dalla frequenza**: nessun segno. La risposta coincide con l'MFS in 4 casi su 22, e l'MFS è giusto in 4; il "senso 1" esce 5 volte, contro 4 nel gold;
- **giuste sulle 23 del ciclo**: v2 17, v1 con ragionamento acceso 18, risposta veloce 17, MFS 4, Lesk+emb 9. Sulle 60: v2 49, v1 50. Il campione è troppo piccolo per confrontare l'accuratezza; il dato chiaro è che la v2 non si blocca più: 1 taglio su 23, mentre la v1 sulle stesse istanze ne aveva 8.

**Run completo sul dev** (SemEval-2007, 455 istanze, ragionamento acceso, 2026-10-31; `results/2026-10-31_015244_agent-v2-react-high_semeval2007`). Durata 165 minuti, 969 richieste del ciclo, 0 errori. Scorer ufficiale: **P 83,0, R 82,9, F1 82,9**. Per confronto: v1 con ragionamento acceso 81,6, prompt diretto acceso 81,2. Resta 1 istanza senza risposta (`d001.s038.t001`, senza risposta anche nella v1).
- **Percorsi**: 200 accettate, 26 monosemiche, 229 nel ciclo. Delle 229: 213 risposte del ciclo, 15 tagli e 1 risposta non valida. Le 16 senza risposta vanno al ripiego: 7 al prompt diretto acceso, 8 alla risposta veloce, 1 senza risposta.
- **Confronto istanza per istanza** (test di McNemar esatto su tutte le 455):
  - v2 contro v1: la v2 ne indovina 17 che la v1 sbaglia, la v1 11 che la v2 sbaglia; p = 0,34, **differenza non significativa**;
  - v2 contro il prompt diretto acceso: 39 contro 14, p = 0,0008;
  - v2 contro la risposta veloce: 38 contro 11, p = 0,0001.
- **Da dove viene il guadagno sulla v1**: dalle istanze in cui la v1 si bloccava. Sulle 229 del ciclo la v1 aveva approfondito 173 istanze e ne aveva tagliate 55. Sulle 173 approfondite: v1 141 giuste, v2 139, quindi pari. Sulle 55 tagliate: v1 26 (la risposta veloce), v2 34. Il ciclo non ragiona meglio del prompt acceso della v1; si blocca molto meno (15 tagli contro 55), perché il ragionamento è spezzato su più giri.
- **Monitoraggio dei tool**:
  - chiamate per istanza: 4 in 191 istanze su 229, 3 in 16, 2 in 13, 1 in 9. Il limite viene quasi sempre raggiunto;
  - il primo tool è sempre `lesk_overlap` (229 su 229), quasi sempre seguito da `lesk_emb_scores` (215);
  - poi `semcor_examples` sui sensi in dubbio (377 chiamate); `related_senses` 22 chiamate, `sense_frequency` 4;
  - l'ordine è quasi fisso: il modello segue l'elenco del prompt più che scegliere.
- **Dipendenza dalla frequenza**: nessun segno. La risposta coincide con l'MFS 40 volte su 213, e l'MFS è giusto 39 volte. Il senso 1 esce 48 volte, contro 46 nel gold.
- **Il ciclo cambia la risposta veloce?** Su 213 risposte la cambia 54 volte: 37 cambi giusti, 17 sbagliati. La conferma 159 volte: 128 giuste, 31 sbagliate.
- **Ragionamento**: in media 2.050 token per istanza nel ciclo, al massimo 7.030 (469.404 in tutto).

## D-021 — Fase 4: quali sistemi su tutti i dataset (2026-10-31)

**Decisione** (di Antonio): opzione C. Sui quattro dataset di test (senseval2, senseval3, semeval2013, semeval2015) e su ALL girano:
- il prompt diretto spento: serve comunque, perché sono le risposte veloci dell'agente;
- il prompt diretto acceso;
- la v1 accesa;
- la v2 accesa.

Le baseline classiche sono già calcolate su ALL.

**Ordine**:
1. prova di 20 istanze su senseval2;
2. prompt diretto spento sui quattro dataset, che dà il numero esatto di istanze nel ciclo e quindi una stima precisa dei tempi;
3. prompt diretto acceso, poi v1, poi v2, un dataset alla volta;
4. ALL. Il prompt non contiene l'id dell'istanza, quindi ALL deve venire tutto dalla cache, con 0 richieste.

**Alternative scartate**:
- A, solo la v2: manca il confronto con l'LLM che ragiona da solo;
- B, v2 più prompt diretto acceso: manca il confronto v1 contro v2.

Sul dev la differenza fra v1 e v2 non era significativa (McNemar p = 0,34, 455 istanze); su migliaia di istanze il test ha molta più potenza. La C costa circa il 20-25% di tempo in più.

**Rischio**: il limite di 14.400 richieste al giorno. Se lo si raggiunge, le istanze colpite vanno in errore e prendono il ripiego. Dopo ogni run si controllano gli errori; rilanciare costa solo le richieste mancanti.

**Prompt diretto spento sui quattro dataset** (2026-10-31, circa 3,5 ore, 6.187 richieste). F1 dello scorer ufficiale: senseval2 81,5, senseval3 81,2, semeval2013 83,7, semeval2015 86,4. Due istanze, una su semeval2013 e una su semeval2015, erano fallite dopo tutti i tentativi: rilanciate (1 richiesta ciascuna). I run validi sono `2026-10-31_132701` (semeval2013) e `2026-10-31_132706` (semeval2015); i due precedenti restano in `results/` solo come traccia.

**Istanze che andranno nel ciclo**, contate senza richieste (`gather_evidence` più le risposte veloci in cache; sul dev il conteggio coincide con il run: 200 accettate, 229 nel ciclo):

| Dataset | Istanze | Monosemiche | Accettate | Nel ciclo |
|---|---|---|---|---|
| senseval2 | 2.282 | 442 | 926 | 914 (40,1%) |
| senseval3 | 1.850 | 311 | 769 | 770 (41,6%) |
| semeval2013 | 1.644 | 348 | 651 | 645 (39,2%) |
| semeval2015 | 1.022 | 189 | 407 | 426 (41,7%) |
| **totale** | 6.798 | 1.290 | 2.753 | **2.755** |

I prompt delle istanze nel ciclo sono più corti di quelli del dev: in media 1.170-1.470 caratteri, contro 1.739.

**Prompt diretto acceso sui quattro dataset** (2026-10-31, circa 7,3 ore, 6.142 richieste più 8 per rilanciare le istanze fallite). Scorer ufficiale:

| Dataset | P | R | F1 | Tagli (`MAX_TOKENS`) | F1 col prompt spento |
|---|---|---|---|---|---|
| senseval2 | 86,7 | 80,1 | 83,3 | 172 su 1.840 (9,3%) | 81,5 |
| senseval3 | 85,8 | 79,8 | 82,7 | 129 su 1.539 (8,4%) | 81,2 |
| semeval2013 | 87,4 | 81,9 | 84,6 | 102 su 1.296 (7,9%) | 83,7 |
| semeval2015 | 91,2 | 85,1 | 88,1 | 68 su 833 (8,2%) | 86,4 |

Come sul dev, il ragionamento alza la precisione di circa 5 punti, ma i tagli tengono bassa la recall. I run validi per senseval2 e senseval3 sono quelli del rilancio (`2026-10-31_210144` e `2026-10-31_210309`).

**v1 accesa sui quattro dataset** (2026-11-01, circa 6 ore, 3.555 richieste più 4 per rilanciare dalla cache le chiamate fallite). Scorer ufficiale:

| Dataset | P | R | F1 v1 | Approfondite | Ripiego (veloce) | Senza risposta | F1 prompt acceso |
|---|---|---|---|---|---|---|---|
| senseval2 | 83,8 | 83,7 | 83,8 | 752 | 158 | 4 | 83,3 |
| senseval3 | 83,1 | 83,0 | 83,1 | 602 | 166 | 2 | 82,7 |
| semeval2013 | 84,5 | 84,4 | 84,5 | 540 | 103 | 2 | 84,6 |
| semeval2015 | 88,7 | 88,6 | 88,7 | 344 | 81 | 1 | 88,1 |

Fra il 16% e il 22% delle istanze in disaccordo va al ripiego, perché l'approfondimento si blocca (sul dev era il 24%). Rispetto al prompt diretto acceso la v1 guadagna fra -0,1 e +0,6 punti. I run validi per senseval2, senseval3 e semeval2013 sono quelli del rilancio (`2026-11-01_180056`, `_180239`, `_180308`).

**v2 accesa sui quattro dataset** (dal 2026-11-02 al 2026-11-03). Il run è durato circa 30 ore effettive, con alcune sospensioni del computer; dalla notte del 3 la sospensione è bloccata con `systemd-inhibit` durante i run. Le richieste del ciclo sono state circa 13.000.
- **Errori**: 306, quasi tutti su semeval2013 e semeval2015:
  - 223 `Temporary failure in name resolution`: il Wi-Fi perdeva la connessione;
  - 76 `500 INTERNAL` del server Google;
  - qualche timeout e qualche disconnessione.

  Nessun 429: la quota giornaliera non c'entra. All'inizio avevo detto il contrario, sbagliando.
- **Rilancio**: due rilanci dalla cache (circa 1.260 richieste) hanno rifatto il ciclo delle istanze in errore; alla fine gli errori sono 0. I run validi sono:
  - senseval2 `2026-11-03_230710`;
  - senseval3 `2026-11-03_230948`;
  - semeval2013 `2026-11-03_231143`;
  - semeval2015 `2026-11-03_230532`.

**ALL**: i quattro sistemi LLM sono stati rigiocati dalla cache con 0 richieste, come previsto: il prompt non contiene l'id dell'istanza.

**Tabella finale (F1 dello scorer ufficiale)**:

| Sistema | SE2 | SE3 | SE07 (dev) | SE13 | SE15 | ALL |
|---|---|---|---|---|---|---|
| MFS SemCor | | | | | | 64,8 |
| Lesk esteso + emb | | | | | | 67,8 |
| Naive Bayes | | | | | | 65,7 |
| Prompt diretto spento | 81,5 | 81,2 | 77,0 | 83,7 | 86,4 | 82,3 |
| Prompt diretto acceso | 83,3 | 82,7 | 81,2 | 84,6 | 88,1 | 84,0 (P 87,2, R 81,0) |
| v1 accesa | 83,8 | 83,1 | 81,6 | 84,5 | 88,7 | 84,3 |
| **v2 accesa** | **84,6** | 83,0 | **82,9** | **84,7** | **88,9** | **84,7** |

**Test di McNemar esatto su ALL** (7.253 istanze; un'istanza senza risposta conta come sbagliata):

| Confronto | Giuste solo per la prima | Giuste solo per la seconda | p |
|---|---|---|---|
| v2 contro v1 | 155 | 123 | 0,063 |
| v2 contro prompt acceso | 396 | 128 | < 0,0001 |
| v2 contro prompt spento | 355 | 171 | < 0,0001 |
| v1 contro prompt acceso | 379 | 143 | < 0,0001 |

- **v2 contro v1**: non significativo a 0,05 su ALL, né su nessun singolo dataset. Su senseval2 p = 0,053; su senseval3 è pari (38 contro 38).
- **Entrambi gli agenti** battono nettamente i due prompt diretti. Il guadagno sul prompt acceso viene soprattutto dalle sue 470 risposte tagliate, che gli agenti recuperano.

**Monitoraggio della v2 su ALL** (2.984 istanze nel ciclo):
- **esiti**: 2.830 risposte, 145 tagli, 9 risposte non valide. Nella v1 i ripieghi erano 563, più 10 istanze senza risposta;
- **tool**:
  - 4 chiamate in 2.343 istanze;
  - il primo tool è `lesk_overlap` in 2.981 casi;
  - `semcor_examples` è stato chiamato 4.551 volte, `related_senses` 399, `sense_frequency` 43;
- **frequenza**: la risposta coincide con l'MFS 530 volte su 2.830, mentre l'MFS è giusto 639 volte. Il senso 1 esce 648 volte, contro 765 nel gold. Il modello sceglie i sensi frequenti un po' meno di quanto dovrebbe: nessuna dipendenza dalla frequenza;
- **esattezza**: delle risposte del ciclo, 2.120 su 2.830 sono giuste (74,9%).

## D-022 — Breakdown su ALL per PoS, polisemia e strada del router (2026-11-04)
**Contesto**: lo step "Breakdown per PoS e polisemia" della Fase 4. Si calcola dai run già salvati, senza richieste all'API.

**Decisioni** (di Antonio, le tre opzioni consigliate):
1. **Punteggio di un sottoinsieme**: (A) lo scorer ufficiale `Scorer.java` su file gold e file di predizioni ridotti alle sole istanze del gruppo. Scartata: (B) uno scorer Python, che andrebbe prima verificato contro quello ufficiale senza dare vantaggi.
2. **Dove vanno i risultati**: (A) un documento separato, `docs/BREAKDOWN.md`, generato da `scripts/breakdown.py`. Scartata: (B) una sezione di `RESULTS.md`, che costringerebbe a rieseguire tutte le baseline a ogni rigenerazione.
3. **Divisione per strada del router**: sì, oltre a PoS e polisemia. Le strade sono tre: monosemiche, accordo (risposta accettata), disaccordo (approfondimento in v1, ciclo ReAct in v2). Il router è lo stesso in v1 e v2, e lo script lo verifica. La strada dipende solo dall'istanza, quindi divide anche gli altri sistemi.

**Sistemi**: primo senso di WordNet, MFS, Lesk esteso + embeddings, Naive Bayes; IMS, IMS-s+emb e Context2Vec, dai file del paper in `Output_Systems_ALL/`; prompt diretto spento e acceso, v1 e v2 accese. Per ogni sistema si usa l'ultimo run su ALL in `results/`.

**Verifica**: primo senso di WordNet e MFS danno le stesse risposte del paper (D-010), mentre IMS, IMS-s+emb e Context2Vec sono proprio i file del paper. Le loro 20 F1 per PoS coincidono tutte con la Tabella 4 del paper, alla cifra decimale. `tests/test_breakdown.py` lo controlla su IMS e sul file del primo senso.

**Risultati** (F1 su ALL, run a 317d42e):

| Sistema | Nomi | Verbi | Agg. | Avv. | 8-15 sensi | 16+ sensi | Disaccordo |
|---|---|---|---|---|---|---|---|
| MFS su SemCor | 67,6 | 49,6 | 73,1 | 80,5 | 46,0 | 25,1 | 23,8 |
| Context2Vec | 71,0 | 57,6 | 75,2 | 82,7 | 52,5 | 40,8 | 43,6 |
| Prompt diretto spento | 84,7 | 74,1 | 84,8 | 84,4 | 68,6 | 68,4 | 67,4 |
| Prompt diretto acceso | 86,1 | 76,5 | 85,6 | 87,9 | 71,2 | 69,6 | 71,9 |
| v1 accesa | 86,5 | 77,0 | 85,9 | 88,2 | 72,0 | 69,9 | 72,3 |
| v2 accesa | 86,8 | 77,9 | 85,8 | 87,9 | 73,0 | 70,7 | 73,3 |

**Cosa si vede**:
- **verbi**, i più polisemici (10,4 sensi in media): i quattro sistemi LLM sono fra 16,5 e 20,3 punti sopra il migliore del paper (Context2Vec, 57,6), e v2 è il migliore dei nostri (77,9). Ma sui verbi il prompt diretto acceso ha una precisione più alta di v2 (P 81,7 contro 78,0) e risponde solo a 1.454 verbi su 1.652, per i tagli a MAX_TOKENS: il vantaggio di v2 sui verbi è soprattutto di copertura (R 77,9 contro 71,9);
- **polisemia**: il distacco dalle baseline cresce con il numero di sensi. Con 16+ sensi l'MFS è a 25,1 e v2 a 70,7;
- **strada del router**: sulle 2.953 istanze in accordo v1 e v2 danno la risposta del prompt spento (89,4), mentre il prompt acceso scende a 88,4. Sulle 2.984 in disaccordo, dove gli agenti lavorano davvero, si passa da 67,4 (spento) a 71,9 (acceso), 72,3 (v1) e 73,3 (v2). Lì le baseline classiche sono fra 23,8 e 32,2: il router manda nel ciclo proprio le istanze difficili;
- **Lesk esteso + embeddings**: sugli aggettivi il nostro dà 74,0 contro 51,7 del paper. È coerente con la differenza già nota nel trattamento degli aggettivi (D-013), ma la causa non è verificata.

**Conseguenze**:
- codice in `src/wsd_agent/breakdown.py` (etichette e punteggio dei sottoinsiemi), script `scripts/breakdown.py`, test `tests/test_breakdown.py`;
- `docs/BREAKDOWN.md` va rigenerato a commit pulito, perché la sua intestazione riporta lo stato del working tree, come `RESULTS.md`;
- la parte "costi" dello step (token e richieste per sistema) non è ancora fatta.

## D-023 — Costi dei sistemi LLM (2026-11-04)
**Contesto**: la parte "costi" dello step "Breakdown per PoS e polisemia; costi" della Fase 4. `outcomes.jsonl` registra ogni chiamata riuscita con i token in ingresso e di ragionamento riportati dall'API e con il `finish_reason`.

**Decisioni** (di Antonio, le tre opzioni consigliate):
1. **Cosa misurare**: (A) richieste, token in ingresso, token di ragionamento e chiamate tagliate a 4.096 token, più un tempo minimo derivato: richieste / 30 richieste al minuto, il limite gratuito di D-015. Scartate: (B) aggiungere la latenza misurata, che per v2 manca proprio nel ciclo, perché la cache della chat non la salva, mentre la durata dei run originali è falsata da sospensioni, errori di rete e rilanci; (C) un costo in euro, perché Gemma sull'API è gratis e un listino di un altro modello non descriverebbe il nostro sistema.
2. **Dove**: (A) una sezione "Costi" in `docs/BREAKDOWN.md`, dallo stesso script. Scartata: (B) un `docs/COSTS.md` separato.
3. **Divisione per strada del router e costo del guadagno**: sì. Per ogni sistema, rispetto al prompt spento: risposte giuste in più e token in più per ognuna.

**Cosa non si conta**: i tentativi falliti (rete, errori 500), che dipendono dalla connessione e non dal sistema, e i token della risposta visibile, che `outcomes.jsonl` non registra: sono pochi per chiamata, il numero del senso o una chiamata a un tool. Il tempo minimo considera solo il limite sulle richieste: il limite di 16K token al minuto può allungarlo, e non abbiamo verificato quali token conti.

**Risultati su ALL** (7.253 istanze, run a 317d42e):

| Sistema | Richieste | Token in ingresso | Token di ragionamento | Tagli | Ore minime | Risposte giuste |
|---|---|---|---|---|---|---|
| Prompt diretto spento | 5.937 | 1.641.706 | 3 | 0 | 3,3 | 5.959 |
| Prompt diretto acceso | 5.937 | 1.641.706 | 6.259.456 | 514 | 3,3 | 5.875 |
| v1 accesa | 8.921 | 4.835.680 | 5.194.458 | 574 | 5,0 | 6.111 |
| v2 accesa | 19.891 | 21.633.905 | 5.768.802 | 212 | 11,1 | 6.143 |

**Cosa si vede**:
- **Il prompt acceso dà 84 risposte giuste in meno di quello spento**, eppure ha una F1 più alta (84,0 contro 82,3). Il motivo: sulle 514 istanze tagliate non risponde, e sulle altre è più preciso (P 87,2 contro 82,5). La F1 premia l'astensione quando sale la precisione. Il ragionamento acceso senza agente non aumenta le risposte giuste: le rende più selettive. Il conto delle risposte giuste è verificato contro la recall dello scorer: 5.875 / 7.253 = 81,0.
- **Il router fa risparmiare**: sulle 2.953 istanze in accordo gli agenti spendono 236 token per istanza (solo la chiamata veloce), contro 1.054 del prompt acceso.
- **Costo del guadagno**, rispetto al prompt spento: v1 +152 risposte giuste, circa 55.000 token ciascuna; v2 +184, circa 140.000 token ciascuna. Fra v2 e v1: +32 risposte giuste per 17,4 milioni di token in più (circa 543.000 a risposta), con una differenza non significativa (McNemar p = 0,063, D-021).
- **v2 costa soprattutto in token in ingresso**: 21,6 milioni, 13 volte quelli del prompt diretto, perché ogni turno del ciclo rimanda tutta la conversazione, con i risultati dei tool. Il ragionamento totale è invece inferiore a quello del prompt acceso (5,8 milioni contro 6,3): v2 ragiona solo sulle istanze in disaccordo e taglia meno (212 contro 514).

**Conseguenze**:
- codice in `src/wsd_agent/costs.py`, test `tests/test_costs.py`, sezione "Costi dei sistemi LLM" di `scripts/breakdown.py`;
- da discutere nel report: v2 è il sistema migliore per F1, ma il guadagno su v1 costa molto e non è significativo; v1 sembra il miglior compromesso fra costo e risultato (lettura da discutere con Antonio).

## D-024 — Nessuna iterazione del testo del prompt (2026-11-04)
**Contesto**: lo step della Fase 3 "Iterazione del prompt sul dev set". Tutti i sistemi LLM usano lo stesso prompt base, quello di D-015 e D-016: il prompt diretto, identico per ragionamento spento e acceso. v1 gli aggiunge gli indizi (D-019), v2 la descrizione dei tool (D-020). Nessun testo è stato riscritto dopo aver visto i risultati sul dev. Sul dev abbiamo iterato l'architettura e la configurazione (ragionamento acceso, passaggio da v1 a v2, catena di ripiego dopo un taglio), non il testo. L'unica modifica a un prompt, l'ordine degli iperonimi (D-019), è una correzione di riproducibilità.

**Opzioni**: (A) non iterare il testo, e dichiararlo; (B) come A, più una variante di prompt misurata come analisi, cioè l'ordine dei sensi mescolato già previsto in D-016, candidata per l'ablation; (C) iterare il prompt sul dev e rifare tutti i run di test.

**Decisione** (di Antonio): A.

**Motivazione**:
- i confronti restano alla pari: la differenza fra prompt diretto e agenti viene dai tool e dal ciclo, non da un prompt più curato per un solo sistema;
- il dev ha 455 istanze, e già v1 contro v2 lì non è significativo (p = 0,34): scegliere fra varianti di prompt su differenze di 1-2 punti vorrebbe dire inseguire il rumore;
- C costerebbe giorni di richieste.

**Conseguenze**: nel report si dichiara che il prompt non è stato ottimizzato, quindi i numeri sono probabilmente un limite inferiore di quello che l'LLM può fare.

## D-025 — Ablation sui tool del ciclo ReAct (2026-11-04)
**Contesto**: lo step "Ablation sui tool" della Fase 4, per rispondere alla domanda del brief "quanto contribuisce ogni tool?". Uso dei tool nella v2 su senseval2 (914 istanze nel ciclo): `lesk_overlap` 914 chiamate, sempre come primo tool; `lesk_emb_scores` 871; `semcor_examples` 1.351; `related_senses` 141; `sense_frequency` 15.

**Decisioni** (di Antonio, le opzioni consigliate):
1. **Dataset**: (A) senseval2, il più grande (914 istanze nel ciclo, tutte le PoS), per avere più potenza statistica. Scartate: (B) semeval2015, 426 istanze, circa 5 ore per run, ma con poca potenza; (C) senseval3, 770 istanze, che risparmia poco tempo rispetto a senseval2.
2. **Tool**: (A) togliere uno alla volta i 4 tool usati davvero (`semcor_examples`, `lesk_overlap`, `lesk_emb_scores`, `related_senses`), per 4 run. Scartate: (B) anche `sense_frequency`, come controllo del rumore dovuto al solo cambio di prompt, un run in più; (C) ablation a famiglie, 2 run, che non dice nulla sul singolo tool.

**Cosa resta fisso**: il router, la risposta veloce, il limite di 4 chiamate, l'obbligo di un tool al primo turno, la catena di ripiego e il ragionamento acceso. Si cambia solo il ciclo: il tool tolto sparisce dal prompt e dai tool dati al modello. La frase "compare them with semcor_examples or related_senses" cita solo il tool rimasto.

**Perché costa solo il ciclo**: la cache è indicizzata dal testo esatto della richiesta. La risposta veloce e il ripiego senza indizi sono le stesse richieste dei run già fatti, quindi vengono dalla cache. Il router usa voti calcolati in locale, quindi manda nel ciclo le stesse 914 istanze del run completo: il confronto istanza per istanza è appaiato. Il prompt del ciclo invece cambia, e ogni sua richiesta è nuova: circa 4.200 richieste per run, circa 11-12 ore al ritmo osservato di circa 6 richieste al minuto (frena il limite sui token, D-020).

**Realizzazione**:
- `agent_instructions(without_tools)` in `src/wsd_agent/agent.py` genera le istruzioni del prompt; `build_react_graph` e `ReActAgent` ricevono i tool da escludere;
- `scripts/run_agent.py --without-tool NOME`: il sistema si chiama per esempio `agent-v2-react-high-no-semcor_examples`, e `config.json` registra `without_tools` e il prompt usato;
- senza tool esclusi le istruzioni sono identiche a quelle dei run della v2. Lo controllano un test sul testo e un replay delle prime 40 istanze del dev, con 0 richieste.

**Prova di 20 istanze** su senseval2 senza `semcor_examples`: 0 richieste del prompt diretto, 43 del ciclo su 10 istanze. Il modello usa `related_senses` al posto del tool tolto (14 chiamate). Un errore 500 INTERNAL di Google: nei run completi si rilancia il comando, e partono solo le richieste fallite.

**Valutazione prevista**: per ogni run, F1 con lo scorer ufficiale su senseval2, McNemar contro la v2 completa sulle stesse istanze, e quali tool il modello usa al posto di quello tolto.

**Risultati** (2026-11-08; i 4 run al commit c59d796 con il tree pulito; McNemar e correzione di Bonferroni da `docs/SIGNIFICANCE.md`, D-026). Su senseval2, 2.282 istanze, 914 nel ciclo; la v2 completa ha F1 84,6 e 1.929 risposte giuste:

| Tool tolto | F1 | Giuste | Giuste solo per la v2 completa | Giuste solo senza il tool | p | p corretto (× 4) |
|---|---|---|---|---|---|---|
| `semcor_examples` | 83,8 | 1.911 (−18) | 47 | 29 | 0,050 | 0,202 |
| `lesk_overlap` | 84,0 | 1.916 (−13) | 38 | 25 | 0,130 | 0,520 |
| `related_senses` | 84,3 | 1.922 (−7) | 30 | 23 | 0,410 | 1,000 |
| `lesk_emb_scores` | 84,7 | 1.932 (+3) | 35 | 38 | 0,815 | 1,000 |

Per ogni run è verificato che il router manda nel ciclo le stesse 914 istanze e che fuori dal ciclo le predizioni sono identiche a quelle della v2 completa.

**Uso dei tool nel ciclo** (chiamate sulle 914 istanze):

| Run | `semcor_examples` | `lesk_overlap` | `lesk_emb_scores` | `related_senses` | `sense_frequency` | Istanze con 4 chiamate | Tagli a 4096 token |
|---|---|---|---|---|---|---|---|
| v2 completa | 1.351 | 914 | 871 | 141 | 15 | 709 | 34 |
| senza `semcor_examples` | - | 913 | 877 | 1.042 | 89 | 456 | 48 |
| senza `lesk_overlap` | 1.406 | - | 910 | 473 | 11 | 481 | 45 |
| senza `lesk_emb_scores` | 1.165 | 914 | - | 573 | 33 | 416 | 53 |
| senza `related_senses` | 1.456 | 913 | 894 | - | 88 | 719 | 50 |

**Lettura**:
- **nessun tool da solo è indispensabile**: nessuna differenza è significativa, nemmeno senza correzione (il p più basso, 0,050, è appena sopra la soglia). Con 53-76 istanze discordi per confronto il test ha poca potenza: differenze di 10-20 risposte su 2.282 non si possono né dimostrare né escludere;
- **ordine dei contributi**: `semcor_examples` > `lesk_overlap` > `related_senses` > `lesk_emb_scores`. Gli esempi annotati di SemCor sono il tool la cui assenza si sente di più; `lesk_emb_scores` sembra ridondante con `lesk_overlap`, che dà un segnale simile (sovrapposizione fra contesto e glosse);
- **il modello compensa**: al posto del tool tolto usa soprattutto `related_senses`, poco usato nella v2 completa (141 chiamate, fino a 1.042 senza `semcor_examples`). Senza `related_senses` usa di più `semcor_examples`;
- **togliere un tool aumenta sempre i tagli a 4096 token** (da 34 a 45-53).

**Andamento**: le richieste fallite (errori 500 di Google, cadute della rete locale) sono state rimandate rilanciando il run, finché non è stato completo: 3 tentativi per ogni tool. Il 2026-11-05 alle 23:36 il computer si è spento senza la normale sequenza di chiusura; `cache/chat.jsonl` finiva con 551 byte nulli, tolti dopo una copia di backup (le 18.228 righe valide erano intatte). Log e script dei run in `results/ablation_logs/`.

Run ufficiali: `results/2026-11-05_220804_agent-v2-react-high-no-semcor_examples_senseval2`, `results/2026-11-06_224303_agent-v2-react-high-no-lesk_overlap_senseval2`, `results/2026-11-07_083007_agent-v2-react-high-no-lesk_emb_scores_senseval2`, `results/2026-11-07_184609_agent-v2-react-high-no-related_senses_senseval2`. I run precedenti degli stessi sistemi sono i tentativi con errori.

## D-026 — Test di significatività: McNemar esatto nel repo (2026-11-09)
**Contesto**: lo step "Test di significatività" della Fase 4. Fino a qui il test di McNemar (D-019, D-020, D-021) era calcolato da uno script provvisorio fuori dal repo, senza test, poi perso; serve anche per l'ablation (D-025).

**Decisioni** (di Antonio, le tre opzioni consigliate):
1. **Dove vanno i risultati**: (A) un documento generato, `docs/SIGNIFICANCE.md`, da `scripts/significance.py`, come `BREAKDOWN.md`: si rigenera con un comando su un commit pulito ed è citabile. Scartata: (B) uno script che confronta due run e stampa il risultato, da copiare a mano.
2. **Confronti multipli**: (A) p grezzo e p corretto con Bonferroni dentro ogni famiglia di test (p × m, al massimo 1). Scartate: (B) Holm, un po' meno conservativa ma più lunga da spiegare, e che su questi numeri non cambia nessuna conclusione; (C) solo il p grezzo.
3. **Gruppi del breakdown**: (A) no. Per strada del router non serve: v1 e v2 hanno lo stesso router e la stessa risposta veloce, quindi tutta la loro differenza è nel gruppo "disaccordo". Per PoS e polisemia sarebbero decine di test su gruppi piccoli, quasi sempre non significativi dopo la correzione. Scartata: (B) solo PoS, per v2 contro v1 e contro il prompt acceso.

**Il test**: McNemar esatto, bilaterale. Contano solo le istanze discordi: b giuste solo per A, c giuste solo per B, n = b + c. Se i due sistemi si equivalgono, b segue una binomiale(n, ½) e p = min(1, 2 · Σⱼ₌₀^{min(b,c)} C(n, j) / 2ⁿ). Esatto invece dell'approssimazione con il chi-quadro, perché le istanze discordi sono spesso poche decine. Un'istanza è giusta se la chiave predetta è una di quelle del gold, come nello scorer ufficiale; un'istanza senza risposta conta come sbagliata. Il t-test su più run usato dal docente (`docs/PROJECT_BRIEF.md`) qui non si applica: con temperatura 0 e la cache c'è un solo run per sistema.

**Famiglie** (Bonferroni dentro ognuna): i 4 confronti di D-021 su ALL; v2 contro v1 su ognuno dei 5 dataset; le 4 ablation di D-025 su senseval2.

**Realizzazione**:
- `src/wsd_agent/significance.py`: `correct_ids`, `mcnemar_exact`, `compare` (anche su un sottoinsieme di istanze), `bonferroni`. Rifiuta predizioni di istanze che non sono nel gold o con più di una chiave;
- `scripts/significance.py`: usa l'ultimo run di ogni sistema; controlla per ogni run che le risposte giuste coincidano con la recall dello scorer ufficiale, e per l'ablation che le istanze nel ciclo siano le stesse e che fuori dal ciclo le predizioni siano identiche;
- `latest_run` passa da `scripts/breakdown.py` a `src/wsd_agent/predictions.py`, per usarlo in entrambi gli script (`BREAKDOWN.md` rigenerato resta identico);
- test: `tests/test_significance.py` (valori calcolati a mano, simmetria, gold con più chiavi, istanze senza risposta, errori) e un test di `latest_run`.

**Verifiche**: lo script ritrova i numeri già scritti in D-021 (v2 contro v1 su ALL 155 contro 123, p = 0,063; su senseval2 p = 0,053; su senseval3 38 contro 38) e in D-020 (v2 contro v1 sul dev, 17 contro 11, p = 0,34).

**Risultati** (`docs/SIGNIFICANCE.md`):
- **su ALL**: entrambi gli agenti battono i due prompt diretti, p < 0,0001 anche dopo la correzione. v2 contro v1: p = 0,063, corretto 0,251, non significativo;
- **per dataset**: v2 contro v1 non è significativo su nessuno (p corretto da 0,265 in su);
- **ablation**: nessun tool tolto dà una differenza significativa (p corretto da 0,202 in su).

## D-027 — Error analysis: parte automatica (2026-11-09)
**Contesto**: lo step "Error analysis qualitativa" della Fase 4. Il brief chiede esempi in cui l'agente sbaglia, "con la sua motivazione e le evidenze dei tool". Le evidenze sono in `outcomes.jsonl`: ogni chiamata ai tool con il suo output. La motivazione no: il modello risponde solo con il numero del senso, e del ragionamento l'API restituisce il numero di token, non il testo.

**Decisioni** (di Antonio, le tre opzioni consigliate):
1. **Due parti**: (1) automatica, su tutti gli errori di ALL; (2) qualitativa, su un campione di 60 errori della v2, estratto a caso con seed fisso e stratificato per strada (20 accettate, 30 dal ciclo, 10 dal ripiego). Scartate: (B) 100 errori, il doppio della lettura; (C) errori scelti a mano, più facili da raccontare ma non rappresentativi.
2. **Chi annota il campione**: (A) Claude propone una categoria e una riga di motivazione per ogni errore in `docs/error_annotations.csv`, Antonio le rivede e corregge. Scartata: (B) Antonio annota da zero.
3. **Motivazione del modello**: (A) nessuna nuova chiamata: si usano le evidenze dei tool e la scelta finale, e il report dice che il ragionamento non è registrato. Scartate: (B) chiedere una spiegazione a posteriori sulle 60 istanze, che non è il ragionamento che ha prodotto la risposta; (C) rifare le 60 istanze chiedendo il riassunto del ragionamento, non verificato per Gemma 4 e con risposte che potrebbero cambiare.

**Parte automatica** (`scripts/error_analysis.py` → `docs/ERRORS.md`, `src/wsd_agent/errors.py`):
- **vicinanza in WordNet** fra senso scelto e senso gold, dalla più vicina alla più lontana: stesso synset, genitore-figlio (iperonimo diretto; per gli aggettivi satellite l'aggettivo testa del gruppo), fratelli (iperonimo diretto in comune), stesso supersenso (stesso file lessicografico, per esempio `verb.change`), supersenso diverso. Con più chiavi gold conta la relazione più vicina;
- **confronto con il caso**: per le stesse istanze, la quota di ogni relazione fra tutti i candidati sbagliati, cioè cosa darebbe un sistema che sceglie a caso un senso sbagliato;
- **frequenza**: se la risposta è il senso 1 di WordNet o l'MFS di SemCor, se il gold contiene il senso 1, se nessun senso gold compare mai in SemCor;
- per 6 sistemi (MFS, Lesk + embeddings, i due prompt diretti, v1, v2) sulla vicinanza; per la v2 anche per PoS, per strada e per lemma.

**Limite della misura**: "supersenso diverso" non vuol dire errore grossolano. I file lessicografici separano anche sensi molto vicini: *field* "a piece of land cleared of trees" (`noun.location`) contro *plain* "extensive tract of level open land" (`noun.object`); *vespers* (`noun.time`) contro "evening prayer" (`noun.communication`). La vicinanza in WordNet è quindi una stima per difetto di quanto sono fini gli errori; la parte qualitativa serve anche a misurare questo scarto.

**Parte qualitativa** (`scripts/error_sample.py` → `docs/ERROR_CARDS.md` e `docs/error_annotations.csv`; tabella in `docs/ERRORS.md`, 2026-11-10):
- campione con seed 27 dal run `2026-11-04_132928_agent-v2-react-high_ALL`: 20 errori su 313 accettate, 30 su 710 dal ciclo, 10 su 83 dal ripiego (`fallback` e `no-evidence`). Una scheda per errore: frase con la parola fra parentesi quadre, sensi candidati, voti del router, chiamate ai tool con il loro output;
- **una sola categoria principale per errore**, l'eventuale causa secondaria nella nota:
  - *grana fine*: anche la risposta si regge, un annotatore potrebbe esitare fra i due sensi;
  - *gold discutibile*: la risposta è giusta almeno quanto il gold;
  - *contesto insufficiente*: serve il resto del documento, che il modello non vede;
  - *tool fuorviante*: un tool ha spinto verso un senso chiaramente peggiore del gold (se il senso scelto si regge, l'errore va in grana fine anche quando a cambiarlo è stato un tool);
  - *senso frequente*: il contesto indica il gold, ma viene scelto il senso più frequente;
  - *errore del dataset*: gold palesemente sbagliato (scheda 25: "close ties with the Iraqi Oil Ministry" annotato `tie%1:11:00::`, cioè "pareggio");
  - *errore del modello*: aggiunta durante l'annotazione per la scheda 55 ("An entirely new band rings today" → "orchestra da ballo"), che nessuna delle altre copriva;
- Claude ha proposto categoria e nota per i 60 errori; Antonio le ha committate senza modifiche (commit f6722c2);
- **stima su tutti gli errori**: gli strati hanno frazioni di campionamento diverse (6,4%, 4,2%, 12%), quindi i conteggi del campione non si sommano così come sono. Ogni strato pesa con la sua quota di errori (`stratified_shares` in `src/wsd_agent/errors.py`): per la categoria c, somma sugli strati s di (errori in s / errori totali) × (quota di c nel campione di s);
- risultato (versione iniziale poi rimossa, vedi sotto): grana fine 30 su 60 (stima 50,6%), gold discutibile 17 (27,3%), tool fuorviante 4 (8,6%), contesto insufficiente 4 (6,4%), senso frequente 3 (4,2%), errore del dataset 1 (2,1%), errore del modello 1 (0,8%). Con 60 errori la stima dà solo l'ordine di grandezza; i giudizi di "gold discutibile" sono nostri, non di un secondo annotatore.
- **Aggiornamento (2026-11-26): rimozione dell'annotazione qualitativa soggettiva.** Poiché le categorie e le note in `docs/error_annotations.csv` erano state generate da Claude in inglese senza una revisione/validazione diretta di Antonio, si sceglie di non includere queste stime soggettive nei risultati ufficiali né nella relazione. `docs/error_annotations.csv` viene rimosso e `scripts/error_analysis.py` mantiene la sola parte automatica e oggettiva in `docs/ERRORS.md`; `scripts/error_sample.py` continua a generare solo le 60 schede grezze in `docs/ERROR_CARDS.md` come materiale di consultazione.
- **cosa fa il ciclo alla risposta veloce** (nel campione: in 10 dei 30 errori del ciclo la risposta veloce era già giusta). Contato in automatico su tutte le 2.830 istanze del ciclo su ALL (`docs/ERRORS.md`, commit df5534b). La risposta veloce coincide con il run `llm-direct-minimal`, verificato su ogni istanza. Risultato: il ciclo corregge 323 risposte sbagliate, ne rovina 165 giuste e risponde giusto a 16 delle 21 istanze senza risposta veloce valida. Il saldo è di 174 giuste in più: nel ciclo si passa dal 68,8% al 74,9% di risposte giuste. I conteggi tornano con McNemar contro il prompt spento: 355 contro 171, di cui 339 contro 165 dal ciclo; le altre 22 differenze vengono tutte dalla strada `no-evidence`. Le risposte rovinate sono il 23% degli errori del ciclo (165 su 710). Nei 10 casi del campione il cambio arriva di solito dopo `lesk_emb_scores` (metà del punteggio è la frequenza) o quando SemCor non ha esempi per il senso giusto; sui 165 non è contato. Che sia questo segnale di frequenza a causarli è un'ipotesi: l'ablation su senseval2 (D-025) non trova differenze significative.

## D-028 — Relazione: una sola architettura, l'agente ibrido ReAct (2026-11-26)
**Contesto**: la stesura della relazione (Fase 5). Fino a qui la relazione presentava due versioni dell'approfondimento: v1 (indizi in un'unica chiamata, D-019) e v2 (ciclo ReAct, D-020).

**Decisione** (di Antonio): la relazione descrive una sola architettura, l'attuale v2, chiamata semplicemente "l'agente". La v1 non è presentata come sistema e non compare nelle tabelle dei risultati, nel breakdown, nei costi e nei test di significatività. Ablation ed error analysis, che riguardano già la v2, restano invariate nei contenuti; cambia solo il nome.

**Conseguenze**:
- le domande di ricerca passano da quattro a tre (scompare "v1 contro v2");
- test di McNemar nella relazione: la famiglia principale ha due confronti (agente contro prompt diretto acceso e spento), con Bonferroni ×2; entrambi restano p < 0,0001. Sparisce la famiglia v2 contro v1 per dataset; l'ablation resta ×4. `docs/SIGNIFICANCE.md` non cambia: contiene ancora i confronti con la v1;
- la chiamata unica con tutti gli indizi (la v1) compare solo come alternativa scartata nella sezione sul ciclo ReAct, perché da lì vengono i dati che motivano il ciclo (55 tagli su 229 sullo sviluppo, contro 17 del prompt acceso) e la scelta della catena di ripiego (26 contro 32 risposte giuste sui 55 casi tagliati);
- codice, run e documenti della v1 restano nel repository.
- nel capitolo 4 è stata tolta la stima di 9.100 richieste per l'architettura ibrida: valeva per l'approfondimento a chiamata unica, mentre l'agente ReAct su ALL ne ha fatte 19.891.
