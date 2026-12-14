# Architecture

Follow one evaluation from JSON files to reports. See the [README](../README.md), [Usage](usage.md) and [Testing](testing.md) for setup, execution and verification.


---



## Table of Contents

- [Data Flow](#data-flow)
- [Python API](#python-api)
- [Important Notes](#important-notes)


---



## Data Flow

| Module | Responsibility |
|---|---|
| [run](../agent/run.py) | Parse CLI arguments, validate inputs and coordinate the two requests |
| [data_processor](../agent/data_processor.py) | Snapshot each JSON object on first access and give callbacks independent copies |
| [cities](../agent/cities.py) | Validate settings, format preferences and rank reference cities |
| [agent](../agent/agent.py) | Render LangChain prompts, request structured Ollama output and validate the returned JSON |
| [parsers](../agent/parsers.py) | Define Pydantic response models and expose the dynamic schema factory |
| [report](../agent/report.py) | Serialize the validated fields to CSV and Excel |

1. The runner checks both files and the selection limit before inference.
2. The first request contains the formatted preferences. The model can recommend cities outside the reference data.
3. The second request includes the generated list, original settings and selected records. The model scores the whole list from 0 to 10.
4. The writer uses the same row for both reports. It prefixes formula-like city lists with an apostrophe to keep generated text inert in spreadsheets.


---



## Python API

From the repository root after installation and [model setup](usage.md#model-setup), run this example in Bash. It prints a validated score and leaves report files untouched.

```bash
uv run --locked python - <<'PY'
from agent import Agent, DataProcessor
from agent.cities import process_evaluation_data, process_user_settings
from agent.parsers import CityRecommendation, EvaluationScore

files = DataProcessor('data_to_evaluate/data.json', 'user-payload/user_prompt_settings.json')
agent = Agent('gemma2:9b-instruct-q8_0', files)
cities = agent.llm_recommendation(process_user_settings, CityRecommendation, 'Recommend cities for {user_input}')
rating = agent.evaluate(
    process_evaluation_data,
    EvaluationScore,
    'Score {recommendations} from 0 to 10 using preferences {user_input} and records {data_to_evaluate}.',
    topn=3,
    recommendations=cities,
)
print(rating.score)
PY
```

For another task, supply a settings callback that returns text, a reference callback that accepts the data object and limit, and Pydantic response classes. The reference callback must return JSON-serializable data. Include `{recommendations}` in the evaluation template to score a generated response. The agent inserts schema instructions at `{format_instructions}` or appends them when omitted.


---



> ## IMPORTANT NOTES
>
> Create a new `DataProcessor` after editing inputs. Validation checks the response structure and score bounds. It cannot establish that a recommendation is factually correct.
