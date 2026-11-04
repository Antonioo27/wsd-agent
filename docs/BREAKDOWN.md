# Breakdown dei risultati su ALL

Documento generato da `uv run python scripts/breakdown.py`: non modificarlo a mano,
rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.

- Data: 2026-11-04
- Commit: `868f3a04c1142a70bfa3db30a32381601bb29b53` (nessuna modifica non committata)
- F1 calcolata con lo scorer ufficiale `Scorer.java` su ogni sottoinsieme: file gold e
  file di predizioni ridotti alle sole istanze del gruppo (D-022). Un'istanza senza
  risposta conta come errore (abbassa la recall).
- Fra parentesi il numero di istanze di ogni gruppo; l'ultima colonna è la F1 su tutto ALL.
- Predizioni: l'ultimo run su ALL di ogni sistema in `results/` (elenco in fondo); IMS,
  IMS-s+emb e Context2Vec dai file del paper in `Output_Systems_ALL/` (addestrati su SemCor).

## Per parte del discorso

Fra parentesi nelle celle la F1 della Tabella 4 di Raganato et al. (2017), dove esiste.
Primo senso di WordNet e MFS danno le stesse risposte del paper (D-010) e IMS,
IMS-s+emb e Context2Vec sono i file del paper, quindi le loro F1 devono coincidere:
verifica, tutte le 20 F1 coincidono con la Tabella 4. Il nostro Lesk esteso + embeddings è un'implementazione diversa
da quella del paper (D-013), quindi non deve coincidere.

| Sistema | Nomi (4,300) | Verbi (1,652) | Aggettivi (955) | Avverbi (346) | ALL |
|---|---|---|---|---|---|
| Primo senso di WordNet | 67.6 (67.6) | 50.3 (50.3) | 74.3 (74.3) | 80.9 (80.9) | 65.2 |
| MFS su SemCor | 67.6 (67.6) | 49.6 (49.6) | 73.1 (73.1) | 80.5 (80.5) | 64.8 |
| Lesk esteso + embeddings | 71.9 (69.8) | 51.2 (51.2) | 74.0 (51.7) | 79.5 (80.6) | 67.8 |
| Naive Bayes su SemCor | 68.0 | 51.4 | 75.2 | 80.5 | 65.7 |
| IMS | 70.4 (70.4) | 56.1 (56.1) | 75.6 (75.6) | 82.9 (82.9) | 68.4 |
| IMS-s+emb | 71.9 (71.9) | 56.9 (56.9) | 75.9 (75.9) | 84.7 (84.7) | 69.6 |
| Context2Vec | 71.0 (71.0) | 57.6 (57.6) | 75.2 (75.2) | 82.7 (82.7) | 69.0 |
| Prompt diretto, ragionamento spento | 84.7 | 74.1 | 84.8 | 84.4 | 82.3 |
| Prompt diretto, ragionamento acceso | 86.1 | 76.5 | 85.6 | 87.9 | 84.0 |
| Agente v1, ragionamento acceso | 86.5 | 77.0 | 85.9 | 88.2 | 84.3 |
| Agente v2 ReAct, ragionamento acceso | 86.8 | 77.9 | 85.8 | 87.9 | 84.7 |

## Per polisemia

Gruppi per numero di sensi candidati in WordNet, come in `docs/DATA_NOTES.md`.

| Sistema | 1 (1,316) | 2-3 (1,856) | 4-7 (2,423) | 8-15 (1,271) | 16+ (387) | ALL |
|---|---|---|---|---|---|---|
| Primo senso di WordNet | 100.0 | 70.4 | 59.5 | 44.6 | 25.1 | 65.2 |
| MFS su SemCor | 100.0 | 68.4 | 59.3 | 46.0 | 25.1 | 64.8 |
| Lesk esteso + embeddings | 100.0 | 71.8 | 63.4 | 48.9 | 29.5 | 67.8 |
| Naive Bayes su SemCor | 100.0 | 69.6 | 60.0 | 46.9 | 28.7 | 65.7 |
| IMS | 100.0 | 71.3 | 64.1 | 49.5 | 36.4 | 68.4 |
| IMS-s+emb | 100.0 | 72.7 | 65.5 | 51.2 | 38.2 | 69.6 |
| Context2Vec | 100.0 | 70.4 | 64.4 | 52.5 | 40.8 | 69.0 |
| Prompt diretto, ragionamento spento | 100.0 | 84.2 | 80.6 | 68.6 | 68.4 | 82.3 |
| Prompt diretto, ragionamento acceso | 100.0 | 85.0 | 82.8 | 71.2 | 69.6 | 84.0 |
| Agente v1, ragionamento acceso | 100.0 | 86.4 | 82.9 | 72.0 | 69.9 | 84.3 |
| Agente v2 ReAct, ragionamento acceso | 100.0 | 87.0 | 83.1 | 73.0 | 70.7 | 84.7 |

## Per strada del router

La strada che il router degli agenti v1 e v2 dà a ogni istanza (è la stessa per
entrambi): una sola candidata, accordo fra risposta veloce, voto MFS e voto
Lesk + embeddings (risposta accettata), oppure disaccordo (approfondimento in v1,
ciclo ReAct in v2). Dipende solo dall'istanza, quindi divide anche gli altri sistemi:
gli agenti differiscono dal prompt diretto spento solo sulle istanze in disaccordo.

| Sistema | Monosemiche (1,316) | Accordo (accettate) (2,953) | Disaccordo (approfondite) (2,984) | ALL |
|---|---|---|---|---|
| Primo senso di WordNet | 100.0 | 88.6 | 26.6 | 65.2 |
| MFS su SemCor | 100.0 | 89.1 | 23.8 | 64.8 |
| Lesk esteso + embeddings | 100.0 | 89.4 | 32.2 | 67.8 |
| Naive Bayes su SemCor | 100.0 | 85.0 | 30.2 | 65.7 |
| IMS | 100.0 | 86.1 | 37.0 | 68.4 |
| IMS-s+emb | 100.0 | 85.3 | 40.7 | 69.6 |
| Context2Vec | 100.0 | 81.0 | 43.6 | 69.0 |
| Prompt diretto, ragionamento spento | 100.0 | 89.4 | 67.4 | 82.3 |
| Prompt diretto, ragionamento acceso | 100.0 | 88.4 | 71.9 | 84.0 |
| Agente v1, ragionamento acceso | 100.0 | 89.4 | 72.3 | 84.3 |
| Agente v2 ReAct, ragionamento acceso | 100.0 | 89.4 | 73.3 | 84.7 |

## Costi dei sistemi LLM

Richieste e token sommati dalle chiamate registrate in `outcomes.jsonl` (D-023), con i
conteggi riportati dall'API. Si contano solo le chiamate riuscite, cioè quelle di un run
senza errori di rete; non si contano i pochi token della risposta visibile (il numero
del senso o la chiamata a un tool), che `outcomes.jsonl` non registra. Fra parentesi
la media per istanza, su tutte le 7,253 istanze di ALL. Le ore minime sono le richieste
divise per il limite gratuito di 30 richieste al minuto (D-015):
un conto, non una misura; il limite sui token al minuto può allungarle.

| Sistema | Richieste | Token in ingresso | Token di ragionamento | Chiamate tagliate a 4096 token | Ore minime |
|---|---|---|---|---|---|
| Prompt diretto, ragionamento spento | 5,937 (0.82) | 1,641,706 (226) | 3 (0) | 0 | 3.3 |
| Prompt diretto, ragionamento acceso | 5,937 (0.82) | 1,641,706 (226) | 6,259,456 (863) | 514 | 3.3 |
| Agente v1, ragionamento acceso | 8,921 (1.23) | 4,835,680 (667) | 5,194,458 (716) | 574 | 5.0 |
| Agente v2 ReAct, ragionamento acceso | 19,891 (2.74) | 21,633,905 (2983) | 5,768,802 (795) | 212 | 11.1 |

### Per strada del router

Media per istanza del gruppo: richieste, e token in ingresso + di ragionamento. Le
monosemiche non costano nulla a nessun sistema: la risposta è l'unica candidata.

| Sistema | Accordo: richieste | Accordo: token | Disaccordo: richieste | Disaccordo: token |
|---|---|---|---|---|
| Prompt diretto, ragionamento spento | 1.00 | 236 | 1.00 | 316 |
| Prompt diretto, ragionamento acceso | 1.00 | 1,054 | 1.00 | 1,605 |
| Agente v1, ragionamento acceso | 1.00 | 236 | 2.00 | 3,128 |
| Agente v2 ReAct, ragionamento acceso | 1.00 | 236 | 5.68 | 8,949 |

### Costo del guadagno

Rispetto al prompt diretto, ragionamento spento: risposte giuste in più, e quanto costa
ognuna in token (ingresso + ragionamento).

| Sistema | Risposte giuste | In più | Richieste in più | Token in più | Token in più per risposta giusta in più |
|---|---|---|---|---|---|
| Prompt diretto, ragionamento spento | 5,959 | - | - | - | - |
| Prompt diretto, ragionamento acceso | 5,875 | -84 | +0 | +6,259,453 | - |
| Agente v1, ragionamento acceso | 6,111 | +152 | +2,984 | +8,388,429 | 55,187 |
| Agente v2 ReAct, ragionamento acceso | 6,143 | +184 | +13,954 | +25,760,998 | 140,005 |

## Run usati

| Sistema | Cartella in `results/` | Commit del run |
|---|---|---|
| Primo senso di WordNet | `2026-11-04_133055_wn-first-sense_ALL` | `317d42e` |
| MFS su SemCor | `2026-11-04_133056_mfs-semcor_ALL` | `317d42e` |
| Lesk esteso + embeddings | `2026-11-04_133056_leskext-emb_ALL` | `317d42e` |
| Naive Bayes su SemCor | `2026-11-04_133056_naive-bayes_ALL` | `317d42e` |
| Prompt diretto, ragionamento spento | `2026-11-04_132323_llm-direct-minimal_ALL` | `317d42e` |
| Prompt diretto, ragionamento acceso | `2026-11-04_132329_llm-direct-high_ALL` | `317d42e` |
| Agente v1, ragionamento acceso | `2026-11-04_132531_agent-v1-deep-high_ALL` | `317d42e` |
| Agente v2 ReAct, ragionamento acceso | `2026-11-04_132928_agent-v2-react-high_ALL` | `317d42e` |
