# Risultati delle baseline

Documento generato da `uv run python scripts/run_baselines.py --results-md docs/RESULTS.md`:
non modificarlo a mano, rilancia lo script.

- Data: 2026-10-30
- Commit: `60339b21c5560d3f309891db7f1fa7683cb02153` (nessuna modifica non committata)
- Punteggi calcolati con lo scorer ufficiale `Scorer.java`; ogni run è in `results/` (cartelle elencate in fondo).
- Fra parentesi la F1 riportata da Raganato et al. (2017), Tabelle 2 e 4, dove esiste.

## F1 per dataset

| Sistema | senseval2 | senseval3 | semeval2007 (dev) | semeval2013 | semeval2015 | ALL |
|---|---|---|---|---|---|---|
| Primo senso di WordNet | 66.8 (66.8) | 66.2 (66.2) | 55.2 (55.2) | 63.0 (63.0) | 67.8 (67.8) | 65.2 (65.2) |
| MFS su SemCor | 65.6 (65.6) | 66.0 (66.0) | 54.5 (54.5) | 63.8 (63.8) | 67.1 (67.1) | 64.8 (64.8) |
| Simplified Lesk | 64.3 | 60.8 | 52.1 | 61.3 | 65.9 | 62.2 |
| Extended Lesk (conteggio) | 50.4 (50.6) | 44.3 (44.5) | 33.6 (32.0) | 52.6 (53.6) | 52.1 (51.0) | 48.6 (48.7) |
| Extended Lesk (idf) | 49.1 (50.6) | 43.1 (44.5) | 32.5 (32.0) | 50.4 (53.6) | 50.6 (51.0) | 47.1 (48.7) |
| Lesk esteso + embeddings | 70.4 (63.0) | 66.4 (63.7) | 56.5 (56.7) | 67.5 (66.2) | 70.1 (64.6) | 67.8 (63.7) |
| Naive Bayes su SemCor | 66.5 | 67.6 | 57.0 | 63.5 | 67.9 | 65.7 |

## Su ALL

| Sistema | Risposte | P | R | F1 | F1 paper |
|---|---|---|---|---|---|
| Primo senso di WordNet | 7,253 | 65.2 | 65.2 | 65.2 | 65.2 |
| MFS su SemCor | 7,031 | 65.9 | 63.8 | 64.8 | 64.8 |
| Simplified Lesk | 7,253 | 62.2 | 62.2 | 62.2 | - |
| Extended Lesk (conteggio) | 4,746 | 61.4 | 40.2 | 48.6 | 48.7 |
| Extended Lesk (idf) | 4,746 | 59.5 | 38.9 | 47.1 | 48.7 |
| Lesk esteso + embeddings | 7,253 | 67.8 | 67.8 | 67.8 | 63.7 |
| Naive Bayes su SemCor | 7,031 | 66.8 | 64.7 | 65.7 | - |

## Sistemi supervisionati del paper (riferimento)

Addestrati su SemCor; valutati con il nostro scorer dai file di `Output_Systems_ALL/`
(per ogni dataset, le righe con il suo prefisso). Fra parentesi la F1 del paper.

| Sistema | senseval2 | senseval3 | semeval2007 (dev) | semeval2013 | semeval2015 | ALL |
|---|---|---|---|---|---|---|
| IMS | 70.9 (70.9) | 69.3 (69.3) | 61.3 (61.3) | 65.3 (65.3) | 69.5 (69.5) | 68.4 (68.4) |
| IMS-s+emb | 72.2 (72.2) | 70.4 (70.4) | 62.6 (62.6) | 65.9 (65.9) | 71.5 (71.5) | 69.6 (69.6) |
| Context2Vec | 71.8 (71.8) | 69.1 (69.1) | 61.3 (61.3) | 65.6 (65.6) | 71.9 (71.9) | 69.0 (69.0) |

## LLM

Non rieseguiti da questo script (richiedono l'API): per ogni sistema e dataset, il run più
recente in `results/`, letto dal suo `config.json`. Si rilanciano con
`uv run --env-file .env python scripts/run_llm_direct.py --thinking MINIMAL|HIGH` e
`uv run --env-file .env python scripts/run_agent.py --deep-thinking MINIMAL|HIGH`
(le risposte già ottenute vengono dalla cache `cache/llm.jsonl`).

| Sistema | Dataset | Risposte | P | R | F1 | Commit del run | Cartella in `results/` |
|---|---|---|---|---|---|---|---|
| Gemma 4 26B, prompt diretto, ragionamento spento | semeval2007 | 454 | 77.1 | 76.9 | 77.0 | `2748375` | `2026-10-29_160250_llm-direct-minimal_semeval2007` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | semeval2007 | 412 | 85.4 | 77.4 | 81.2 | `2748375` | `2026-10-29_160307_llm-direct-high_semeval2007` |
| Agente ibrido v1, approfondimento con ragionamento spento | semeval2007 | 454 | 78.2 | 78.0 | 78.1 | `c782026` | `2026-10-30_104602_agent-v1-deep-minimal_semeval2007` |
| Agente ibrido v1, approfondimento con ragionamento acceso | semeval2007 | 454 | 81.7 | 81.5 | 81.6 | `c782026` | `2026-10-30_104635_agent-v1-deep-high_semeval2007` |

## Run

| Sistema | Dataset | Cartella in `results/` |
|---|---|---|
| wn-first-sense | senseval2 | `2026-10-30_144935_wn-first-sense_senseval2` |
| mfs-semcor | senseval2 | `2026-10-30_144935_mfs-semcor_senseval2` |
| simplified-lesk | senseval2 | `2026-10-30_144935_simplified-lesk_senseval2` |
| extended-lesk | senseval2 | `2026-10-30_144935_extended-lesk_senseval2` |
| extended-lesk-idf | senseval2 | `2026-10-30_144935_extended-lesk-idf_senseval2` |
| leskext-emb | senseval2 | `2026-10-30_144935_leskext-emb_senseval2` |
| naive-bayes | senseval2 | `2026-10-30_144935_naive-bayes_senseval2` |
| wn-first-sense | senseval3 | `2026-10-30_144941_wn-first-sense_senseval3` |
| mfs-semcor | senseval3 | `2026-10-30_144941_mfs-semcor_senseval3` |
| simplified-lesk | senseval3 | `2026-10-30_144941_simplified-lesk_senseval3` |
| extended-lesk | senseval3 | `2026-10-30_144941_extended-lesk_senseval3` |
| extended-lesk-idf | senseval3 | `2026-10-30_144942_extended-lesk-idf_senseval3` |
| leskext-emb | senseval3 | `2026-10-30_144942_leskext-emb_senseval3` |
| naive-bayes | senseval3 | `2026-10-30_144942_naive-bayes_senseval3` |
| wn-first-sense | semeval2007 | `2026-10-30_144944_wn-first-sense_semeval2007` |
| mfs-semcor | semeval2007 | `2026-10-30_144944_mfs-semcor_semeval2007` |
| simplified-lesk | semeval2007 | `2026-10-30_144944_simplified-lesk_semeval2007` |
| extended-lesk | semeval2007 | `2026-10-30_144944_extended-lesk_semeval2007` |
| extended-lesk-idf | semeval2007 | `2026-10-30_144944_extended-lesk-idf_semeval2007` |
| leskext-emb | semeval2007 | `2026-10-30_144944_leskext-emb_semeval2007` |
| naive-bayes | semeval2007 | `2026-10-30_144944_naive-bayes_semeval2007` |
| wn-first-sense | semeval2013 | `2026-10-30_144948_wn-first-sense_semeval2013` |
| mfs-semcor | semeval2013 | `2026-10-30_144948_mfs-semcor_semeval2013` |
| simplified-lesk | semeval2013 | `2026-10-30_144948_simplified-lesk_semeval2013` |
| extended-lesk | semeval2013 | `2026-10-30_144948_extended-lesk_semeval2013` |
| extended-lesk-idf | semeval2013 | `2026-10-30_144948_extended-lesk-idf_semeval2013` |
| leskext-emb | semeval2013 | `2026-10-30_144948_leskext-emb_semeval2013` |
| naive-bayes | semeval2013 | `2026-10-30_144948_naive-bayes_semeval2013` |
| wn-first-sense | semeval2015 | `2026-10-30_144950_wn-first-sense_semeval2015` |
| mfs-semcor | semeval2015 | `2026-10-30_144950_mfs-semcor_semeval2015` |
| simplified-lesk | semeval2015 | `2026-10-30_144951_simplified-lesk_semeval2015` |
| extended-lesk | semeval2015 | `2026-10-30_144951_extended-lesk_semeval2015` |
| extended-lesk-idf | semeval2015 | `2026-10-30_144951_extended-lesk-idf_semeval2015` |
| leskext-emb | semeval2015 | `2026-10-30_144951_leskext-emb_semeval2015` |
| naive-bayes | semeval2015 | `2026-10-30_144951_naive-bayes_semeval2015` |
| wn-first-sense | ALL | `2026-10-30_145009_wn-first-sense_ALL` |
| mfs-semcor | ALL | `2026-10-30_145009_mfs-semcor_ALL` |
| simplified-lesk | ALL | `2026-10-30_145009_simplified-lesk_ALL` |
| extended-lesk | ALL | `2026-10-30_145009_extended-lesk_ALL` |
| extended-lesk-idf | ALL | `2026-10-30_145009_extended-lesk-idf_ALL` |
| leskext-emb | ALL | `2026-10-30_145009_leskext-emb_ALL` |
| naive-bayes | ALL | `2026-10-30_145010_naive-bayes_ALL` |
