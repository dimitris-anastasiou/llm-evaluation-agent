"""Write a single evaluation to matching CSV and Excel reports."""

import csv
from pathlib import Path

from openpyxl import Workbook

from .parsers import CityRecommendation, EvaluationScore


def save_results(
    directory: Path, preferences: str, recommendations: CityRecommendation, score: EvaluationScore
) -> None:
    """
    Export the recommendation names and numeric score.

    Args:
        directory: Destination directory, created if missing.
        preferences: Description used to generate the recommendations.
        recommendations: Validated city names in model order.
        score: Validated rating for the recommendations.
    """
    # Treat model-generated text as data when opened in spreadsheet software.
    cities = ', '.join(recommendations.cities)
    if cities.lstrip().startswith(('=', '+', '-', '@')):
        cities = "'" + cities

    # Build both files from the same header and values.
    directory.mkdir(parents=True, exist_ok=True)
    base = directory / 'llm_evaluation_results'
    headers = ['User Interests', 'LLM Cities', 'Evaluation Score']
    row = [preferences, cities, score.score]

    # Let the CSV writer handle delimiters and embedded quotes.
    with base.with_suffix('.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerow(row)

    # Keep the score numeric in the Excel worksheet.
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.append(headers)
    sheet.append(row)
    workbook.save(base.with_suffix('.xlsx'))
