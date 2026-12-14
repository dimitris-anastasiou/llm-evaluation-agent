"""Check file diagnostics and selection limits before inference."""

import pytest

from agent import DataProcessor


@pytest.mark.parametrize('content', ['{', '[]', 'null'])
def test_invalid_file(tmp_path, content):
    """
    Include the input path in JSON diagnostics.

    Args:
        tmp_path: Isolated input directory.
        content: Malformed JSON or a non-object value.
    """
    # Point only the settings path at the invalid input.
    path = tmp_path / 'settings.json'
    path.write_text(content, encoding='utf-8')
    processor = DataProcessor('unused.json', path)
    with pytest.raises(ValueError, match='settings.json'):
        processor.load_user_settings()


def test_invalid_limit():
    """
    Reject nonpositive record counts before loading data.
    """
    # Missing files would expose any unintended reads.
    processor = DataProcessor('missing.json', 'missing.json')
    with pytest.raises(ValueError, match='positive'):
        processor.convert_response(lambda data, limit: data, 0)


def test_consistent_preferences(tmp_path):
    """
    Keep a stable input snapshot across model calls.

    Args:
        tmp_path: Isolated settings directory.
    """
    # Simulate a callback mutating its input and an edit during inference.
    path = tmp_path / 'settings.json'
    path.write_text('{"features":["parks"]}', encoding='utf-8')
    processor = DataProcessor('unused.json', path)
    processor.load_user_settings()['features'].clear()
    path.write_text('{}', encoding='utf-8')

    # Only a new processor should see the edit.
    assert processor.load_user_settings() == {'features': ['parks']}
    assert DataProcessor('unused.json', path).load_user_settings() == {}
