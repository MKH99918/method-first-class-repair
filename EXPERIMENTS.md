# Experiment code and protocol boundaries

Use the root-level replicate.py for the paper results. The commands below are for inspecting the original implementations or preparing an independent run. New model calls can incur charges and may produce different outputs. No service credentials are included.

## Code map

| Operation | Implementation in experiments/ |
| --- | --- |
| Shared initial draft, normalization and retry | run_controlled_tdd.py, run_stage_draft |
| Public diagnosis and selection | cascaded_engine.py, parse_unittest_output, build_method_graph and select_target_method |
| Controlled repair requests and budget accounting | run_controlled_tdd.py, solve_from_draft and run_stage_repair |
| Local patch insertion and public acceptance | cascaded_engine.py, splice_method_into_class and is_progress |
| Private suite evaluation | score_controlled_tdd.py, score_group_file |
| Cascade only | cascaded_engine.py, solve_task_cascaded and _is_tractable_for_repair |
| Dataset adapters | run_classeval.py, run_classeval_tdd.py and run_classeval_pro.py |
| Additional workflow variants | run_cascaded_ablation.py, run_ablation.py and run_classeval_baselines.py |
| Model configuration and prompts | settings.ini, prompts/, generate_feedback.py and utils.py |

## Optional preparations

Work in a disposable, isolated environment for any fresh run. Candidate code is untrusted. A process timeout does not isolate the host. Keep credentials, host files and unrestricted networking out of reach of generated programs. Use an external restricted proxy for remote experiments. Do not distribute raw run directories.

From experiments/ install the separate inference client with the command below. Acquire benchmark inputs according to DATA.md only if running new inference. Paths are relative to experiments/. The test script uses synthetic values. The check command verifies availability of the upstream inputs.

    python -m pip install -r requirements.txt
    python test_isolation.py
    python experiment.py --check

The local endpoint uses Ollama on loopback. The cloud client reads VSYS_BASE_URL and VSYS_API_KEY from the runtime environment. Keep secrets outside source files. Use a clean run directory to avoid mixing cached runs.

## Controlled policies, RQ1–3

The example below names the historical cloud model. The --model option carries the endpoint model ID and --tag names the results. For the local model use --model qwen2.5-coder:7b --tag local --local during generation and --tag local for scoring. The diagnose step reads existing drafts. Repair uses the public suite. Score only after freezing all intended groups.

    python run_controlled_tdd.py --model qwen3.8-flash --tag qwen38 --stage draft
    python run_controlled_tdd.py --tag qwen38 --stage diagnose
    python run_controlled_tdd.py --model qwen3.8-flash --tag qwen38 --stage repair --groups B,D,E,F
    python score_controlled_tdd.py --tag qwen38

New results and reports go to runs/controlled_tdd/. The two-revision limit and 3,600-token pre-call threshold are controlled-study constants. Output caps are 520 for a local patch and 2,048 for a whole class. The threshold allows final-call overshoot. A length-limited draft permits one retry at 3,072 tokens.

## Workflow comparisons, RQ4

A Direct request uses no_sysml and a Cascade request uses cascaded. These start from the same specification and may produce different drafts. For example, to inspect options without running generation use the following commands.

    python run_classeval.py --help
    python run_classeval_tdd.py --help
    python run_classeval_pro.py --help
    python run_cascaded_ablation.py --help

The default Cascade profile is in settings.ini. The Tier-2 variants require their own historical configuration. Selecting a variant flag alone does not switch the budget profile. The archived configuration comments list a diagram limit of 220, escalation reserve of 1,600 and maximum escalated budget of 2,600. No two-round experiment is needed for the retrospective row.

Running python experiment.py without arguments lists only the 30 earlier manifest configurations. It does not enumerate the controlled or Cascade runs. An earlier run ID alone prints its command. Only explicit --execute starts that launcher. Do not compare earlier and current baselines as identical runs.
