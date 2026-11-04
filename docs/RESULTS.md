# Risultati delle baseline

Documento generato da `uv run python scripts/run_baselines.py --results-md docs/RESULTS.md`:
non modificarlo a mano, rilancia lo script.

- Data: 2026-11-04
- Commit: `317d42e9a88ee3755b1f5045ba805c6af636d853` (nessuna modifica non committata)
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
`uv run --env-file .env python scripts/run_agent.py --version 1|2 --deep-thinking MINIMAL|HIGH`
(le risposte già ottenute vengono dalla cache `cache/llm.jsonl`).

| Sistema | Dataset | Risposte | P | R | F1 | Commit del run | Cartella in `results/` |
|---|---|---|---|---|---|---|---|
| Gemma 4 26B, prompt diretto, ragionamento spento | senseval2 | 2,273 | 81.7 | 81.3 | 81.5 | `317d42e` | `2026-11-04_132243_llm-direct-minimal_senseval2` |
| Gemma 4 26B, prompt diretto, ragionamento spento | senseval3 | 1,846 | 81.3 | 81.1 | 81.2 | `317d42e` | `2026-11-04_132251_llm-direct-minimal_senseval3` |
| Gemma 4 26B, prompt diretto, ragionamento spento | semeval2007 | 454 | 77.1 | 76.9 | 77.0 | `2748375` | `2026-10-29_160250_llm-direct-minimal_semeval2007` |
| Gemma 4 26B, prompt diretto, ragionamento spento | semeval2013 | 1,636 | 83.9 | 83.5 | 83.7 | `317d42e` | `2026-11-04_132301_llm-direct-minimal_semeval2013` |
| Gemma 4 26B, prompt diretto, ragionamento spento | semeval2015 | 1,018 | 86.5 | 86.2 | 86.4 | `317d42e` | `2026-11-04_132313_llm-direct-minimal_semeval2015` |
| Gemma 4 26B, prompt diretto, ragionamento spento | ALL | 7,227 | 82.5 | 82.2 | 82.3 | `317d42e` | `2026-11-04_132323_llm-direct-minimal_ALL` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | senseval2 | 2,110 | 86.7 | 80.1 | 83.3 | `317d42e` | `2026-11-04_132247_llm-direct-high_senseval2` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | senseval3 | 1,721 | 85.8 | 79.8 | 82.7 | `317d42e` | `2026-11-04_132256_llm-direct-high_senseval3` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | semeval2007 | 412 | 85.4 | 77.4 | 81.2 | `2748375` | `2026-10-29_160307_llm-direct-high_semeval2007` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | semeval2013 | 1,542 | 87.4 | 81.9 | 84.6 | `317d42e` | `2026-11-04_132307_llm-direct-high_semeval2013` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | semeval2015 | 954 | 91.2 | 85.1 | 88.1 | `317d42e` | `2026-11-04_132317_llm-direct-high_semeval2015` |
| Gemma 4 26B, prompt diretto, ragionamento acceso | ALL | 6,739 | 87.2 | 81.0 | 84.0 | `317d42e` | `2026-11-04_132329_llm-direct-high_ALL` |
| Agente ibrido v1, approfondimento con ragionamento spento | semeval2007 | 454 | 78.2 | 78.0 | 78.1 | `c782026` | `2026-10-30_104602_agent-v1-deep-minimal_semeval2007` |
| Agente ibrido v1, approfondimento con ragionamento acceso | senseval2 | 2,278 | 83.8 | 83.7 | 83.8 | `317d42e` | `2026-11-04_132353_agent-v1-deep-high_senseval2` |
| Agente ibrido v1, approfondimento con ragionamento acceso | senseval3 | 1,848 | 83.1 | 83.0 | 83.1 | `317d42e` | `2026-11-04_132414_agent-v1-deep-high_senseval3` |
| Agente ibrido v1, approfondimento con ragionamento acceso | semeval2007 | 454 | 81.7 | 81.5 | 81.6 | `c782026` | `2026-10-30_104635_agent-v1-deep-high_semeval2007` |
| Agente ibrido v1, approfondimento con ragionamento acceso | semeval2013 | 1,642 | 84.5 | 84.4 | 84.5 | `317d42e` | `2026-11-04_132431_agent-v1-deep-high_semeval2013` |
| Agente ibrido v1, approfondimento con ragionamento acceso | semeval2015 | 1,021 | 88.7 | 88.6 | 88.7 | `317d42e` | `2026-11-04_132445_agent-v1-deep-high_semeval2015` |
| Agente ibrido v1, approfondimento con ragionamento acceso | ALL | 7,243 | 84.4 | 84.3 | 84.3 | `317d42e` | `2026-11-04_132531_agent-v1-deep-high_ALL` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | senseval2 | 2,280 | 84.6 | 84.5 | 84.6 | `317d42e` | `2026-11-04_132605_agent-v2-react-high_senseval2` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | senseval3 | 1,850 | 83.0 | 83.0 | 83.0 | `317d42e` | `2026-11-04_132637_agent-v2-react-high_senseval3` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | semeval2007 | 454 | 83.0 | 82.9 | 82.9 | `317d42e` | `2026-11-04_132700_agent-v2-react-high_semeval2007` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | semeval2013 | 1,643 | 84.7 | 84.7 | 84.7 | `317d42e` | `2026-11-04_132732_agent-v2-react-high_semeval2013` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | semeval2015 | 1,022 | 88.9 | 88.9 | 88.9 | `317d42e` | `2026-11-04_132753_agent-v2-react-high_semeval2015` |
| Agente ibrido v2, approfondimento ReAct con ragionamento acceso | ALL | 7,249 | 84.7 | 84.7 | 84.7 | `317d42e` | `2026-11-04_132928_agent-v2-react-high_ALL` |

## Run

| Sistema | Dataset | Cartella in `results/` |
|---|---|---|
| wn-first-sense | senseval2 | `2026-11-04_133012_wn-first-sense_senseval2` |
| mfs-semcor | senseval2 | `2026-11-04_133013_mfs-semcor_senseval2` |
| simplified-lesk | senseval2 | `2026-11-04_133013_simplified-lesk_senseval2` |
| extended-lesk | senseval2 | `2026-11-04_133013_extended-lesk_senseval2` |
| extended-lesk-idf | senseval2 | `2026-11-04_133013_extended-lesk-idf_senseval2` |
| leskext-emb | senseval2 | `2026-11-04_133013_leskext-emb_senseval2` |
| naive-bayes | senseval2 | `2026-11-04_133013_naive-bayes_senseval2` |
| wn-first-sense | senseval3 | `2026-11-04_133020_wn-first-sense_senseval3` |
| mfs-semcor | senseval3 | `2026-11-04_133020_mfs-semcor_senseval3` |
| simplified-lesk | senseval3 | `2026-11-04_133020_simplified-lesk_senseval3` |
| extended-lesk | senseval3 | `2026-11-04_133021_extended-lesk_senseval3` |
| extended-lesk-idf | senseval3 | `2026-11-04_133021_extended-lesk-idf_senseval3` |
| leskext-emb | senseval3 | `2026-11-04_133021_leskext-emb_senseval3` |
| naive-bayes | senseval3 | `2026-11-04_133021_naive-bayes_senseval3` |
| wn-first-sense | semeval2007 | `2026-11-04_133024_wn-first-sense_semeval2007` |
| mfs-semcor | semeval2007 | `2026-11-04_133024_mfs-semcor_semeval2007` |
| simplified-lesk | semeval2007 | `2026-11-04_133024_simplified-lesk_semeval2007` |
| extended-lesk | semeval2007 | `2026-11-04_133024_extended-lesk_semeval2007` |
| extended-lesk-idf | semeval2007 | `2026-11-04_133024_extended-lesk-idf_semeval2007` |
| leskext-emb | semeval2007 | `2026-11-04_133024_leskext-emb_semeval2007` |
| naive-bayes | semeval2007 | `2026-11-04_133024_naive-bayes_semeval2007` |
| wn-first-sense | semeval2013 | `2026-11-04_133029_wn-first-sense_semeval2013` |
| mfs-semcor | semeval2013 | `2026-11-04_133029_mfs-semcor_semeval2013` |
| simplified-lesk | semeval2013 | `2026-11-04_133029_simplified-lesk_semeval2013` |
| extended-lesk | semeval2013 | `2026-11-04_133029_extended-lesk_semeval2013` |
| extended-lesk-idf | semeval2013 | `2026-11-04_133029_extended-lesk-idf_semeval2013` |
| leskext-emb | semeval2013 | `2026-11-04_133029_leskext-emb_semeval2013` |
| naive-bayes | semeval2013 | `2026-11-04_133029_naive-bayes_semeval2013` |
| wn-first-sense | semeval2015 | `2026-11-04_133032_wn-first-sense_semeval2015` |
| mfs-semcor | semeval2015 | `2026-11-04_133032_mfs-semcor_semeval2015` |
| simplified-lesk | semeval2015 | `2026-11-04_133032_simplified-lesk_semeval2015` |
| extended-lesk | semeval2015 | `2026-11-04_133032_extended-lesk_semeval2015` |
| extended-lesk-idf | semeval2015 | `2026-11-04_133032_extended-lesk-idf_semeval2015` |
| leskext-emb | semeval2015 | `2026-11-04_133032_leskext-emb_semeval2015` |
| naive-bayes | semeval2015 | `2026-11-04_133032_naive-bayes_semeval2015` |
| wn-first-sense | ALL | `2026-11-04_133055_wn-first-sense_ALL` |
| mfs-semcor | ALL | `2026-11-04_133056_mfs-semcor_ALL` |
| simplified-lesk | ALL | `2026-11-04_133056_simplified-lesk_ALL` |
| extended-lesk | ALL | `2026-11-04_133056_extended-lesk_ALL` |
| extended-lesk-idf | ALL | `2026-11-04_133056_extended-lesk-idf_ALL` |
| leskext-emb | ALL | `2026-11-04_133056_leskext-emb_ALL` |
| naive-bayes | ALL | `2026-11-04_133056_naive-bayes_ALL` |
