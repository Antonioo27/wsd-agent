# CLAUDE.md — Progetto NLP: agente LLM per Word-Sense Disambiguation

Questo file viene letto all'inizio di ogni sessione. Contiene il contesto del progetto e, soprattutto, **come vogliamo lavorare insieme**. I dettagli tecnici sono in `docs/`.

## Chi sono e cosa sto facendo

Sono Antonio, studente della laurea magistrale in Informatica all'Università di Bologna. Questo è il progetto d'esame del corso di **Natural Language Processing** del prof. **Fabio Tamburini**.

Traccia scelta (n. 1 della lista del docente): *creare un agente LLM che risolva un problema usando LangGraph*. Il problema che ho proposto, e che il professore ha approvato, è la **Word-Sense Disambiguation (WSD) all-words a grana fine su WordNet 3.0**.

Indicazioni del professore (vincolanti):
- usare **LangGraph** (non solo LangChain), perché più flessibile;
- valutare sul **WSD Unified Evaluation Framework** di Raganato, Camacho-Collados, Navigli (EACL 2017): http://lcl.uniroma1.it/wsdeval/
- **NON usare XL-WSD** (il framework multilingue successivo).

## Documenti di riferimento (leggili prima di proporre qualcosa)

| File | Contenuto |
|---|---|
| `docs/PROJECT_BRIEF.md` | Specifica del progetto: obiettivo, dati, architettura proposta, baseline, metriche, rischi |
| `docs/COURSE_CONTEXT.md` | Gli argomenti del corso di Tamburini rilevanti per il progetto (Lesk, Naive Bayes, WordNet, embeddings, BERT, prompting) |
| `docs/ROADMAP.md` | Fasi del progetto con checkbox. Aggiornalo a fine di ogni step concluso |
| `docs/DECISIONS.md` | Registro delle decisioni prese (con alternative scartate e motivazione) |
| `docs/DATA_NOTES.md` | Dati verificati sui file: formato XML e gold, statistiche, comportamento dello scorer, numeri del paper |

## Come lavoriamo (la parte più importante)

Voglio **capire e controllare tutto ciò che viene scritto**, non ricevere un progetto già fatto. Il progetto lo devo discutere all'esame. Quindi:

1. **Un passo alla volta.** Lavora su uno step piccolo e ben definito della roadmap. Non anticipare fasi successive e non generare molti file in un colpo solo.
2. **Proponi prima, implementa dopo.** Prima di scrivere codice non banale, descrivi in breve cosa vuoi fare, quali file toccherai e perché. Aspetta il mio via.
3. **Le scelte sono mie.** Quando c'è una decisione di design (libreria, architettura del grafo, modello LLM, formato dei dati, metrica…), presentami 2-3 opzioni con pro/contro concreti e una tua raccomandazione motivata. Poi decido io. Registra la decisione in `docs/DECISIONS.md`.
4. **Spiega dopo ogni step.** Al termine di ogni step dimmi:
   - cosa hai fatto e perché;
   - come verificarlo io stesso (comando da lanciare, output atteso);
   - un **esempio concreto** (es. una frase reale del dataset che passa attraverso il codice, con i numeri veri che escono).
5. **Collega la teoria al corso.** Quando implementi un concetto visto a lezione (Lesk, Naive Bayes, similarità coseno, embeddings…), richiama brevemente il concetto e come si mappa nel codice. Se una formula entra nel codice, scomponila variabile per variabile.
6. **Fermati e chiedi** quando: qualcosa è ambiguo, un comando costa soldi (chiamate API a pagamento su molte istanze), un comando è lento o distruttivo, o la documentazione che trovi contraddice ciò che c'è in `docs/`.
7. **Non inventare.** Numeri di letteratura, API di librerie e formati di file vanno verificati (documentazione ufficiale, paper, file reali). Se non sei sicuro, dillo.

## Convenzioni

- **Lingua**: conversazione e documentazione (`docs/`, report) in **italiano**. Codice, nomi di variabili, docstring e commenti in **inglese**.
- **Python** ≥ 3.11, ambiente virtuale isolato, dipendenze con versioni fissate.
- **LangGraph / LangChain**: le API cambiano spesso. Prima di usarle, controlla la documentazione corrente e fissa le versioni in uso.
- **Riproducibilità**: temperature 0, seed fissati, cache su disco delle risposte LLM (stesso input → nessuna nuova chiamata), log di ogni run in `results/` con configurazione, versione del modello, data.
- **Valutazione**: i numeri finali vanno sempre calcolati con lo **scorer ufficiale** del framework (`Scorer.java`). Un eventuale scorer Python va prima verificato contro quello ufficiale.
- **Dati**: la cartella `data/` non va su git (dataset scaricati). Niente segreti (API key) nel repo: usa `.env` + `.gitignore`.
- **Git**: commit piccoli e frequenti. Alla fine di ogni step proponimi un messaggio di commit, il commit lo faccio io.
- **Test**: test brevi (pytest) per le parti deterministiche (caricamento dati, mapping sense key ↔ synset, Lesk, scorer).

## Fine sessione

Prima di chiudere una sessione di lavoro: aggiorna `docs/ROADMAP.md` (cosa è fatto, cosa è il prossimo step) e `docs/DECISIONS.md` (se abbiamo deciso qualcosa), così la sessione successiva riparte senza perdere contesto.
