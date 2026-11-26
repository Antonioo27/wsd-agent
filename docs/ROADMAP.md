# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 5, relazione da verificare (18 pagine, compila su Overleaf senza avvisi). Descrive una sola architettura, l'agente ibrido ReAct (D-028): niente v1 nei risultati, nel breakdown, nei costi e nei test (Bonferroni ×2 sui confronti con il prompt diretto); tre domande di ricerca; sei grafici pgfplots al posto di tabelle. Aperti: "nodo" → "passo" per il router nel cap. 1, citazione di ReAct (Yao et al.), rimozione dell'analisi qualitativa soggettiva in `docs/ERRORS.md` (D-027, tenere solo la parte automatica e le schede grezze in `docs/ERROR_CARDS.md`), link al repository nelle conclusioni. In attesa di via per eventuale v3 (nuovi tool e prompt sul dev set).

## Fase 0 — Setup e comprensione
- [x] Rilettura condivisa di `CLAUDE.md` e `docs/`; elenco dubbi aperti
- [x] Scelta strumenti ambiente (venv/uv/conda, gestione dipendenze) → `DECISIONS.md`
- [x] Struttura delle cartelle del repo, `.gitignore`, `.env.example`, README minimo
- [x] Download del WSD Evaluation Framework in `data/` e ispezione manuale dei file (XML, gold key, scorer)
- [x] Verifica che `Scorer.java` compili e giri (serve Java)

## Fase 1 — Dati e WordNet
- [x] Loader del formato XML → strutture Python (frasi, istanze, lemma, PoS)
- [x] Loader delle gold key
- [x] Utility WordNet 3.0 (NLTK): candidati per (lemma, PoS), mapping synset ↔ sense key
- [x] Test: copertura del mapping (quante gold key sono raggiungibili dai candidati generati?)
- [x] Statistiche descrittive dei dataset (istanze, PoS, polisemia media)

## Fase 2 — Baseline classiche
- [x] Writer delle predizioni nel formato dello scorer + run di prova
- [x] MFS / WordNet first sense
- [x] Simplified Lesk
- [x] Extended Lesk (e varianti)
- [x] Similarità semantica contesto ↔ gloss (embeddings)
- [x] Naive Bayes supervisionato su SemCor
- [x] Tabella risultati baseline (scorer ufficiale)

## Fase 3 — LLM e agente LangGraph
- [x] Scelta del modello LLM e stima costi (D-015: Gemma 4 26B)
- [x] Baseline LLM con prompt diretto (candidati, nessun tool) sul dev set (D-016: F1 77,0 senza ragionamento, 81,2 con)
- [x] Tool wrappati per LangGraph (estrattore, Lesk, similarità) (D-017)
- [x] Scelta dell'architettura del grafo (ReAct / pipeline / ibrido) → `DECISIONS.md` (D-018: ibrida)
- [x] Implementazione grafo + validazione + fallback + cache (D-019: F1 78,1 con approfondimento senza ragionamento, 81,6 con)
- [x] Iterazione del prompt sul dev set (SemEval-2007): non fatta per scelta, iterata l'architettura (D-024)

## Fase 4 — Esperimenti
- [x] Run completi su tutti i dataset e ALL (D-021)
- [x] Ablation sui tool (D-025: nessun tool da solo indispensabile; conta di più `semcor_examples`)
- [x] Breakdown per PoS e polisemia; costi (D-022, D-023: `docs/BREAKDOWN.md`)
- [x] Test di significatività (D-026: `docs/SIGNIFICANCE.md`)
- [x] Error analysis automatica su ALL e schede campione (`docs/ERRORS.md`, `docs/ERROR_CARDS.md`; rimosse le annotazioni qualitative soggettive, D-027)

## Fase 5 — Report
- [ ] Struttura della relazione
- [ ] Tabelle e grafici finali
- [ ] Revisione
