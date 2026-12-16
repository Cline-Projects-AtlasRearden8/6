Problem: Prompt engineers and AI developers spend 2-4 hours each week manually testing the same prompt across multiple LLM providers (OpenAI, Anthropic, local Ollama) to find optimal cost/latency/quality tradeoffs. Example: A healthcare-adjacent researcher needs to validate a prompt for generating patient education content on both GPT-4 (HIPAA-compliant via enterprise plan, $0.06/1K tokens, reliable latency ~800ms) and Llama 3 70B local via Ollama (free, but latency varies 2-5s depending on GPU load). Without a comparison tool, they cannot make data-driven provider choices per prompt type.

Who: Prompt engineers, AI developers, and small team leads managing multiple LLM providers who need to optimize costs and performance. Particularly relevant for those in regulated fields (healthcare, finance) who need to test across provider tiers.

Today: They test prompts individually in each provider's web UI, note response times on paper/mental track, calculate rough costs by multiplying output tokens by provider rates, and keep quality assessments in scattered notes. Some use LiteLLM for routing but get no side-by-side display, no automated latency measurement, and no quality scoring. Hours are lost per week per engineer.

Alternatives: 
1. LiteLLM (litellm.py) - routes prompts to 100+ providers but outputs one response at a time; no built-in side-by-side display; no automated latency tracking in UI; no quality scoring; CLI is for routing, not comparison.
2. OpenAI Playground - single-provider only; no cost tracking beyond displayed per-token rates; no comparison features; no Ollama/local support.

Why this wins: Single CLI command (`prompt-compare`) sends the same prompt to all configured endpoints simultaneously, displays responses side-by-side with measured latency per endpoint, auto-calculates cost (input+output tokens × provider rate from config), and allows optional quality scoring via user-defined criteria. Works with any OpenAI-compatible endpoint including local Ollama. No API keys stored - endpoints are configured via environment variables or config file. Designed for the specific workflow of comparing and selecting providers per use case.

VERDICT: BUILD