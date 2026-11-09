# Test di significatività

Documento generato da `uv run python scripts/significance.py`: non modificarlo a mano,
rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.

- Data: 2026-11-09
- Commit: `3c825593d68b354e9469edd70e18513bfe067809` (nessuna modifica non committata)
- Test di McNemar esatto (D-026): contano solo le istanze giuste per un sistema e
  sbagliate per l'altro. Se i due sistemi si equivalgono, ognuna va all'uno o all'altro
  con probabilità 1/2; p è la probabilità di uno sbilanciamento almeno così grande
  (bilaterale). Un'istanza senza risposta conta come sbagliata.
- Il numero di risposte giuste di ogni run è verificato contro la recall dello scorer
  ufficiale; le F1 sono quelle dello scorer.
- Confronti multipli: correzione di Bonferroni dentro ogni famiglia (p moltiplicato per
  il numero di test della famiglia, al massimo 1). È significativa una differenza con p
  corretto < 0,05.
- Predizioni: l'ultimo run di ogni sistema in `results/` (elenco in fondo).

## Su ALL (D-021)

| Confronto (A contro B) | Istanze | F1 A | F1 B | Giuste A | Giuste B | Giuste solo per A | Giuste solo per B | p | p corretto (× 4) | Significativa a 0,05 |
|---|---|---|---|---|---|---|---|---|---|---|
| agente v2 contro agente v1 | 7.253 | 84,7 | 84,3 | 6.143 | 6.111 | 155 | 123 | 0,063 | 0,251 | no |
| agente v2 contro prompt diretto acceso | 7.253 | 84,7 | 84,0 | 6.143 | 5.875 | 396 | 128 | < 0,0001 | < 0,0001 | sì |
| agente v2 contro prompt diretto spento | 7.253 | 84,7 | 82,3 | 6.143 | 5.959 | 355 | 171 | < 0,0001 | < 0,0001 | sì |
| agente v1 contro prompt diretto acceso | 7.253 | 84,3 | 84,0 | 6.111 | 5.875 | 379 | 143 | < 0,0001 | < 0,0001 | sì |

## Agente v2 contro agente v1, per dataset (D-021)

| Confronto (A contro B) | Istanze | F1 A | F1 B | Giuste A | Giuste B | Giuste solo per A | Giuste solo per B | p | p corretto (× 5) | Significativa a 0,05 |
|---|---|---|---|---|---|---|---|---|---|---|
| agente v2 contro agente v1, Senseval-2 | 2.282 | 84,6 | 83,8 | 1.929 | 1.910 | 53 | 34 | 0,053 | 0,265 | no |
| agente v2 contro agente v1, Senseval-3 | 1.850 | 83,0 | 83,1 | 1.536 | 1.536 | 38 | 38 | 1,000 | 1,000 | no |
| agente v2 contro agente v1, SemEval-2007 (dev) | 455 | 82,9 | 81,6 | 377 | 371 | 17 | 11 | 0,345 | 1,000 | no |
| agente v2 contro agente v1, SemEval-2013 | 1.644 | 84,7 | 84,5 | 1.392 | 1.388 | 27 | 23 | 0,672 | 1,000 | no |
| agente v2 contro agente v1, SemEval-2015 | 1.022 | 88,9 | 88,7 | 909 | 906 | 20 | 17 | 0,743 | 1,000 | no |

## Ablation sui tool, Senseval-2 (D-025)

Agente v2 completo contro la v2 senza un tool. Verificato per ogni run: il router manda
nel ciclo ReAct le stesse 914 istanze, e fuori dal ciclo le predizioni sono
identiche; tutta la differenza viene dal ciclo.

| Confronto (A contro B) | Istanze | F1 A | F1 B | Giuste A | Giuste B | Giuste solo per A | Giuste solo per B | p | p corretto (× 4) | Significativa a 0,05 |
|---|---|---|---|---|---|---|---|---|---|---|
| agente v2 contro v2 senza `semcor_examples` | 2.282 | 84,6 | 83,8 | 1.929 | 1.911 | 47 | 29 | 0,050 | 0,202 | no |
| agente v2 contro v2 senza `lesk_overlap` | 2.282 | 84,6 | 84,0 | 1.929 | 1.916 | 38 | 25 | 0,130 | 0,520 | no |
| agente v2 contro v2 senza `lesk_emb_scores` | 2.282 | 84,6 | 84,7 | 1.929 | 1.932 | 35 | 38 | 0,815 | 1,000 | no |
| agente v2 contro v2 senza `related_senses` | 2.282 | 84,6 | 84,3 | 1.929 | 1.922 | 30 | 23 | 0,410 | 1,000 | no |

## Run usati

| Sistema | Dataset | Cartella in `results/` | Commit del run |
|---|---|---|---|
| agent-v2-react-high | ALL | `2026-11-04_132928_agent-v2-react-high_ALL` | `317d42e` |
| agent-v1-deep-high | ALL | `2026-11-04_132531_agent-v1-deep-high_ALL` | `317d42e` |
| llm-direct-high | ALL | `2026-11-04_132329_llm-direct-high_ALL` | `317d42e` |
| llm-direct-minimal | ALL | `2026-11-04_132323_llm-direct-minimal_ALL` | `317d42e` |
| agent-v2-react-high | senseval2 | `2026-11-04_132605_agent-v2-react-high_senseval2` | `317d42e` |
| agent-v1-deep-high | senseval2 | `2026-11-04_132353_agent-v1-deep-high_senseval2` | `317d42e` |
| agent-v2-react-high | senseval3 | `2026-11-04_132637_agent-v2-react-high_senseval3` | `317d42e` |
| agent-v1-deep-high | senseval3 | `2026-11-04_132414_agent-v1-deep-high_senseval3` | `317d42e` |
| agent-v2-react-high | semeval2007 | `2026-11-04_132700_agent-v2-react-high_semeval2007` | `317d42e` |
| agent-v1-deep-high | semeval2007 | `2026-10-30_104635_agent-v1-deep-high_semeval2007` | `c782026` |
| agent-v2-react-high | semeval2013 | `2026-11-04_132732_agent-v2-react-high_semeval2013` | `317d42e` |
| agent-v1-deep-high | semeval2013 | `2026-11-04_132431_agent-v1-deep-high_semeval2013` | `317d42e` |
| agent-v2-react-high | semeval2015 | `2026-11-04_132753_agent-v2-react-high_semeval2015` | `317d42e` |
| agent-v1-deep-high | semeval2015 | `2026-11-04_132445_agent-v1-deep-high_semeval2015` | `317d42e` |
| agent-v2-react-high-no-semcor_examples | senseval2 | `2026-11-05_220804_agent-v2-react-high-no-semcor_examples_senseval2` | `c59d796` |
| agent-v2-react-high-no-lesk_overlap | senseval2 | `2026-11-06_224303_agent-v2-react-high-no-lesk_overlap_senseval2` | `c59d796` |
| agent-v2-react-high-no-lesk_emb_scores | senseval2 | `2026-11-07_083007_agent-v2-react-high-no-lesk_emb_scores_senseval2` | `c59d796` |
| agent-v2-react-high-no-related_senses | senseval2 | `2026-11-07_184609_agent-v2-react-high-no-related_senses_senseval2` | `c59d796` |
