# RepairScope

**Token Costs and Test Outcomes in Iterative Class-Level Code Generation**  
[中文使用说明 (Chinese README)](README-CN.md)

Replication package for *Where do the tokens go? An empirical study of repair scope in iterative LLM class-level code generation* by Baokun Hu, Kehao Mao, Ruixing Lin, Dibin Zhou, Zhihua Li, Guanyu Lu and Zewen Li.

RepairScope is the name of this software and data package. It covers the paired repair policies, the separate Cascade comparison and the earlier adaptive workflow. The original repository identifier [method-first-class-repair](https://github.com/MKH99918/method-first-class-repair) is retained for traceability.

## Reproduce from archived data

From this directory, use Python 3.13 (tested with 3.13.5). With dependencies installed, the replication scripts require neither a model nor benchmark downloads. They do not execute generated code.

    python -m pip install -r requirements.txt
    python replicate.py all

The last command checks the archived records, exports CSV tables and generates vector figures in output/. No input table or original figure is overwritten. For Figure 1 PDF export, install Chrome or Chromium or set CHROME_PATH to its executable. Without a browser, the script still produces the SVG. The reference PDF is included. Use DejaVu Sans for SVG editing.

| Command | Purpose |
| --- | --- |
| python replicate.py integrity | Check the release against SHA256SUMS before editing |
| python replicate.py archive | Standard-library checks of the earlier and Cascade archives |
| python replicate.py verify | Recompute paired tests and six primary bootstrap intervals |
| python replicate.py tables | Write Tables 1–7 and two RQ2 breakdowns to output/tables |
| python replicate.py figures | Generate Figures 1–6 in output/figures |

All subcommands are offline analyses. The separate inference entry points in experiments/ are excluded from the default pipeline. The precomputed [tables](tables/) and [figures](figures/) allow inspection without Python.

## Repository layout

```text
.
├── replicate.py          # Offline replication entry point (integrity, archive, verify, tables, figures)
├── analysis/             # Statistical checks, table exports, and vector figure scripts (Figs. 1–6)
├── experiments/          # Controlled ClassEval-TDD and Cascade harnesses, prompts, data, and reports
├── figures/              # Precomputed vector figures (PDF/ and editable SVG/)
├── tables/               # Precomputed manuscript tables (T1–T7) and RQ2 partitions
├── EXPERIMENTS.md        # Experiment code map and optional live-inference instructions
├── CITATION.cff          # Software citation metadata
└── SHA256SUMS            # Release checksum manifest
```

## Paper map

| Manuscript item | Source and interpretation |
| --- | --- |
| Figure 1 | analysis/generate_framework_svg.py illustrates both workflows. RQ1–3 and RQ4 use different continuation rules. |
| Figure 2 and Table 1 | experiments/run_controlled_tdd.py freezes A, diagnoses failures and applies B, D, E or F. experiments/score_controlled_tdd.py handles private scoring. The diagram is in analysis/figures.py. |
| RQ1, Tables 2–3 | experiments/data/study1_audit.csv and experiments/reports/controlled_tdd_* contain task records and paired statistics. analysis/verify.py checks all pass counts, costs and exact tests, then recomputes the six primary intervals. Table 3 exports those verified contrasts. |
| RQ2, Figures 3–4 and Table 4 | analysis/tables.py and analysis/figures.py partition the same token difference by final outcome and initial failure scope. See tables/RQ2_disagreements.csv for the eleven discordant observations. |
| RQ3, Figure 5 and Table 2 | Compare the two planning procedures E and F against whole-class revision B. Include planning calls in expenditure. |
| RQ4, Figure 6 and Table 5 | experiments/data/cascaded_outcomes.csv, reports under experiments/reports/ and experiments/verify_cascaded.py. The heatmap uses the validated macro report's benchmark rows. |
| Table 6 | The ablation report and matched task outcomes supply the seven executed variants. The two-round estimate removes terminal diagram expenditure retrospectively. |
| Table 7 | experiments/data/outcomes.csv and experiments/reproduce.py. Follow original run IDs in experiments/data/manifest.json. The historical CSV numbers are not current table numbers. |

## Interpreting the records

* One hundred ClassEval-TDD classes per model yield 200 model–class pairs in the frozen-draft study. A is the draft, B whole-class revision, D method-first with fallback, E a text plan and F two diagrams. C is an optional diagnostic comparator outside the five reported policies. Private scoring is separate from the public feedback loop.
* The incremental repair saving is 39.35% locally and 37.46% on Cloud Qwen. Total savings are 61,375 and 45,724 tokens. Among initially public-failing drafts, private failures common to B and D account for 75.7% and 71.8% of net savings. Grouping the same drafts by one or two mapped methods gives 95.2% and 93.9%. Do not add shares across the partitions.
* The Cascade archive has 4,000 Direct/Cascade rows and 500 additional variant rows. Only Local 7B on ClassEval-TDD uses separate feedback and scoring tests in this comparison. The local Pro direct cost is an aggregate of 659,365 tokens. No per-task costs were imputed.
* The earlier archive has 4,600 rows across 30 configurations. Its own baselines and model identifiers are retained. Duplicate copies from the two paper bundles are counted once.
* The diagnostic table uses initial_failing_methods only on A_public=0 rows. Zero denotes an unmapped failure. Columns ending in code_length count output-limit events, not characters. Changed method ASTs compare the draft and retained implementation. A request for a full class need not change all its methods.
* [analysis/audit.py](analysis/audit.py) documents the original derivation from private JSON logs. Its optional use requires those original files. They embed third-party tests and are omitted. Rechecking source digests or reconstructing per-method dependency graphs is outside the frozen CSV audit.

## Implementation and provenance

See [experiment notes](EXPERIMENTS.md) and [dataset provenance](experiments/DATA.md). This package preserves the controlled and Cascade implementations from the IST snapshot. It adds the task audit, current figure code, table exports and offline launcher. The repair CLI defaults to B,D,E,F to match Table 1. Output paths are separated from archived reports. The earlier dashboard, manuscripts, raw test suites and model transcripts are not part of this package.

The original implementation credits StructGen as a starting point. Source code retains the supplied [MIT license](LICENSE). Third-party datasets are governed by their respective terms. See [CITATION.cff](CITATION.cff) for software attribution.
