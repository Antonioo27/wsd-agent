# Project Brief — Agente LangGraph per WSD su WordNet

> Documento di specifica. Le parti marcate **[DA DECIDERE]** sono scelte aperte da discutere con Antonio prima di implementarle. Le parti marcate **[DA VERIFICARE]** sono informazioni da controllare sui file/paper reali.

## 1. Obiettivo

Costruire un **agente basato su LLM, orchestrato con LangGraph**, che svolga la **Word-Sense Disambiguation all-words a grana fine** sull'inventario di sensi di **WordNet 3.0**.

L'idea centrale: invece di chiedere all'LLM il senso con un solo prompt diretto, l'agente dispone di **tool specialistici** che lo ancorano alla risorsa lessicale, così che la decisione sia **vincolata ai synset candidati** e **motivata** da evidenze esplicite (sovrapposizioni lessicali, similarità semantica).

Domanda di ricerca del progetto:
> Un agente LLM che usa tool lessicali/algoritmici ottiene una disambiguazione migliore (F1) di (a) le baseline classiche viste a lezione e (b) lo stesso LLM interrogato con un prompt diretto? Quanto contribuisce ogni tool?

## 2. Il task

**Input**: una frase in cui alcune parole (le *istanze*) sono marcate con lemma e PoS.
**Output**: per ogni istanza, una **sense key** di WordNet 3.0 (es. `bank%1:14:00::`).

Esempio (dalle slide del corso, algoritmo di Lesk):
> "The **bank** can guarantee deposits will eventually cover future tuition costs because it invests in adjustable-rate mortgage securities."

Candidati per *bank* (noun): `bank.n.01` (sloping land…), `depository_financial_institution.n.01` (a financial institution…), … → il senso corretto è quello finanziario.

Nota: in WordNet un **synset** è un insieme di sinonimi; la **sense key** identifica la coppia (lemma, synset). Il gold standard del framework usa le sense key, quindi serve un mapping affidabile synset ↔ sense key per il lemma dell'istanza (in NLTK: `lemma.key()`).

## 3. Dati: WSD Unified Evaluation Framework

Fonte: http://lcl.uniroma1.it/wsdeval/ — paper: Raganato, Camacho-Collados, Navigli, *Word Sense Disambiguation: A Unified Evaluation Framework and Empirical Comparison*, EACL 2017.
Download completo: `http://lcl.uniroma1.it/wsdeval/data/WSD_Evaluation_Framework.zip` (~165 MB).

Contenuto (**verificato sui file scaricati il 2026-10-13**: i dettagli sono in `docs/DATA_NOTES.md`):
- **Evaluation datasets** (tutti mappati su WordNet 3.0): Senseval-2, Senseval-3, SemEval-2007, SemEval-2013, SemEval-2015, e la loro concatenazione **ALL**.
- **Training corpora**: SemCor e SemCor+OMSTI.
- Formato: per ogni dataset un file `.data.xml` (testo tokenizzato, con elementi `<wf>` per le parole e `<instance>` per le parole da disambiguare, con attributi `lemma` e `pos`) e un file `.gold.key.txt` (righe `id_istanza sense_key [sense_key …]`; un'istanza può avere più sense key corrette).
- **Scorer ufficiale**: `Scorer.java` (calcola Precision, Recall, F1).
- Dimensioni (verificate): SemEval-2007 = 455 istanze, ALL = 7.253 istanze.

Convenzione standard in letteratura: **SemEval-2007 come development set** (per tarare prompt e iperparametri), gli altri come test, più ALL. Tutta la messa a punto del prompt va fatta solo sul dev set, per non "barare" sui test.

Vincolo del professore: **non usare XL-WSD**.

## 4. Architettura proposta (bozza, da discutere)

### 4.1 Tool dell'agente

1. **Estrattore lessicale WordNet** — dato (lemma, PoS) restituisce i synset candidati con: sense key, gloss, esempi d'uso, sinonimi, iperonimi (ed eventualmente altre relazioni). Restringe lo spazio di scelta: l'agente può rispondere solo con uno di questi.
2. **Tool Lesk** — calcola l'overlap tra contesto e firma di ciascun senso:
   - *Simplified Lesk* (come nelle slide: gloss + esempi vs parole della frase, senza stopword);
   - varianti: *Extended/Adapted Lesk* (firma arricchita con gloss di synset correlati — iperonimi, iponimi…), eventualmente pesata con IDF (*Corpus Lesk*: peso −log P(w)).
3. **Tool di similarità semantica** — similarità coseno tra l'embedding del contesto e l'embedding di gloss/esempi di ogni senso (es. Sentence-BERT, visto a lezione). Utile quando l'overlap lessicale è nullo.

Possibili tool aggiuntivi **[DA DECIDERE]**: contesto allargato (frasi vicine nel documento), frequenza del senso (rango WordNet / conteggi SemCor).

### 4.2 Struttura del grafo LangGraph [DA DECIDERE]

Opzioni da confrontare:
- **A. Agente ReAct "libero"**: l'LLM decide quali tool chiamare e quando fermarsi. Più "agentico", meno prevedibile, più costoso.
- **B. Grafo deterministico (pipeline)**: nodi fissi `candidati → Lesk → similarità → decisione LLM → validazione`. Prevedibile ed economico, ma l'LLM non sceglie.
- **C. Ibrido con routing**: nodo che decide se il caso è "facile" (es. un solo candidato, oppure Lesk/similarità con margine netto) → risposta diretta; altrimenti → LLM con tool. Interessante anche come esperimento costo/qualità.

In tutti i casi serve:
- **nodo di validazione**: la risposta deve essere una sense key tra i candidati; altrimenti retry o fallback;
- **fallback**: senso più frequente (MFS) se l'agente fallisce o non risponde;
- **output strutturato** (sense key + motivazione breve) per l'analisi degli errori.

Granularità delle chiamate **[DA DECIDERE]**: un'istanza alla volta vs tutte le istanze di una frase in un'unica chiamata (meno costoso, ma prompt più complesso).

### 4.3 Modello LLM [DA DECIDERE]

- API commerciale (qualità alta, costo per token, da stimare su ALL);
- modello open locale (es. via Ollama: costo zero, più riproducibile, serve GPU/CPU adeguata).
Prima di qualsiasi run su ALL va fatta una **stima di token e costo** su un campione.

## 5. Baseline e confronti

Baseline da implementare (collegate al corso):
1. **MFS / WordNet first sense** — attenzione: "primo senso WordNet" e "MFS calcolato su SemCor" non sono esattamente la stessa cosa; chiarire quale si usa.
2. **Simplified Lesk** (slide del corso).
3. **Extended Lesk** e/o Lesk + embeddings.
4. **Naive Bayes supervisionato** addestrato su SemCor (slide del corso): ŝ = argmax_s P(s) ∏_j P(f_j | s).
5. **LLM con prompt diretto** (stesso modello dell'agente, con la lista dei candidati ma senza tool) → isola il contributo dei tool.
6. **Agente completo**, più **ablation** (agente senza Lesk, senza similarità, …).

Confronto con la letteratura: risultati riportati nel paper del framework (knowledge-based e supervisionati) e in lavori successivi (es. EWISER, Bevilacqua & Navigli 2020, citato nelle slide). **[DA VERIFICARE]**: i numeri vanno presi dalle tabelle dei paper, non a memoria.

## 6. Metriche e analisi

- **Precision, Recall, F1** con lo scorer ufficiale, per dataset e su ALL.
- Breakdown per **PoS** (noun, verb, adj, adv) e per numero di candidati (polisemia).
- **Costo**: token, tempo, numero di chiamate ai tool per istanza.
- **Significatività** dei miglioramenti (es. McNemar o bootstrap tra sistemi sulle stesse istanze; il docente usa t-test nei suoi lavori).
- **Error analysis qualitativa**: esempi in cui l'agente sbaglia, con la sua motivazione e le evidenze dei tool.

## 7. Rischi e punti di attenzione

- **Contaminazione**: gli LLM potrebbero aver visto i dataset Senseval/SemEval in pre-training. Va discusso nel report.
- **Grana fine di WordNet**: anche gli annotatori umani concordano poco su alcuni sensi; il limite superiore pratico non è 100%.
- **Mapping sense key**: errori di mapping lemma/PoS → synset → sense key abbassano artificialmente lo score. Va testato presto.
- **Costi e tempi**: ~7.000 istanze × più chiamate per istanza. Cache obbligatoria, pilot sul dev set.
- **Variabilità**: anche a temperature 0 alcuni modelli non sono deterministici; documentare.

## 8. Deliverable

- Codice del sistema e delle baseline, riproducibile.
- Tabelle di risultati con scorer ufficiale.
- Report finale (relazione del progetto) con: motivazione, architettura, esperimenti, risultati, ablation, error analysis, limiti.
