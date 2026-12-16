"""prompt-comparer-cli: Python CLI comparing prompt outputs across OpenAI-compatible endpoints."""

import os
import sys
import time
import json
import argparse
from typing import Any, Dict, List, Optional

import requests


def load_endpoints() -> List[Dict[str, Any]]:
    """Load endpoints from environment variables.

    Expected env vars:
      PROMPT_COMPARER_ENDPOINT_N_URL=...
      PROMPT_COMPARER_ENDPOINT_N_NAME=...
      PROMPT_COMPARER_ENDPOINT_N_RATE_INPUT=...  (per 1K tokens, optional)
      PROMPT_COMPARER_ENDPOINT_N_RATE_OUTPUT=...  (per 1K tokens, optional)
    Where N is 1, 2, 3, ...

    Returns list of endpoint dicts with name, url, rate_input, rate_output.
    """
    endpoints = []
    n = 1
    while True:
        url = os.getenv(f"PROMPT_COMPARER_ENDPOINT_{n}_URL")
        if not url:
            break
        name = os.getenv(f"PROMPT_COMPARER_ENDPOINT_{n}_NAME", f"endpoint-{n}")
        rate_input = float(os.getenv(f"PROMPT_COMPARER_ENDPOINT_{n}__RATE_INPUT", "0"))
        rate_output = float(os.getenv(f"PROMPT_COMPARER_ENDPOINT_{n}__RATE_OUTPUT", "0"))
        endpoints.append({"name": name, "url": url, "rate_input": rate_input, "rate_output": rate_output})
        n += 1
    return endpoints


def call_endpoint(endpoint: Dict[str, Any], prompt: str, system: Optional[str] = None) -> Dict[str, Any]:
    """Call a single OpenAI-compatible endpoint with a prompt.

    Returns dict with keys: response, latency_ms, input_tokens, output_tokens, cost.
    On success, "response" contains the model's reply.
    On error, "response" contains the error message and other keys are set to defaults.
    """
    url = endpoint["url"]
    headers = {"Content-Type": "application/json"}
    # Strip any trailing slash
    url = url.rstrip("/")
    api_path = "/v1/chat/completions"
    full_url = url + api_path

    payload: Dict[str, Any] = {
        "model": os.getenv("PROMPT_COMPARER_DEFAULT_MODEL", "gpt-3.5-turbo"),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": float(os.getenv("PROMPT_COMPARER_TEMPERATURE", "0.7")),
    }
    if system:
        payload["messages"].insert(0, {"role": "system", "content": system})

    start = time.time()
    latency_ms = 0
    response_text = ""
    error_msg = None
    try:
        resp = requests.post(full_url, headers=headers, json=payload, timeout=120)
        latency_ms = int((time.time() - start) * 1000)
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices", [])
        if choices:
            msg = choices[0].get("message", {})
            response_text = msg.get("content", "")
        input_tokens = data.get("usage", {}).get("prompt_tokens", 0) or 0
        output_tokens = data.get("usage", {}).get("completion_tokens", 0) or 0
    except Exception as e:
        latency_ms = 0
        response_text = f"Error: {str(e)}"
        error_msg = str(e)
        input_tokens = 0
        output_tokens = 0

    # Calculate cost
    rate_input = endpoint.get("rate_input", 0)
    rate_output = endpoint.get("rate_output", 0)
    cost = 0.0
    if rate_input > 0:
        cost += (input_tokens / 1000.0) * rate_input
    if rate_output > 0:
        cost += (output_tokens / 1000.0) * rate_output

    result: Dict[str, Any] = {
        "response": response_text,
        "latency_ms": latency_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": round(cost, 6),
    }
    if error_msg is not None:
        result["error"] = error_msg
    return result


def compare_prompts(prompt: str, system: Optional[str] = None) -> List[Dict[str, Any]]:
    """Compare a prompt across all configured endpoints.

    Returns list of result dicts, one per endpoint, each containing
    response, latency_ms, input_tokens, output_tokens, cost, and name.
    """
    endpoints = load_endpoints()
    if not endpoints:
        print("No endpoints configured. Set PROMPT_COMPARER_ENDPOINT_N_URL environment variables.", file=sys.stderr)
        sys.exit(1)

    results = []
    for ep in endpoints:
        result = call_endpoint(ep, prompt, system)
        result["name"] = ep["name"]
        results.append(result)
    return results


def format_side_by_side(results: List[Dict[str, Any]]) -> str:
    """Format comparison results as a side-by-side table."""
    lines = []
    lines.append("=" * 60)
    lines.append("prompt-comparer-cli: Side-by-Side Endpoint Comparison")
    lines.append("=" * 60)

    for r in results:
        name = r.get("name", "?")
        latency = r.get("latency_ms", "N/A")
        itok = r.get("input_tokens", 0)
        otok = r.get("output_tokens", 0)
        cost = r.get("cost", 0.0)
        response = r.get("response", "")
        error = r.get("error")

        lines.append(f"\n--- {name} ---")
        lines.append(f"Latency: {latency} ms")
        lines.append(f"Input tokens: {itok} | Output tokens: {otok} | Cost: ${cost}")
        if error:
            lines.append(f"ERROR: {error}")
        else:
            lines.append(f"Response:\n{response}")

    lines.append("=" * 60)
    return "\n".join(lines)


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Side-by-side compare prompt outputs across OpenAI-compatible endpoints"
    )
    parser.add_argument("prompt", help="The prompt to send to all endpoints")
    parser.add_argument("--system", dest="system", default=None, help="Optional system prompt")
    parser.add_argument(
        "--output", "-o", default="stdout", help="Write result to file instead of stdout"
    )
    args = parser.parse_args()

    results = compare_prompts(args.prompt, args.system)
    formatted = format_side_by_side(results)

    if args.output == "stdout":
        print(formatted)
    else:
        with open(args.output, "w") as f:
            f.write(formatted)
        print(f"Result written to {args.output}")


if __name__ == "__main__":
    main()