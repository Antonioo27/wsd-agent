# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 4, error analysis qualitativa, da verificare: 60 errori della v2 annotati (D-027, `docs/ERROR_CARDS.md`, `docs/error_annotations.csv`; stima: grana fine 50,6%, gold discutibile 27,3%), tabella in `docs/ERRORS.md`. Prima: test di significatività nel repo (D-026, `docs/SIGNIFICANCE.md`: gli agenti battono i prompt diretti, p < 0,0001; v2 contro v1 non significativo, p corretto 0,251); ablation sui tool su senseval2 (D-025: F1 da 83,8 a 84,7 contro 84,6 della v2 completa, nessuna differenza significativa; `semcor_examples` è il tool che pesa di più); breakdown e costi (D-022, D-023, `docs/BREAKDOWN.md`); run completi (D-021; F1 ALL: v2 84,7, v1 84,3, prompt acceso 84,0, spento 82,3); prompt non iterato per scelta (D-024).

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
- [ ] Error analysis qualitativa

## Fase 5 — Report
- [ ] Struttura della relazione
- [ ] Tabelle e grafici finali
- [ ] Revisione
