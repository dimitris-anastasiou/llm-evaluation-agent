# LLM Evaluation Agent

Generate structured recommendations with a local Ollama model, then ask the same model to score them against user preferences and reference data. The included example recommends cities.

- **Generate** a list of cities from the preferences in [the sample settings](user-payload/user_prompt_settings.json).
- **Evaluate** the generated list against the preferences and the most populous cities in [the reference data](data_to_evaluate/data.json).
- **Export** the preferences, city names and overall score to CSV and Excel.

The Python API accepts custom prompts, data transformations and Pydantic schemas. The CLI implements the city workflow only.

| Document | Contents |
|---|---|
| [Usage](docs/usage.md) | Model setup, inputs, command options and reports |
| [Architecture](docs/architecture.md) | Data flow, model calls and Python API |
| [Testing](docs/testing.md) | Offline checks, test selection and coverage |


---



## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Important Notes](#important-notes)


---



## Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. Run these commands in Bash from the parent directory for the checkout. The project requires Python 3.12 or newer. The example uses 3.12.

```bash
git clone https://github.com/dimitris-anastasiou/llm-evaluation-agent.git
cd llm-evaluation-agent
uv sync --locked --python 3.12
uv run --locked llm-evaluate --help
```

The help command checks the installed entry point. You can run [the offline suite](docs/testing.md) before installing a model.


---



## Usage

From the repository root, with [Ollama running and the default model installed](docs/usage.md#model-setup), run the sample.

```bash
uv run --locked llm-evaluate
```

The command prints the preferences, recommendations and score, then identifies the report directory. See [Usage](docs/usage.md) for another model or dataset and [Architecture](docs/architecture.md) for custom tasks.


---



> ## IMPORTANT NOTES
>
> The same model generates and judges the recommendations. Its score is a subjective estimate. The reference file contains three example cities and cannot verify every preference.
