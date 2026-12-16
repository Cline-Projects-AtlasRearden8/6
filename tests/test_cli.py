"""pytest tests for prompt-comparer-cli."""

import os
import json
import time
import pytest
from unittest.mock import patch, MagicMock

from prompt_comparer.cli import compare_prompts, call_endpoint, format_side_by_side, load_endpoints


@pytest.fixture(autouse=True)
def env_vars(monkeypatch):
    """Set dummy endpoint env vars for each test."""
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_1_URL", "http://localhost:1234/v1")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_1_NAME", "local-ollama")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_1__RATE_INPUT", "0.001")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_1__RATE_OUTPUT", "0.002")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_2_URL", "https://api.openai.com/v1")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_2_NAME", "openai-gpt4")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_2__RATE_INPUT", "0.01")
    monkeypatch.setenv("PROMPT_COMPARER_ENDPOINT_2__RATE_OUTPUT", "0.03")


class TestLoadEndpoints:
    def test_loads_two_endpoints(self):
        endpoints = load_endpoints()
        assert len(endpoints) == 2
        assert endpoints[0]["name"] == "local-ollama"
        assert endpoints[0]["url"] == "http://localhost:1234/v1"
        assert endpoints[1]["name"] == "openai-gpt4"
        assert endpoints[1]["url"] == "https://api.openai.com/v1"


class TestCallEndpoint:
    @patch("prompt_comparer.cli.requests.post")
    def test_successful_call(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {
            "choices": [{"message": {"content": "Hello!"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 20},
        }
        mock_post.return_value = mock_resp

        endpoint = {"name": "test", "url": "http://localhost:1234/v1", "rate_input": 0.001, "rate_output": 0.002}
        result = call_endpoint(endpoint, "Say hello")

        assert result["response"] == "Hello!"
        assert result["latency_ms"] >= 0
        assert result["input_tokens"] == 10
        assert result["output_tokens"] == 20
        assert result["cost"] > 0

    @patch("prompt_comparer.cli.requests.post")
    def test_error_call(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.side_effect = Exception("404 Not Found")
        mock_post.return_value = mock_resp

        endpoint = {"name": "test", "url": "http://localhost:1234/v1", "rate_input": 0.001, "rate_output": 0.002}
        result = call_endpoint(endpoint, "Say hello")

        assert "error" in result
        assert result["latency_ms"] >= 0
        assert "Error:" in result["response"]


class TestComparePrompts:
    def test_returns_results_for_all_endpoints(self):
        results = compare_prompts("Test prompt")
        assert len(results) == 2
        for r in results:
            assert "name" in r
            assert "latency_ms" in r
            assert "input_tokens" in r
            assert "output_tokens" in r
            assert "cost" in r
            assert "response" in r


class TestFormatSideBySide:
    def test_formats_table(self):
        results = [
            {"name": "ep1", "latency_ms": 150, "input_tokens": 10, "output_tokens": 20, "cost": 0.003, "response": "Hi"},
            {"name": "ep2", "latency_ms": 300, "input_tokens": 10, "output_tokens": 20, "cost": 0.01, "response": "Hey"},
        ]
        text = format_side_by_side(results)
        assert "ep1" in text
        assert "ep2" in text
        assert "150" in text
        assert "300" in text