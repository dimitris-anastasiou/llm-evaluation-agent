"""Run the city recommendation example from the command line."""

import argparse
import sys
from pathlib import Path

from httpx import HTTPError
from ollama import ResponseError

from .agent import Agent
from .cities import process_evaluation_data, process_user_settings
from .data_processor import DataProcessor
from .parsers import CityRecommendation, EvaluationScore
from .report import save_results

DEFAULT_MODEL = 'gemma2:9b-instruct-q8_0'


def main() -> int:
    """
    Generate city recommendations, evaluate them and export both reports.

    Returns:
        Zero after both exports succeed or one on a runtime failure.
    """
    # Resolve the example files relative to the caller's working directory.
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--model', default=DEFAULT_MODEL, help='Installed Ollama model tag')
    parser.add_argument('--data', type=Path, default=Path('data_to_evaluate/data.json'), help='Reference JSON')
    parser.add_argument(
        '--settings', type=Path, default=Path('user-payload/user_prompt_settings.json'), help='User JSON'
    )
    parser.add_argument('--top-n', type=int, default=10, help='Maximum number of reference cities')
    parser.add_argument('--output-dir', type=Path, default=Path('data_to_evaluate'), help='Report directory')
    args = parser.parse_args()

    try:
        # Validate both files before sending any prompt to Ollama.
        processor = DataProcessor(args.data, args.settings)
        preferences = processor.convert_user(process_user_settings)
        processor.convert_response(process_evaluation_data, args.top_n)

        # Ask for recommendations before revealing the reference records.
        agent = Agent(args.model, processor)
        recommendations = agent.llm_recommendation(
            process_user_settings, CityRecommendation, 'Recommend cities for these preferences: {user_input}'
        )

        # Score the actual response against the preferences and selected reference data.
        score = agent.evaluate(
            process_evaluation_data,
            EvaluationScore,
            'Score the fit of these recommendations: {recommendations}. '
            'Use the preferences {user_input} and reference cities {data_to_evaluate}. '
            'Give one overall score from 0 (no fit) to 10 (excellent fit).',
            args.top_n,
            recommendations=recommendations,
        )
        save_results(args.output_dir, preferences, recommendations, score)
    except (HTTPError, ConnectionError, ResponseError) as error:
        print(f'Ollama request failed for {args.model}: {error}', file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f'Evaluation failed: {error}', file=sys.stderr)
        return 1

    # Report success only after both files have been written.
    print(preferences)
    print(f'LLM cities: {", ".join(recommendations.cities)}')
    print(f'Evaluation score: {score.score}/10')
    print(f'Reports saved in {args.output_dir}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
