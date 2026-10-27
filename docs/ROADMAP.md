# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 2. Writer delle predizioni e run di prova (`predictions.py`, `scripts/trial_run.py`) implementati (2026-10-27), in attesa di verifica da parte di Antonio; il prossimo step è la baseline MFS / WordNet first sense.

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
- [ ] Writer delle predizioni nel formato dello scorer + run di prova
- [ ] MFS / WordNet first sense
- [ ] Simplified Lesk
- [ ] Extended Lesk (e varianti)
- [ ] Similarità semantica contesto ↔ gloss (embeddings)
- [ ] Naive Bayes supervisionato su SemCor
- [ ] Tabella risultati baseline (scorer ufficiale)

## Fase 3 — LLM e agente LangGraph
- [ ] Scelta del modello LLM e stima costi
- [ ] Baseline LLM con prompt diretto (candidati, nessun tool) sul dev set
- [ ] Tool wrappati per LangGraph (estrattore, Lesk, similarità)
- [ ] Scelta dell'architettura del grafo (ReAct / pipeline / ibrido) → `DECISIONS.md`
- [ ] Implementazione grafo + validazione + fallback + cache
- [ ] Iterazione del prompt sul dev set (SemEval-2007)

## Fase 4 — Esperimenti
- [ ] Run completi su tutti i dataset e ALL
- [ ] Ablation sui tool
- [ ] Breakdown per PoS e polisemia; costi
- [ ] Test di significatività
- [ ] Error analysis qualitativa

## Fase 5 — Report
- [ ] Struttura della relazione
- [ ] Tabelle e grafici finali
- [ ] Revisione
