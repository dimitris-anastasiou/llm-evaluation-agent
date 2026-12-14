# City evaluation usage

Run the sample or supply your own preferences and reference cities. Complete [installation](../README.md#installation) first. See [Architecture](architecture.md) for the Python API and [Testing](testing.md) for offline checks.


---



## Table of Contents

- [Model Setup](#model-setup)
- [Inputs](#inputs)
- [Command Options](#command-options)
- [Reports](#reports)
- [Important Notes](#important-notes)


---



## Model Setup

Install [Ollama](https://ollama.com/download) with structured output support. From the repository root, start the service in a separate terminal if the desktop app or system service has not already started it.

```bash
ollama serve
```

In the main terminal, from the repository root, download the default model and verify that its tag appears locally.

```bash
ollama pull gemma2:9b-instruct-q8_0
ollama list
```

The list confirms model availability. Only a completed run checks generation and scoring. To use a smaller model, pull its tag and pass the same tag with `--model`.


---



## Inputs

Both files must contain UTF-8 JSON objects. Start with the [settings](../user-payload/user_prompt_settings.json) and [cities](../data_to_evaluate/data.json).

| Settings field | Meaning |
|---|---|
| `user_interests` | Nonempty list of interest names |
| `preferred_climate` | Climate description |
| `population_range` | Inclusive `min` and `max` resident counts, both nonnegative integers |
| `must_have_features` | List of required features, possibly empty |

The reference object contains a nonempty `data` array. Each record requires a nonblank `city` string and a nonnegative integer `population` in residents. The evaluator receives additional attributes unchanged. Keep names and other required text nonblank.


---



## Command Options

From the repository root, with Ollama serving the default model, run the example with two reference records and a separate output directory.

```bash
uv run --locked llm-evaluate --top-n 2 --output-dir reports
```

The equivalent module entry point is `uv run --locked python -m agent.run`. Paths resolve from the current directory.

| Option | Default | Meaning |
|---|---|---|
| `--model` | `gemma2:9b-instruct-q8_0` | Ollama tag for both calls |
| `--settings` | `user-payload/user_prompt_settings.json` | User preferences |
| `--data` | `data_to_evaluate/data.json` | Reference records |
| `--top-n` | `10` | Positive limit on reference records, independent of recommendation count |
| `--output-dir` | `data_to_evaluate` | Directory created as needed |

The example selects New York and Los Angeles by descending population. Ties retain input order. A limit greater than the dataset size includes all available records.


---



## Reports

A successful run writes one header and one result row to `llm_evaluation_results.csv` and `llm_evaluation_results.xlsx`. The columns are `User Interests` (formatted preferences), `LLM Cities` (comma-separated names in model order) and `Evaluation Score` (one number from 0 to 10, higher is better).

The command exits with status `0` on success, `1` for input, model or export failures handled by the runner, and `2` for invalid command syntax.


---



> ## IMPORTANT NOTES
>
> Reusing an output directory replaces the previous reports. A failed run can leave older files in place. Check the exit status before reading results.
>
> The Ollama client honors `OLLAMA_HOST`. The configured server receives the preferences, recommendations and selected reference records.
