# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 4. Fatti: run completi su tutti i dataset e ALL (D-021; F1 ALL: v2 84,7, v1 84,3, prompt acceso 84,0, spento 82,3; McNemar su ALL v2 contro v1 p = 0,063) e breakdown con costi (D-022, D-023), in `docs/BREAKDOWN.md` generato a commit pulito 868f3a0: le 20 F1 di controllo coincidono con la Tabella 4; sulle 2.984 istanze in disaccordo v2 73,3, v1 72,3, prompt acceso 71,9, spento 67,4; richieste su ALL 5.937 (prompt diretto), 8.921 (v1), 19.891 (v2); il prompt acceso dà 84 risposte giuste in meno di quello spento. Prossimo: scegliere fra ablation sui tool, error analysis qualitativa e la chiusura dei test di significatività: il McNemar su ALL e per dataset è già in D-021, ma calcolato con uno script fuori dal repo; per spuntare la casella va portato nel repo con un test.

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
- [ ] Iterazione del prompt sul dev set (SemEval-2007)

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
