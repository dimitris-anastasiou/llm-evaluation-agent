"""Check city input validation, selection and structured model responses."""

import pytest
from pydantic import ValidationError

from agent.cities import process_evaluation_data, process_user_settings
from agent.parsers import CityRecommendation, EvaluationScore, create_model


def test_ranking_keeps_ties_and_attributes():
    """
    Retain complete records in stable order up to the requested limit.
    """
    # Place the smaller city first to require sorting before truncation.
    records = [
        {'city': 'A', 'population': 1},
        {'city': 'B', 'population': 2, 'climate': 'cold'},
        {'city': 'C', 'population': 2},
    ]
    assert process_evaluation_data({'data': records}, 2) == records[1:]


@pytest.mark.parametrize('records', [[], [{}], [{'city': 'A', 'population': -1}], [{'city': '', 'population': 1}]])
def test_invalid_reference_records(records):
    """
    Reject incomplete or invalid city records.

    Args:
        records: Invalid reference list.
    """
    # Require both a nonblank name and a population for every city.
    with pytest.raises(ValidationError):
        process_evaluation_data({'data': records}, 10)


def test_invalid_population_range():
    """
    Reject reversed population bounds in otherwise valid preferences.
    """
    # Supply a lower bound greater than the upper bound.
    settings = {
        'population_range': {'min': 10, 'max': 2},
        'preferred_climate': 'warm',
        'user_interests': ['art'],
        'must_have_features': [],
    }
    with pytest.raises(ValidationError, match='Minimum population'):
        process_user_settings(settings)


@pytest.mark.parametrize('score', [-1, 11, True, '8.5'])
def test_invalid_score(score):
    """
    Reject out-of-range values and nonnumeric JSON types.

    Args:
        score: Invalid score value.
    """
    # Prevent coercion of strings or booleans into numeric ratings.
    with pytest.raises(ValidationError):
        EvaluationScore(score=score)


def test_response_schemas():
    """
    Require real recommendations and support runtime schema creation.
    """
    # Reject a response with no usable name.
    with pytest.raises(ValidationError):
        CityRecommendation(cities=[' '])

    # Build a custom schema through the public factory.
    result = create_model('Result', item=(str, ...))
    assert result.model_validate({'item': 'coffee'}).model_dump() == {'item': 'coffee'}
