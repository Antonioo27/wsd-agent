# Roadmap

Ogni fase si divide in step piccoli. Si spunta uno step solo dopo che Antonio l'ha verificato.
**Step corrente**: Fase 4, run completi su tutti i dataset (D-021, opzione C: prompt diretto spento e acceso, v1 e v2 accese). Fatto: prova di 20 istanze su senseval2; prompt diretto spento sui quattro dataset di test (F1 81,5 / 81,2 / 83,7 / 86,4); conteggio delle istanze nel ciclo (2.755 su 6.798); prompt diretto acceso sui quattro dataset (F1 83,3 / 82,7 / 84,6 / 88,1). v1 accesa sui quattro dataset (F1 83,8 / 83,1 / 84,5 / 88,7); v2 accesa sui quattro dataset (84,6 / 83,0 / 84,7 / 88,9), errori di rete rilanciati fino a 0; ALL dalla cache con 0 richieste (F1 ALL: v2 84,7, v1 84,3, prompt acceso 84,0, spento 82,3); McNemar su ALL (v2 contro v1 p = 0,063). Prossimo: verifica di Antonio del run completo, poi aggiornare RESULTS.md e scegliere il prossimo step della Fase 4 (ablation, breakdown, error analysis).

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
- [ ] Run completi su tutti i dataset e ALL
- [ ] Ablation sui tool
- [ ] Breakdown per PoS e polisemia; costi
- [ ] Test di significatività
- [ ] Error analysis qualitativa

## Fase 5 — Report
- [ ] Struttura della relazione
- [ ] Tabelle e grafici finali
- [ ] Revisione
