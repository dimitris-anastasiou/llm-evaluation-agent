"""Load UTF-8 JSON objects and apply caller-supplied transformations."""

import json
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

type Payload = dict[str, Any]


def _load_object(path: str | Path) -> Payload:
    """
    Read a single JSON object and identify malformed input by filename.

    Args:
        path: Source JSON file.

    Returns:
        The decoded top-level object.
    """
    # Include the path because a run reads two independent inputs.
    try:
        value = json.loads(Path(path).read_text(encoding='utf-8'))
    except ValueError as error:
        raise ValueError(f'{path}: {error}') from error

    # Reject arrays and scalars before passing them to a callback.
    if not isinstance(value, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return value


@dataclass(frozen=True)
class DataProcessor:
    """Snapshot each input on first use so both prompts use the same files."""

    data_file_path: str | Path
    settings_file_path: str | Path


    @cached_property
    def _data(self) -> Payload:
        """
        Read the reference file once per evaluation.

        Returns:
            The original reference object.
        """
        # Capture the records before a potentially long inference call.
        return _load_object(self.data_file_path)


    @cached_property
    def _settings(self) -> Payload:
        """
        Read the preferences once per evaluation.

        Returns:
            The original settings object.
        """
        # Preserve the preferences for the report and both model calls.
        return _load_object(self.settings_file_path)


    def load_data(self) -> Payload:
        """
        Read the reference file.

        Returns:
            The reference data object.
        """
        # Isolate the snapshot from callbacks that sort or edit records.
        return deepcopy(self._data)


    def load_user_settings(self) -> Payload:
        """
        Read the user preferences.

        Returns:
            The settings object.
        """
        # Keep transformations from changing the evaluation criteria.
        return deepcopy(self._settings)


    def convert_user[T](self, process_function: Callable[[Payload], T]) -> T:
        """
        Convert user settings into a prompt or structured input.

        Args:
            process_function: Transformation applied to the settings.

        Returns:
            The transformed settings.
        """
        # Let the caller choose the prompt representation.
        return process_function(self.load_user_settings())


    def convert_response[T](self, process_function: Callable[[Payload, int], T], topn: int) -> T:
        """
        Select reference records for evaluation.

        Args:
            process_function: Selection function receiving the data and limit.
            topn: Maximum number of records to select.

        Returns:
            The selected records.
        """
        # Prevent negative slicing from silently selecting unintended records.
        if topn < 1:
            raise ValueError('topn must be positive')
        return process_function(self.load_data(), topn)
