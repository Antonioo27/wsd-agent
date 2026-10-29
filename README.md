# wsd-agent

Agente LLM, orchestrato con **LangGraph**, per la **Word-Sense Disambiguation** (WSD) all-words a grana fine su **WordNet 3.0**.

Progetto d'esame del corso di Natural Language Processing (prof. Fabio Tamburini), laurea magistrale in Informatica, Università di Bologna.

## Stato

Fasi 0, 1 e 2 della [roadmap](docs/ROADMAP.md) completate: dati verificati, candidati WordNet 3.0 identici a quelli ufficiali del framework, e sette baseline classiche (primo senso, MFS, Lesk nelle sue varianti, Lesk esteso + embeddings, Naive Bayes) valutate con lo scorer ufficiale: i risultati sono in [docs/RESULTS.md](docs/RESULTS.md). Prossima fase: l'agente LangGraph.

## Idea

Data una frase, il sistema deve assegnare a ogni parola da disambiguare la sense key di WordNet 3.0 corretta. Invece di interrogare l'LLM con un solo prompt, l'agente usa dei tool che lo ancorano a WordNet: l'elenco dei sensi candidati, l'algoritmo di Lesk e la similarità semantica fra contesto e definizioni.

La domanda a cui il progetto vuole rispondere: un agente con questi tool disambigua meglio delle baseline classiche (senso più frequente, Lesk, Naive Bayes) e dello stesso LLM interrogato con un prompt diretto?

La valutazione usa il [WSD Unified Evaluation Framework](http://lcl.uniroma1.it/wsdeval/) di Raganato, Camacho-Collados e Navigli (EACL 2017), con il suo scorer ufficiale.

## Requisiti

- [uv](https://docs.astral.sh/uv/) per l'ambiente Python
- Python 3.12
- Java (JDK), per compilare ed eseguire lo scorer ufficiale

## Installazione

```bash
git clone https://github.com/Antonioo27/wsd-agent.git
cd wsd-agent
uv sync            # crea .venv/ con le versioni fissate in uv.lock
uv run pytest      # i test sui dati veri vengono saltati finché data/ non è scaricata
```

## Struttura

| Percorso | Contenuto |
|---|---|
| `src/wsd_agent/` | Il pacchetto Python: dati (`corpus.py`, `gold.py`), candidati (`wordnet.py`), statistiche (`stats.py`), run e scorer (`predictions.py`), baseline (`baselines.py`, `lesk.py`, `lesk_emb.py`, `naive_bayes.py`), LLM (`llm.py`, `direct_prompt.py`), tool e grafo dell'agente (`tools.py`, `agent.py`) |
| `scripts/` | Comandi da lanciare a mano, es. `uv run python scripts/dataset_stats.py` |
| `tests/` | Test con pytest |
| `docs/` | Specifica, roadmap, registro delle decisioni, appunti |
| `pyproject.toml`, `uv.lock` | Dipendenze dirette e lockfile completo |

I dataset non sono nel repository: vanno scaricati dal sito del framework nella cartella `data/`, che è esclusa da git. Anche gli output dei run (`results/`), la cache delle risposte dell'LLM (`cache/`) e il file `.env` con le API key restano solo in locale; `.env.example` è il modello da copiare.

## Documentazione

- [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md): obiettivo, dati, architettura proposta, baseline, metriche, rischi
- [docs/ROADMAP.md](docs/ROADMAP.md): fasi del lavoro e stato di avanzamento
- [docs/DECISIONS.md](docs/DECISIONS.md): decisioni di design, con alternative scartate e motivazioni
- [docs/RESULTS.md](docs/RESULTS.md): risultati delle baseline, generati dallo script `scripts/run_baselines.py`
- [docs/DATA_NOTES.md](docs/DATA_NOTES.md): dati verificati sui file, comandi per riscaricarli
- [docs/COURSE_CONTEXT.md](docs/COURSE_CONTEXT.md): argomenti del corso collegati al progetto
- [docs/introduzione_wsd.pdf](docs/introduzione_wsd.pdf): introduzione alla WSD, a WordNet e ai dataset
