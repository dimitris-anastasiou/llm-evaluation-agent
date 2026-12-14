"""Exercise the real Ollama HTTP client and both report formats without a model."""

import csv
import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def ollama_server(monkeypatch):
    """
    Serve deterministic streaming responses on an ephemeral loopback port.

    Args:
        monkeypatch: Scoped environment overrides for the child process.

    Yields:
        Captured requests and editable model responses.
    """
    # Use a recommendation absent from the reference file to detect prompt mix-ups.
    requests = []
    responses = ['{"cities":["Zürich","Paris"]}', '{"score":8.5}']

    class Handler(BaseHTTPRequestHandler):
        """Serve one newline-delimited JSON chunk per request."""

        def do_POST(self):
            """
            Record the generation request and return the next scripted response.
            """
            # Capture the body before returning a final Ollama stream chunk.
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            requests.append((self.path, body))
            chunk = {'model': body['model'], 'response': responses.pop(0), 'done': True}
            self.send_response(200)
            self.send_header('Content-Type', 'application/x-ndjson')
            self.end_headers()
            self.wfile.write((json.dumps(chunk) + '\n').encode())

    # Direct the real client to the fixture and prevent external tracing.
    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        monkeypatch.setenv('OLLAMA_HOST', f'http://127.0.0.1:{server.server_port}')
        monkeypatch.setenv('NO_PROXY', '127.0.0.1')
        monkeypatch.setenv('LANGSMITH_TRACING', 'false')
        monkeypatch.setenv('LANGCHAIN_TRACING_V2', 'false')
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield requests, responses
        finally:
            server.shutdown()
            thread.join()


def run_example(directory, *options):
    """
    Run the documented module with the repository's sample files.

    Args:
        directory: Temporary report destination.
        options: Additional command-line arguments.

    Returns:
        Completed process with captured console output.
    """
    # Use the interpreter running pytest to exercise the installed dependencies.
    return subprocess.run(
        [sys.executable, '-m', 'agent.run', '--output-dir', str(directory), *options],
        cwd=ROOT, capture_output=True, text=True, timeout=30,
    )


def test_reports(tmp_path, ollama_server):
    """
    Check request order, evaluation context and matching spreadsheet contents.

    Args:
        tmp_path: Isolated output directory.
        ollama_server: Local HTTP fixture.
    """
    # Run with a single reference record and a custom model tag.
    requests, _ = ollama_server
    directory = tmp_path / 'reports'
    result = run_example(directory, '--top-n', '1', '--model', 'test-model')
    assert result.returncode == 0, result.stderr
    assert '8.5/10' in result.stdout

    # Verify the second prompt includes the response and only the highest-population reference.
    assert [path for path, _ in requests] == ['/api/generate', '/api/generate']
    first, second = [body for _, body in requests]
    assert first['model'] == second['model'] == 'test-model'
    assert 'technology' in first['prompt']
    assert 'cities' in first['format']['properties']
    assert 'score' in second['format']['properties']
    assert all(value in second['prompt'] for value in ['Zürich', 'Paris', 'New York', 'technology', '8000000'])
    assert 'Los Angeles' not in second['prompt']

    # Compare the serialized CSV fields with the typed cells in Excel.
    with (directory / 'llm_evaluation_results.csv').open(encoding='utf-8', newline='') as stream:
        header, row = csv.reader(stream)
    assert row[1:] == ['Zürich, Paris', '8.5']
    book = load_workbook(directory / 'llm_evaluation_results.xlsx')
    assert list(book.active.values) == [tuple(header), (row[0], row[1], 8.5)]


def test_bad_response(tmp_path, ollama_server):
    """
    Keep failed evaluations out of the reports.

    Args:
        tmp_path: Isolated output directory.
        ollama_server: Local HTTP fixture.
    """
    # Return a syntactically valid response outside the documented score range.
    _, responses = ollama_server
    responses[1] = '{"score":12}'
    result = run_example(tmp_path)
    assert result.returncode == 1
    assert 'EvaluationScore' in result.stderr
    assert not list(tmp_path.iterdir())


def test_invalid_limit(tmp_path, ollama_server):
    """
    Fail before contacting the model when the record limit is invalid.

    Args:
        tmp_path: Isolated output directory.
        ollama_server: Local HTTP fixture.
    """
    # Check that input validation runs before the first request.
    requests, _ = ollama_server
    result = run_example(tmp_path, '--top-n', '0')
    assert result.returncode == 1
    assert 'positive' in result.stderr
    assert not requests


def test_spreadsheet_text(tmp_path, ollama_server):
    """
    Preserve formula-like model output as inert text in both reports.

    Args:
        tmp_path: Isolated output directory.
        ollama_server: Local HTTP fixture.
    """
    # Simulate generated content that could otherwise become a formula.
    _, responses = ollama_server
    responses[0] = '{"cities":["=1+2"]}'
    result = run_example(tmp_path)
    assert result.returncode == 0, result.stderr

    # Check the raw CSV and the type selected by the workbook writer.
    text = (tmp_path / 'llm_evaluation_results.csv').read_text(encoding='utf-8')
    assert "'=1+2" in text
    book = load_workbook(tmp_path / 'llm_evaluation_results.xlsx')
    assert book.active['B2'].data_type == 's'
