# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 4, ablation sui tool (D-025): v2 accesa su senseval2 togliendo uno alla volta `semcor_examples`, `lesk_overlap`, `lesk_emb_scores`, `related_senses` (4 run da circa 4.200 richieste e 11-12 ore). Fatto: opzione `--without-tool` in `scripts/run_agent.py`, test, replay della v2 completa con 0 richieste, prova di 20 istanze. Prossimo: commit, poi i 4 run uno alla volta; nel frattempo test di significatività nel repo ed error analysis. Prima: breakdown e costi (D-022, D-023, `docs/BREAKDOWN.md`); run completi (D-021; F1 ALL: v2 84,7, v1 84,3, prompt acceso 84,0, spento 82,3); prompt non iterato per scelta (D-024).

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
- [ ] Ablation sui tool
- [x] Breakdown per PoS e polisemia; costi (D-022, D-023: `docs/BREAKDOWN.md`)
- [ ] Test di significatività
- [ ] Error analysis qualitativa

## Fase 5 — Report
- [ ] Struttura della relazione
- [ ] Tabelle e grafici finali
- [ ] Revisione
