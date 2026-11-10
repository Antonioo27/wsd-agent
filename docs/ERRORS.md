# Error analysis su ALL: parte automatica

Documento generato da `uv run python scripts/error_analysis.py`: non modificarlo a mano,
rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.

- Data: 2026-11-10
- Commit: `df5534b6441e4b7617b957a285143b221d511fbc` (nessuna modifica non committata)
- Predizioni: l'ultimo run su ALL di ogni sistema in `results/` (elenco in fondo).
- Un errore è una risposta che non è fra le chiavi gold dell'istanza (D-026). Le
  monosemiche non si possono sbagliare; le istanze senza risposta sono contate a parte.

## Errori dell'agente v2 per strada

La v2 sbaglia 1.106 istanze e ne lascia 4 senza risposta: 1.110 su 7.253.

| Strada | Istanze | Sbagliate o senza risposta | % |
|---|---|---|---|
| Monosemiche | 1.316 | 0 | 0,0 |
| Accettate (risposta veloce = MFS = Lesk+emb) | 2.953 | 313 | 10,6 |
| Ciclo ReAct, risposta data | 2.830 | 710 | 25,1 |
| Ciclo tagliato, risposta veloce | 63 | 45 | 71,4 |
| Ciclo tagliato o non valido, prompt senza indizi | 87 | 38 | 43,7 |
| Senza risposta | 4 | 4 | 100,0 |

## Cosa fa il ciclo ReAct alla risposta veloce

La risposta veloce è il prompt diretto con il ragionamento spento: per ogni istanza
è identica alla risposta del run `llm-direct-minimal` (verificato). Per le
2.830 istanze che il router manda nel ciclo, risposta veloce contro finale.
Una risposta veloce non valida (non è un numero di senso) manda sempre nel ciclo, e lì
anche il prompt spento non ha risposta.

| Risposta veloce → risposta finale | Istanze | % del ciclo |
|---|---|---|
| giusta → giusta | 1.781 | 62,9 |
| giusta → sbagliata (il ciclo la rovina) | 165 | 5,8 |
| sbagliata → giusta (il ciclo la corregge) | 323 | 11,4 |
| sbagliata → sbagliata | 540 | 19,1 |
| non valida → giusta | 16 | 0,6 |
| non valida → sbagliata | 5 | 0,2 |

Nel ciclo la risposta veloce è giusta in 1.946 istanze (68,8%), la risposta finale in 2.120 (74,9%): il ciclo corregge
323 risposte sbagliate, ne rovina 165 giuste e risponde giusto a 16 delle 21 senza risposta veloce valida:
174 giuste in più.

Su tutto ALL le istanze giuste solo per la v2 sono 355, di cui 339 dal ciclo, e quelle giuste solo per il prompt spento
171, di cui 165 dal ciclo: sono i conteggi del test di McNemar in `docs/SIGNIFICANCE.md`. Fuori dal
ciclo le differenze vengono da: ciclo tagliato o non valido, prompt senza indizi (22).

## Quanto è vicino in WordNet il senso sbagliato

Relazione fra il senso scelto e il senso gold, dalla più vicina alla più lontana (D-027):
stesso synset, genitore-figlio, fratelli, stesso supersenso, supersenso diverso. Genitore-figlio: uno è
l'iperonimo diretto dell'altro. Fratelli: hanno un iperonimo diretto in comune. Stesso
supersenso: stesso file lessicografico (per esempio `verb.change`, il campo dopo il `%`
della sense key). Con più chiavi gold conta la relazione più vicina.

### Per sistema, su nomi e verbi (percentuali sugli errori)

Solo nomi e verbi, dove WordNet ha una gerarchia di iperonimi.

| Sistema | Errori | Stesso synset | Genitore-figlio | Fratelli | Stesso supersenso | Supersenso diverso |
|---|---|---|---|---|---|---|
| MFS su SemCor | 2.097 | 0,0 | 0,8 | 4,7 | 30,1 | 64,4 |
| Lesk esteso + embeddings | 2.016 | 0,0 | 0,7 | 5,5 | 32,5 | 61,3 |
| Prompt diretto, ragionamento spento | 1.072 | 0,0 | 1,2 | 6,2 | 35,1 | 57,5 |
| Prompt diretto, ragionamento acceso | 731 | 0,0 | 1,0 | 6,3 | 34,7 | 58,0 |
| Agente v1, ragionamento acceso | 958 | 0,0 | 1,0 | 7,7 | 33,2 | 58,0 |
| Agente v2 ReAct, ragionamento acceso | 929 | 0,0 | 1,2 | 7,6 | 33,8 | 57,4 |

**A caso**: sulle stesse istanze sbagliate, la quota di ogni relazione fra tutti i sensi
candidati sbagliati, cioè cosa darebbe un sistema che sceglie a caso un senso sbagliato.

| Istanze sbagliate da | Errori | Stesso synset | Genitore-figlio | Fratelli | Stesso supersenso | Supersenso diverso |
|---|---|---|---|---|---|---|
| MFS su SemCor | 2.097 | 0,0 | 0,5 | 2,9 | 25,5 | 71,1 |
| Lesk esteso + embeddings | 2.016 | 0,0 | 0,5 | 2,9 | 26,8 | 69,8 |
| Prompt diretto, ragionamento spento | 1.072 | 0,0 | 0,6 | 3,5 | 28,5 | 67,4 |
| Prompt diretto, ragionamento acceso | 731 | 0,0 | 0,5 | 4,1 | 29,9 | 65,4 |
| Agente v1, ragionamento acceso | 958 | 0,0 | 0,6 | 3,6 | 28,1 | 67,7 |
| Agente v2 ReAct, ragionamento acceso | 929 | 0,0 | 0,6 | 3,6 | 28,0 | 67,8 |

### Agente v2, per parte del discorso

Per gli aggettivi satellite il genitore è l'aggettivo testa del gruppo (per esempio
*past* per *ancient* nel senso "belonging to times long past"). Quasi tutti gli
aggettivi sono in `adj.all` e tutti gli avverbi in `adv.all`, e gli avverbi non hanno
iperonimi: per loro il supersenso non distingue nulla.

| Gruppo | Errori | Stesso synset | Genitore-figlio | Fratelli | Stesso supersenso | Supersenso diverso |
|---|---|---|---|---|---|---|
| Nomi, risposte della v2 | 565 | 0,0 | 0,2 | 5,5 | 32,2 | 62,1 |
| Nomi, a caso | 565 | 0,0 | 0,1 | 3,4 | 25,4 | 71,1 |
| Verbi, risposte della v2 | 364 | 0,0 | 2,7 | 11,0 | 36,3 | 50,0 |
| Verbi, a caso | 364 | 0,0 | 1,3 | 4,0 | 32,1 | 62,6 |
| Aggettivi, risposte della v2 | 135 | 0,0 | 0,0 | 1,5 | 87,4 | 11,1 |
| Aggettivi, a caso | 135 | 0,0 | 0,0 | 2,4 | 88,1 | 9,5 |
| Avverbi, risposte della v2 | 42 | 0,0 | 0,0 | 0,0 | 100,0 | 0,0 |
| Avverbi, a caso | 42 | 0,0 | 0,0 | 0,0 | 100,0 | 0,0 |

## Frequenza dei sensi

Per ogni gruppo di istanze polisemiche: quante volte la risposta della v2 è il primo
senso di WordNet o il senso più frequente in SemCor (MFS), quante volte il gold contiene
il primo senso di WordNet e quante volte nessun senso gold compare mai in SemCor per
quel lemma.

| Gruppo | Istanze | Risposta = senso 1 | Risposta = MFS | Gold = senso 1 | Gold mai in SemCor |
|---|---|---|---|---|---|
| Tutte le polisemiche | 5.937 | - | - | 57,5 | 11,6 |
| Giuste per la v2 | 4.827 | 64,1 | 62,4 | 64,9 | 10,2 |
| Sbagliate dalla v2 (con risposta) | 1.106 | 45,1 | 44,4 | 25,0 | 17,8 |
| di cui accettate | 313 | 99,4 | 99,4 | 0,3 | 21,1 |
| di cui dal ciclo ReAct o dal ripiego | 793 | 23,7 | 22,7 | 34,8 | 16,5 |

## I 15 lemmi con più errori della v2

| Lemma | PoS | Sensi candidati | Istanze in ALL | Errori della v2 |
|---|---|---|---|---|
| game | nomi | 11 | 26 | 23 |
| say | verbi | 11 | 42 | 22 |
| study | nomi | 10 | 23 | 15 |
| have | verbi | 19 | 30 | 14 |
| find | verbi | 16 | 27 | 13 |
| stranger | nomi | 2 | 11 | 11 |
| involve | verbi | 7 | 12 | 8 |
| often | avverbi | 3 | 9 | 8 |
| new | aggettivi | 11 | 16 | 8 |
| make | verbi | 49 | 31 | 8 |
| week | nomi | 3 | 10 | 8 |
| time | nomi | 10 | 29 | 8 |
| think | verbi | 13 | 11 | 7 |
| thing | nomi | 12 | 13 | 7 |
| support | nomi | 11 | 12 | 7 |

## Campione annotato degli errori della v2 (parte qualitativa)

60 errori della v2 estratti a caso per strada (D-027), letti uno per uno: le schede sono in
`docs/ERROR_CARDS.md`, la categoria e la motivazione di ogni errore in
`docs/error_annotations.csv`. Una sola categoria principale per errore:

- **Grana fine**: anche la risposta si regge: un annotatore potrebbe esitare fra i due sensi;
- **Gold discutibile**: la risposta è giusta almeno quanto il gold;
- **Contesto insufficiente**: per decidere serve il resto del documento, che il modello non vede;
- **Tool fuorviante**: un tool ha spinto verso un senso chiaramente peggiore del gold;
- **Senso frequente**: il contesto indica il gold, ma viene scelto il senso più frequente;
- **Errore del dataset**: il gold è palesemente sbagliato;
- **Errore del modello**: contesto sufficiente e nessun tool responsabile, ma la scelta è sbagliata.

Gli strati sono campionati con frazioni diverse: 20 errori su 313 (accettate), 30 errori su 710 (ciclo ReAct), 10 errori su 83 (ripiego).
La stima su tutti gli errori pesa ogni strato con la sua quota di errori: per la categoria c,
somma sugli strati s di (errori in s / errori totali) × (quota di c nel campione di s).
Con 60 errori la stima è grossolana: serve a vedere l'ordine di grandezza.

| Categoria | Accettate | Ciclo ReAct | Ripiego | Campione | Stima su tutti gli errori (%) |
|---|---|---|---|---|---|
| Grana fine | 13 | 14 | 3 | 30 | 50,6 |
| Gold discutibile | 3 | 9 | 5 | 17 | 27,3 |
| Contesto insufficiente | 1 | 2 | 1 | 4 | 6,4 |
| Tool fuorviante | 0 | 4 | 0 | 4 | 8,6 |
| Senso frequente | 3 | 0 | 0 | 3 | 4,2 |
| Errore del dataset | 0 | 1 | 0 | 1 | 2,1 |
| Errore del modello | 0 | 0 | 1 | 1 | 0,8 |
| **Totale** | 20 | 30 | 10 | 60 | 100,0 |

## Run usati

| Sistema | Cartella in `results/` | Commit del run |
|---|---|---|
| MFS su SemCor | `2026-11-04_133056_mfs-semcor_ALL` | `317d42e` |
| Lesk esteso + embeddings | `2026-11-04_133056_leskext-emb_ALL` | `317d42e` |
| Prompt diretto, ragionamento spento | `2026-11-04_132323_llm-direct-minimal_ALL` | `317d42e` |
| Prompt diretto, ragionamento acceso | `2026-11-04_132329_llm-direct-high_ALL` | `317d42e` |
| Agente v1, ragionamento acceso | `2026-11-04_132531_agent-v1-deep-high_ALL` | `317d42e` |
| Agente v2 ReAct, ragionamento acceso | `2026-11-04_132928_agent-v2-react-high_ALL` | `317d42e` |
