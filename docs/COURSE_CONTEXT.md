# Contesto dal corso (prof. Fabio Tamburini, NLP — UniBo)

Sintesi degli argomenti delle slide rilevanti per questo progetto. Serve per collegare ogni scelta implementativa a ciò che è stato visto a lezione.

## Lexical Semantics e WordNet
- WordNet organizza nomi, verbi, aggettivi e avverbi in **synset**: un significato è definito come l'insieme dei suoi sinonimi (es. {board, plank} vs {board, committee}).
- **Lexical matrix** (virtuale): lessemi × significati → sinonimia e polisemia.
- Relazioni tra lessemi: sinonimia (dentro il synset), antonimia.
- Relazioni tra synset: **iperonimia/iponimia** (IS-A, es. cat → mammal), **meronimia/olonimia** (HAS-A, es. wheel/bike), per i verbi **troponimia** (walk → stroll) ed **entailment** (snore → sleep).

## Word-Sense Disambiguation (slide WSD)
- Problemi facili (*bank*: istituto vs argine) e difficili (*title*: titolo di libro, di proprietà, di persona).
- **Naive Bayes supervisionato**:
  - ŝ = argmax_{s∈S} P(s | f) = argmax P(f | s) P(s) / P(f)
  - assunzione naive: P(f | s) ≈ ∏_j P(f_j | s)
  - stime da corpus annotato: P(s_i) = count(s_i, w_j) / count(w_j); P(f_j | s) = count(f_j, s) / count(s).
- **Simplified Lesk**: per ogni senso, firma = parole di gloss + esempi; overlap con il contesto (ignorando stopword); si sceglie il senso con overlap massimo, default = senso più frequente. Esempio di slide: *bank*, il senso finanziario vince con 2 overlap (*deposits*, *mortgage*) contro 0.
  - *Corpus Lesk*: pesa ogni parola sovrapposta con −log P(w) e include dati di training annotati nella firma.
- **Soluzione DNN** (Bevilacqua & Navigli 2020, EWISER): BERT congelato + feed-forward; "structured logits" che sfruttano il grafo di WordNet: q_s = z_s + Σ_{s'} w(s', s) · z_{s'}.

## Distributional semantics ed embeddings
- Ipotesi distribuzionale (Harris, Firth: "You shall know a word by the company it keeps").
- Matrici di co-occorrenza, similarità coseno: sim(x, y) = x·y / (|x||y|); LSA con SVD.
- word2vec (CBOW, Skip-Gram), analogie.
- Limite degli embedding statici sulla polisemia → **embedding contestuali** (BERT: Masked LM + NSP, fine-tuning).
- **Sentence embeddings**: Paragraph Vector, autoencoder, **Sentence-BERT** (similarità coseno tra frasi) → base per il tool di similarità contesto ↔ gloss.

## Downstream tasks con i transformer
- Feature extraction (encoder congelato + classificatore) vs fine-tuning completo.
- Benchmark condivisi e confronto con lo stato dell'arte; il docente riporta media ± deviazione standard su più run e test di significatività.

## Pre-trained LM e prompting
- Paradigmi: fully supervised → pre-train/fine-tune → **pre-train, prompt, predict**.
- Prompt con descrizione del task, esempi (few-shot) e input corrente.
- Esempio delle slide: **WSD risolta con un PTLM e few-shot** (definizione del significato di una parola in contesto).

## Frame Semantics (collegamento possibile)
- Frame identification come forma di WSD con i frame come sensi; il modello del docente (Electra-AGE_FE) usa definizioni dei frame codificate con Sentence-BERT e la struttura a grafo di FrameNet. Analogia utile per motivare l'uso di gloss + grafo di WordNet nei tool.

## Corpora e probabilità
- Corpora come campioni rappresentativi; annotazione; legge di Zipf e **sparse data problem**.
- Probabilità condizionata, Bayes, stima da frequenze relative, smoothing quando f = 0 (rilevante per Naive Bayes).
