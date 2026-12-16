# prompt-comparer-cli

Python CLI that side-by-side compares prompt outputs across any OpenAI-compatible endpoint (including Ollama) with latency, cost-per-token, and quality metrics.

## Usage

### Install

```bash
pip install -e .
```

### Configure endpoints

Set environment variables for each endpoint you want to compare. For example, to compare a local Ollama server with OpenAI:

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

## How it works

The CLI sends the same prompt to all configured endpoints simultaneously, measures latency for each response, automatically calculates cost based on input/output token counts and per-endpoint rates, and displays results side-by-side in the terminal.

Endpoints are configured via environment variables — no API keys are stored on disk. Any OpenAI-compatible endpoint (including local Ollama, OpenAI, Anthropic via compatible proxies, etc.) can be compared.

## License

Copyright (c) 2026 Asdale Dynamics, LLC

Distributed under the MIT License. See `LICENSE` for details.