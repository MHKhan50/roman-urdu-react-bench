# Roman Urdu ReAct benchmark

[![Preprint](https://img.shields.io/badge/preprint-10.5281%2Fzenodo.24045043-blue)](https://doi.org/10.5281/zenodo.24045043)
[![Software](https://img.shields.io/badge/software-10.5281%2Fzenodo.24044983-blue)](https://doi.org/10.5281/zenodo.24044983)
[![tests](https://github.com/MHKhan50/roman-urdu-react-bench/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/roman-urdu-react-bench/actions/workflows/tests.yml)

Code, items and results for the paper *Roman Urdu Input Costs Small Local ReAct Agents up to 35 Accuracy Points: A Paired Benchmark on Clinic Questions* (preprint: [doi:10.5281/zenodo.24045043](https://doi.org/10.5281/zenodo.24045043); LaTeX source in [`paper/`](paper/)).

It follows a 12-question pilot ([`react-roman-urdu`](https://github.com/MHKhan50/agentic-ai-research-log/tree/main/react-roman-urdu)), where changing only the
names moved a small local ReAct agent's Roman Urdu accuracy from 83% to 58% and the errors came from words such as
"saal baad" (in N years) and "mila kar" (combined). This benchmark repeats the question at a size that supports
confidence intervals.

## Research questions
1. Do small local models answer clinic questions less accurately in Roman Urdu than in English, with ReAct and
   with the whole database in the prompt?
2. Which question types (time words, combining, differences, two-hop lookups) cause the gap?
3. How much do surface changes move accuracy: other names with the same numbers, and chat spelling
   ("kitnay", "baki", "ziada") instead of common spelling?
4. Do two cheap fixes help: a Roman Urdu worked example in the prompt, or translating the question into English
   first?

## Design
| Part | Choice |
|---|---|
| Data | A fictional physiotherapy clinic: 6 patients, 3 therapists (`bench_items.py`). Two name sets share every number. No real person. |
| Items | 12 question types x 4 instances x 2 name sets = 96 items. Gold answers are computed from the records. |
| Forms | English, Roman Urdu (common spelling), Roman Urdu (chat spelling): 288 questions. |
| Methods | Direct (database in the prompt, one call); ReAct with an English example; on Roman Urdu also ReAct with a Roman Urdu example, and translate-then-ReAct. |
| Tools | `lookup_patient`, `lookup_therapist`, `calculate` (arithmetic only, no `eval`). The code runs every tool and writes the real observation. |
| Models | `qwen2.5:3b`, `llama3.2:3b`, `qwen2.5:7b`, `llama3.1:8b` through Ollama, temperature 0, seed 42. 960 calls per model. |
| Scoring | Lenient: any number in the answer matches (tolerance 0.01, or 1 point for percentages); strict: the last number must match; number words up to 20 in English and Urdu; keyword groups for therapist, specialty and days (English and Urdu day names); for "who did more", the right name must come first. |
| Diagnostics | Wrong operator (for example a minus for "saal baad"), fewer lookups than the question needs, format errors, step-limit hits, latency. |
| Statistics | Wilson 95% intervals for accuracy; paired differences on the same items with a bootstrap over items (2,000 resamples). |

| Question type | Key Roman Urdu words |
|---|---|
| T01 sessions left | baqi |
| T02 pain drop | kam hua |
| T03 age in N years | saal baad |
| T04 age N years ago | saal pehle |
| T05 combined experience | mila kar |
| T06 experience difference | zyada, kam |
| T07 total sessions of a therapist's patients (two hops) | kul |
| T08 therapist and specialty | kaun, kya |
| T09 therapist's clinic days | kin dinon |
| T10 percentage completed | kitna percent |
| T11 sessions left after two more | agar ... baqi |
| T12 which patient did more | kis ne zyada |

## Run (MacBook, Ollama open)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q                      # offline tests, no model needed
caffeinate -i python run.py              # about 5 to 6 hours for the four models
python analysis.py                       # tables and figures, no model needed
```
`run.py` can be stopped and started again; finished calls are skipped. When it finishes it commits and pushes
`results/runs.jsonl`. `python run.py --models qwen2.5:3b --limit 4 --no-push` is a two-minute check.

## Outputs
- `results/runs.jsonl`: every call with the question, answer, scores, tool calls, translation and full transcript.
- `results/tables.md`, `results/results.json`: accuracy with intervals, paired differences, error types.
- `results/fig_accuracy.png`, `results/fig_template_gap.png`, `results/fig_methods_roman_urdu.png`, `results/fig_error_types.png`.

## Results
Full run on 5-6 Nov 2026: 3,838 calls over four models. All tables are in
[`results/tables.md`](results/tables.md) and the numbers in [`results/results.json`](results/results.json).
The paper's LaTeX source is in [`paper/`](paper/).

ReAct with the English example, Roman Urdu (common spelling) against English on the same items
(percentage points, bootstrap 95% CI over items):

| Model | English | Roman Urdu | Difference | 95% CI |
|---|---|---|---|---|
| qwen2.5:3b | 91.7% | 57.9% | -34.7 | [-44.2, -25.3] |
| llama3.2:3b | 78.1% | 46.9% | -31.2 | [-41.7, -19.8] |
| llama3.1:8b | 87.5% | 65.6% | -21.9 | [-32.3, -11.5] |
| qwen2.5:7b | 87.5% | 88.5% | +1.0 | [-6.2, +7.3] |

- Three of the four models lost 22 to 35 points in Roman Urdu with ReAct; qwen2.5:7b showed no gap.
- With the database in the prompt (direct), the two Llama models showed no Roman Urdu gap
  (llama3.1:8b +5.2 [-7.3, +16.7], llama3.2:3b +1.0 [-9.4, +11.5]); qwen2.5:3b lost 24.0 points [-35.4, -13.5].
- Chat spelling hurt qwen2.5:3b most: -22.1 points [-31.6, -13.7] against common spelling.
- In the ReAct runs, Roman Urdu brought more wrong arithmetic operators (llama3.2:3b 0% to 12.5%) and more
  skipped lookups (qwen2.5:3b 4.2% to 8.4%).
- Fixes helped llama3.2:3b: translate-then-ReAct +20.8 [+9.4, +31.2], Roman Urdu example +16.7 [+5.2, +29.2].
  For llama3.1:8b the gains were smaller (+10.4 and +11.6) with intervals reaching zero; for qwen2.5:3b neither helped.
- Swapping names with the same numbers gave no clear effect; every interval includes zero.

![Accuracy by model, method and form](results/fig_accuracy.png)
![Roman Urdu gap by question type](results/fig_template_gap.png)

![Four methods on Roman Urdu questions against English ReAct](results/fig_methods_roman_urdu.png)

*Roman Urdu (common spelling), 96 items per bar; the dashed line is the same model with English questions and
ReAct. For llama3.2:3b and llama3.1:8b a Roman Urdu example or translating first recovers much of the gap; for
qwen2.5:3b no method gets close to its English score; qwen2.5:7b has no gap to close.*

![Wrong operators and skipped lookups by question form](results/fig_error_types.png)

*ReAct with the English example. With English questions no model used a wrong operator, and only qwen2.5:3b skipped
lookups (4.2%). Both errors appear with Roman Urdu: llama3.2:3b used the wrong operator in 12.5% of common-spelling
questions. `python plot_extra.py`.*

My notes on the run are in [`NOTES.md`](NOTES.md).

## Clinician review

A physiotherapist checked the 48 items of name set A after the runs: all expected answers correct and all Roman Urdu forms equal in meaning to the English; 16 items (the age and experience templates T03 to T06) judged not realistic for a clinic; 7 Roman Urdu items with a gender-agreement error (*honge*, *aate hain* for women). Details and the filled sheet: [`clinician-review/`](clinician-review/).

## Limitations
- One fictional domain and 12 question types written by one person; real users spell Roman Urdu in more ways.
- Small open models only, run locally with default quantisation; temperature 0 gives one answer per question.
- Lenient scoring can credit an answer that mentions the right number among others; the strict score is reported
  next to it.
- The tools and system prompt are in English in every condition.

## Datasets, models and demos

- Dataset (Kaggle): <https://www.kaggle.com/datasets/muzammalhussain11/roman-urdu-react-agent-clinic-qa-trajectories>
- Dataset (Hugging Face): <https://huggingface.co/datasets/MHkhan50/roman-urdu-react-clinic-qa>

## Citation
```bibtex
@misc{hussain2026romanurdu,
  author    = {Hussain, Muzammal},
  title     = {Roman Urdu Input Costs Small Local {ReAct} Agents up to 35 Accuracy Points: A Paired Benchmark on Clinic Questions},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24045043},
  note      = {Preprint}
}
```

Software (code, notebooks, results): [doi:10.5281/zenodo.24044983](https://doi.org/10.5281/zenodo.24044983).
Software: [doi:10.5281/zenodo.24044983](https://doi.org/10.5281/zenodo.24044983); see also [`CITATION.cff`](CITATION.cff). Author: Muzammal Hussain ([ORCID 0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)). Code: MIT licence.

## Data licence

Data: CC BY 4.0 ([`DATA_LICENSE.txt`](DATA_LICENSE.txt)); the same licence is used on the Kaggle dataset. Code: MIT.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
