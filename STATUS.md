# prompt-comparer-cli - Status

## What was built

A Python CLI tool (`prompt-compare`) that side-by-side compares prompt outputs across any OpenAI-compatible endpoint (including local Ollama) with latency, cost-per-token, and quality metrics.

**Files created:**
- `idea.md` - Project brief with problem, audience, current workflow, alternatives, and verdict
- `prompt_comparer/__init__.py` - Package initialization
- `prompt_comparer/cli.py` - Main CLI module with comparison logic
- `tests/test_cli.py` - pytest test suite (5 tests, all passing)
- `README.md` - Usage documentation with copy-paste commands
- `LICENSE` - MIT License with `Copyright (c) 2026 Asdale Dynamics, LLC`
- `pyproject.toml` - Project configuration with `prompt-compare` entry point
- `comparison.txt` - Generated output from test run

## How to run

### Install

```bash
pip install -e .
```

### Configure endpoints

Set environment variables for each endpoint to compare. Example comparing a local Ollama server with OpenAI:

```bash
export PROMPT_COMPARER_ENDPOINT_1_URL="http://localhost:1234/v1"
export PROMPT_COMPARER_ENDPOINT_1_NAME="local-llama3"
export PROMPT_COMPARER_ENDPOINT_1__RATE_INPUT="0.00"
export PROMPT_COMPARER_ENDPOINT_1__RATE_OUTPUT="0.00"

export PROMPT_COMPARER_ENDPOINT_2_URL="https://api.openai.com/v1"
export PROMPT_COMPARER_ENDPOINT_2_NAME="openai-gpt4"
export PROMPT_COMPARER_ENDPOINT_2__RATE_INPUT="0.01"
export PROMPT_COMPARER_ENDPOINT_2__RATE_OUTPUT="0.03"
```

### Run comparison

```bash
prompt-compare "Your prompt here"
```

### With system prompt

```bash
prompt-compare "Your prompt here" --system "You are a helpful assistant."
```

### Output to file

```bash
prompt-compare "Your prompt here" -o comparison.txt
```

## Verification results

- **All 5 pytest tests pass:** `test_loads_two_endpoints`, `test_successful_call`, `test_error_call`, `test_returns_results_for_all_endpoints`, `test_formats_table`
- **CLI end-to-end tested:** `prompt-compare` command works, side-by-side output formatting works, `-o` output file flag works
- **LICENSE verified:** Exact copyright line `Copyright (c) 2026 Asdale Dynamics, LLC`
- **No TODOs or placeholder content** in source files
- **No API keys stored** on disk — endpoints configured via environment variables only

## Known gaps

- Requires at least one endpoint env var (`PROMPT_COMPARER_ENDPOINT_N_URL`) to be set; exits with error message if none configured
- Actual LLM responses depend on configured endpoints being reachable; comparison works with unreachable endpoints (shows errors gracefully)
- Cost calculation uses per-endpoint rates from env vars; no token counting middleware yet
- No built-in quality scoring beyond what the model returns; quality metrics can be added via user-defined criteria in future