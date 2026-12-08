# Hybrid ReAct Agent for All-Words Word Sense Disambiguation

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](pyproject.toml)
[![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-1f6feb.svg)](src/wsd_agent/agent.py)
[![WordNet 3.0](https://img.shields.io/badge/lexicon-WordNet%203.0-informational.svg)](src/wsd_agent/wordnet.py)
[![uv](https://img.shields.io/badge/package%20manager-uv-de5fe9.svg)](https://docs.astral.sh/uv/)

Experimental evaluation of a **hybrid LLM agent built with LangGraph** for English all-words **Word Sense Disambiguation (WSD)** on **WordNet 3.0**, compared against classical WSD baselines and direct-prompt baselines using an open-weight model (`gemma-4-26b-a4b-it`) on the unified [WSD Evaluation Framework](http://lcl.uniroma1.it/wsdeval/) (`ALL`, 7,253 instances).

Developed for the *Natural Language Processing* course (MSc in Computer Science, University of Bologna, A.Y. 2025/2026).

> **Full Report:** [`NLP_report.pdf`](NLP_report.pdf) (21 pages, Italian — source in [`report/main.tex`](report/main.tex))  
> **Qualitative Error Cards:** [`docs/ERROR_CARDS.md`](docs/ERROR_CARDS.md)

---

## Overview & Motivation

Recent LLMs already perform strongly on all-words WSD via zero-shot prompting, raising a practical empirical question:

> *Does wrapping an LLM in a LangGraph routing + ReAct loop with WordNet/SemCor lexical tools improve disambiguation accuracy over direct prompting, and at what token and latency cost?*

To answer this under controlled conditions (`gemma-4-26b-a4b-it`, `temperature=0`, `max_output_tokens=4096`), we build and evaluate a single end-to-end codebase covering:
1. **Classical baselines** (WordNet First Sense, SemCor MFS, Simplified Lesk, Extended Lesk with count/IDF weighting, Enhanced Lesk with distributional word vectors, and supervised Naive Bayes trained on SemCor).
2. **Direct-prompt LLM baselines** with thinking disabled (`MINIMAL`) and enabled (`HIGH`), plus no-tool fallback/routing controls.
3. **Hybrid LangGraph agents** (`v1` single evidence-gathering step; `v2` ReAct loop up to 4 tool calls with a deterministic fallback), paired with tool-ablation, paired McNemar significance tests, and WordNet-distance error analysis.

---

## Hybrid Agent Architecture

Both agent variants share the first three stages and diverge only when deeper disambiguation is needed:

```
Instance (sentence, lemma, PoS)
   │
   ▼
[ prepare ] ──(1 candidate sense)──────────────────────────▶ Monosemous answer (no LLM)
   │ (>1 senses)
   ▼
[ fast_answer ]  (direct prompt, thinking = MINIMAL)
   │
   ▼
[ router ] ──(fast_answer == SemCor MFS == Lesk+emb)──────▶ [ accept ]
   │ (disagreement)
   ▼
[ agent ]  (thinking = HIGH)
   ├─ v1: single call with pre-computed clues
   └─ v2: ReAct loop (≤ 4 tool calls) ─▶ [ validate ] ─(valid)──▶ Final sense
                                              │
                                       (cut / invalid)
                                              ▼
                                        [ no_evidence ] ─▶ fast_answer / Lesk+emb / MFS
```

### Agent Tools ([`src/wsd_agent/tools.py`](src/wsd_agent/tools.py))

| Tool | Source | Output provided to the model |
| :--- | :--- | :--- |
| `sense_frequency` | SemCor | Annotated occurrences of each candidate sense in SemCor |
| `lesk_overlap` | WordNet 3.0 | Extended Lesk content-word overlap score per candidate |
| `lesk_emb_scores` | WordNet + Basile vectors | Combined cosine similarity + SemCor prior score (`α = 0.5`) |
| `semcor_examples` | SemCor | Up to 2 annotated corpus sentences for a specific sense |
| `related_senses` | WordNet 3.0 | Hypernyms, hyponyms, and synset domain labels for a sense |

---

## Main Results (`ALL` — 7,253 instances)

Scores are micro-F1 (`P = R = F1` when coverage is 100%) on the concatenated WSD Evaluation Framework (`1,316` monosemous, `5,937` polysemous instances). LLM systems use `gemma-4-26b-a4b-it` (`temperature=0`, `max_output_tokens=4096`).

### Classical Baselines

| System | P | R | F1 | Reference / Implementation |
| :--- | :---: | :---: | :---: | :--- |
| WordNet First Sense (WFS) | 65.2 | 65.2 | **65.2** | [`src/wsd_agent/baselines.py`](src/wsd_agent/baselines.py) |
| SemCor Most Frequent Sense (MFS) | 64.8 | 64.8 | **64.8** | [`src/wsd_agent/baselines.py`](src/wsd_agent/baselines.py) |
| Simplified Lesk | 62.2 | 62.2 | **62.2** | [`src/wsd_agent/lesk.py`](src/wsd_agent/lesk.py) |
| Extended Lesk (count) | 48.6 | 48.6 | **48.6** | [`src/wsd_agent/lesk.py`](src/wsd_agent/lesk.py) |
| Extended Lesk (IDF) | 47.1 | 47.1 | **47.1** | [`src/wsd_agent/lesk.py`](src/wsd_agent/lesk.py) |
| Naive Bayes (SemCor, Laplace) | 65.7 | 65.7 | **65.7** | [`src/wsd_agent/naive_bayes.py`](src/wsd_agent/naive_bayes.py) |
| Extended Lesk + embeddings | 67.8 | 67.8 | **67.8** | [`src/wsd_agent/lesk_emb.py`](src/wsd_agent/lesk_emb.py) |
| *IMS-s+emb (paper reference)* | — | — | *69.6* | Raganato et al. (2017) |

### Direct LLM vs. Hybrid Agents

| System | P | R | F1 | Correct | Unanswered (Token Cuts) | Tokens (Input + Think) | Requests |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Direct prompt (`MINIMAL`) | 82.5 | 82.2 | **82.3** | 5,959 | 26 (0 cuts) | 1.64M (1.64M + 0.00M) | 5,937 |
| Direct prompt (`HIGH`) | 87.2 | 81.0 | **84.0** | 5,875 | 514 (514 cuts) | 7.90M (1.64M + 6.26M) | 5,937 |
| No-tool fallback (`HIGH → MINIMAL`) | 84.0 | 84.0 | **84.0** | 6,092 | 0 | ~8.10M | — |
| No-tool control (`Router + Direct HIGH`) | 84.2 | 84.1 | **84.2** | 6,100 | 9 | 6.43M | — |
| Hybrid Agent `v1` (single-call clues) | 84.4 | 84.3 | **84.3** | 6,111 | 10 (574 cuts) | 10.03M (4.84M + 5.19M) | 8,921 |
| **Hybrid Agent `v2` (ReAct, max 4 calls)** | 84.7 | 84.7 | **84.7** | **6,143** | **4** (212 cuts) | 27.40M (21.63M + 5.77M) | 19,891 |

### Key Takeaways

- **Consensus routing works as a fast filter:** On the `2,953` polysemous instances where `fast_answer`, SemCor MFS, and `Lesk+emb` agree, accuracy is `89.4%` with no further calls. The remaining `2,984` disagreements concentrate the hard cases (`F1 73.3` for `v2` vs. `71.9` for direct `HIGH`).
- **ReAct + fallback eliminates output truncation:** Under direct `HIGH` prompting, `514` instances run out of output budget (`159` on consensus-easy instances and `355` inside the routed subset). In `v2`, splitting reasoning across tool turns plus deterministic `no_evidence` fallback reduces non-concluded deepening outcomes from `563` fallbacks + `10` unanswered (`v1`) to `150` fallbacks + `4` unanswered (`v2`).
- **Small accuracy gain at substantial cost:** `v2` gains `+51` net correct answers over `HIGH → MINIMAL` (McNemar `p = 0.011`, Bonferroni `×3 = 0.032`) and `+43` over `Router + Direct HIGH` (`p = 0.013`, `×3 = 0.039`; vs. `v1`: `+32`, `p = 0.063`, n.s.), while spending `27.40M` tokens (`~4.3×` more than `Router + Direct HIGH`) and `~30h` across the four individual test splits under free-tier rate limits.
- **Error pattern:** Verbs remain the hardest PoS (`F1 77.9` for `v2` vs. `86.8` on nouns and `87.9` on adverbs). Accepted consensus errors (`313 / 2,953`, `10.6%`) almost always pick sense 1 (`99.4%`). Across noun and verb errors (`929` instances), `v2` chooses a WordNet sibling twice as often as random (`7.6%` vs. `3.6%`) and crosses WordNet supersenses less often (`57.4%` vs. `67.8%`).

---

## Setup & Data

### 1. Environment

Requires **Python 3.12** (`>=3.12,<3.13`) and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone <repo-url>
cd wsd-agent
uv sync
```

For LLM experiments, create a local `.env` from the template and add a free-tier Google AI Studio API key (`GOOGLE_API_KEY`):

```bash
cp .env.example .env
```

### 2. Datasets, WordNet & Vectors

External corpora and pretrained word vectors are not tracked in git. See [`docs/DATA_NOTES.md`](docs/DATA_NOTES.md) for full provenance, SHA-256 checksums, and troubleshooting. In summary, you need:

1. **WSD Evaluation Framework + SemCor** extracted into `data/WSD_Evaluation_Framework/`.
2. **NLTK `wordnet` and `stopwords`** downloaded into `data/nltk_data/`.
3. **Basile et al. (2014) distributional vectors** (`termvectors_en.bin`, used by `Lesk+emb`) in `data/basile_dsm/`.

---

## Reproducing Experiments & Analyses

All commands run inside the managed `uv` environment; LLM scripts load `.env` via `--env-file .env`. Predictions and per-run metadata are saved under `results/` (gitignored).

### Dataset statistics & classical baselines

```bash
uv run python scripts/dataset_stats.py
uv run python scripts/run_baselines.py
```

### Direct LLM baselines

```bash
uv run --env-file .env python scripts/run_llm_direct.py --dataset ALL --thinking MINIMAL --workers 5
uv run --env-file .env python scripts/run_llm_direct.py --dataset ALL --thinking HIGH --workers 5
```

*(Append `--limit N` for dry runs without writing to `results/`.)*

### Hybrid LangGraph agents (`v1` and `v2`)

```bash
# Hybrid agent v1 (single-call evidence prompt)
uv run --env-file .env python scripts/run_agent.py --version 1 --deep-thinking HIGH --dataset ALL --workers 5

# Hybrid agent v2 (ReAct loop, max 4 tool calls)
uv run --env-file .env python scripts/run_agent.py --version 2 --deep-thinking HIGH --dataset ALL --workers 5

# Tool ablation example (leave-one-out on senseval2)
uv run --env-file .env python scripts/run_agent.py --version 2 --deep-thinking HIGH --dataset senseval2 --without-tool sense_frequency
```

### Breakdown, significance tests & error analysis

These scripts aggregate existing runs saved under `results/` without making new API calls:

```bash
uv run python scripts/breakdown.py --output results/breakdown.md
uv run python scripts/significance.py --output results/significance.md
uv run python scripts/error_analysis.py --output results/errors.md
uv run python scripts/error_sample.py
```

### Tests

```bash
uv run pytest
```

### Compiling the LaTeX Report

The report source lives in [`report/main.tex`](report/main.tex) and chapters [`report/capitoli/`](report/capitoli/). Compile with a TeX Live installation containing `pgfplots`, `tikz`, `babel` (Italian + English), and `upquote`:

```bash
cd report && pdflatex -interaction=nonstopmode main.tex
```

Run three passes for table-of-contents and cross-references.

---

## Repository Structure

```text
wsd-agent/
├── NLP_report.pdf              # Final compiled report (Italian, 21 pp.)
├── README.md
├── pyproject.toml              # Project metadata & locked dependency versions
├── uv.lock
├── .env.example                # API key template (GOOGLE_API_KEY)
├── docs/
│   ├── DATA_NOTES.md           # Corpus URLs, checksums, and local setup notes
│   └── ERROR_CARDS.md          # Stratified qualitative error cards (v2 on ALL)
├── report/
│   ├── main.tex                # LaTeX entrypoint (TikZ + pgfplots)
│   └── capitoli/               # Chapters 01–09
├── scripts/
│   ├── dataset_stats.py        # Corpus & SemCor statistics
│   ├── run_baselines.py        # Classical WSD baselines
│   ├── run_llm_direct.py       # Direct-prompt LLM runner
│   ├── run_agent.py            # Hybrid LangGraph agent runner (v1 / v2 / ablation)
│   ├── breakdown.py            # Subset F1, router stats, token & request accounting
│   ├── significance.py         # Paired exact McNemar + Bonferroni tests
│   ├── error_analysis.py       # WordNet shortest-path distance & PoS breakdown
│   └── error_sample.py         # Stratified qualitative error card generator
├── src/wsd_agent/
│   ├── corpus.py, gold.py, wordnet.py, stats.py, predictions.py
│   ├── baselines.py, lesk.py, lesk_emb.py, naive_bayes.py
│   ├── llm.py, direct_prompt.py, chat.py
│   ├── tools.py, agent.py
│   └── breakdown.py, costs.py, significance.py, errors.py
└── tests/                      # 20 unit & integration test modules
```

---

## References

- **Raganato, A., Camacho-Collados, J., & Navigli, R. (2017).** *Word Sense Disambiguation: A Unified Evaluation Framework and Empirical Comparison.* EACL 2017.
- **Yao, S., et al. (2023).** *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023.
- **Basile, P., Caputo, A., & Semeraro, G. (2014).** *An Enhanced Lesk Word Sense Disambiguation Algorithm through a Distributional Semantic Model.* COLING 2014.
- **Banerjee, S., & Pedersen, T. (2003).** *Extended Gloss Overlap as a Measure of Semantic Relatedness.* IJCAI 2003.
- **Zhong, Z., & Ng, H. T. (2010).** *It Makes Sense: A Wide-Coverage Word Sense Disambiguation System for Free Text.* ACL 2010.
- **Lesk, M. (1986).** *Automatic Sense Disambiguation Using Machine Readable Dictionaries: How to Tell a Pine Cone from an Ice Cream Cone.* SIGDOC 1986.
