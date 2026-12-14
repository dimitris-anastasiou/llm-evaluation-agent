"""Validate the city example inputs and build its prompts."""

from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, model_validator

from .data_processor import Payload
from .parsers import Name


class PopulationRange(BaseModel):
    """Inclusive population limits in residents."""

    min: NonNegativeInt
    max: NonNegativeInt


    @model_validator(mode='after')
    def check_order(self) -> 'PopulationRange':
        """
        Validate the order of the population bounds.

        Returns:
            The validated interval.
        """
        # Reject contradictory limits before requesting recommendations.
        if self.min > self.max:
            raise ValueError('Minimum population exceeds maximum population')
        return self


class Preferences(BaseModel):
    """User criteria required by the recommendation prompt."""

    user_interests: list[Name] = Field(min_length=1)
    preferred_climate: Name
    population_range: PopulationRange
    must_have_features: list[Name]


class City(BaseModel):
    """Preserve optional reference attributes for the evaluator."""

    model_config = ConfigDict(extra='allow')
    city: Name
    population: NonNegativeInt


class ReferenceData(BaseModel):
    """Nonempty collection of reference cities."""

    data: list[City] = Field(min_length=1)


def process_user_settings(settings: Payload) -> str:
    """
    Convert a settings object into a description of the user's preferences.

    Args:
        settings: City selection criteria.

    Returns:
        Preference text shared by the recommendation prompt and report.
    """
    # Validate all criteria before interpolating them into the prompt.
    preferences = Preferences.model_validate(settings, strict=True)
    population = preferences.population_range
    features = ', '.join(preferences.must_have_features) or 'none'

    # Keep population units explicit for the model.
    return (
        f'Interests: {", ".join(preferences.user_interests)}. '
        f'Preferred climate: {preferences.preferred_climate}. '
        f'Population: {population.min} to {population.max} residents. '
        f'Must-have features: {features}.'
    )


def process_evaluation_data(data: Payload, topn: int) -> list[Payload]:
    """
    Rank reference cities by population, retaining input order for ties.

    Args:
        data: Object containing a nonempty data array.
        topn: Positive record limit.

    Returns:
        Up to topn full city records in descending population order.
    """
    # Validate the records before sorting so all populations use the same units.
    if topn < 1:
        raise ValueError('topn must be positive')
    cities = ReferenceData.model_validate(data, strict=True).data

    # Keep climate and other supplied attributes available for scoring.
    ranked = sorted(cities, key=lambda city: city.population, reverse=True)
    return [city.model_dump() for city in ranked[:topn]]
