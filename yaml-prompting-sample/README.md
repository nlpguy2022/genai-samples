# YAML Prompting Sample (Azure OpenAI + LangChain)

This sample turns a short description of a business into a high-conversion promotional paragraph using Azure OpenAI.

All of the model configuration and prompts live in YAML files so they can be reviewed, versioned, and secured separately from the Python code.

## Files in this sample

- [main.py](yaml-prompting-sample/main.py) – CLI entrypoint that wires everything together and prints the flattened result.
- [loaders.py](yaml-prompting-sample/loaders.py) – helpers that load YAML model configuration and prompts.
- [output.py](yaml-prompting-sample/output.py) – Pydantic models describing the structured output and token usage.
- [prompt.yaml](yaml-prompting-sample/prompt.yaml) – system and user prompts for generating the promotional paragraph.
- [model_config.yaml](yaml-prompting-sample/model_config.yaml) – model parameters and Azure deployment details.
- [requirements.txt](yaml-prompting-sample/requirements.txt) – Python dependencies.

## How the pipeline works

1. You run the script from the terminal and pass in a short description of the business using `--subject`.
2. The script loads model configuration from [model_config.yaml](yaml-prompting-sample/model_config.yaml) (deployment name, API version, seed, and model parameters).
3. It constructs an Azure OpenAI chat client using your `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY` from the environment.
4. It loads the system and user prompts from [prompt.yaml](yaml-prompting-sample/prompt.yaml).
5. It builds a LangChain prompt template and a Pydantic output parser so the model must return a well-structured JSON-like object instead of free-form text.
6. The model generates the promotional paragraph while LangChain tracks prompt tokens, completion tokens, total tokens, and estimated cost.
7. The script prints a flattened dictionary with the generated output and token-usage metrics, ready for logging, CSV, or analytics.

## Why YAML prompts and model config help with prompt-injection resilience

This sample keeps prompts and model settings in YAML files instead of hard-coding them. That brings several benefits for security and prompt-injection resilience:

- **Reviewable, auditable prompts** – [prompt.yaml](yaml-prompting-sample/prompt.yaml) can be code-reviewed just like any other config file. Security and compliance teams can inspect the exact system instructions without digging through Python source.
- **Clear separation of duties** – application code in [main.py](yaml-prompting-sample/main.py) just loads and applies prompts; it does not construct them dynamically from user input. This reduces the chances of accidental string concatenation that lets untrusted input mutate system instructions.
- **Easy diffing and change control** – changes to system or user prompts appear as small YAML diffs, making it easier to spot risky edits (for example, instructions that weaken refusal behaviour or data-handling constraints).
- **Centralised safety policies** – if you encode safety rules (what the model must never do, what data it must not reveal, how to treat untrusted input) in the system prompt, those policies live in a single YAML file instead of being duplicated across many call sites.
- **Locked-down model behaviour** – [model_config.yaml](yaml-prompting-sample/model_config.yaml) fixes key parameters such as deployment name, API version, max tokens, and seed. Attackers cannot easily influence these via user input, and operators can enforce safe defaults (for example, conservative max token limits).
- **Environment-specific hardening** – you can maintain different YAML files per environment (dev, staging, prod), tightening prompts and parameters in production without changing the application code.

In short, treating prompts and model configuration as external data makes them easier to review, test, and lock down, which is a practical step towards reducing prompt-injection risk.

## Prerequisites

- Python 3.10+
- An Azure OpenAI resource with a chat model deployment that matches the `deployment_name` and `api_version` in [model_config.yaml](yaml-prompting-sample/model_config.yaml).

You also need the following environment variables (the script uses a `.env` file loaded via `python-dotenv`):

Create a file named `.env` in the [yaml-prompting-sample](yaml-prompting-sample/README.md) directory:

```bash
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com
AZURE_OPENAI_API_KEY=your-azure-openai-api-key
```

## Setup

From the repository root:

```bash
cd yaml-prompting-sample
python -m venv .venv
source .venv/bin/activate  # On macOS / Linux
# .venv\Scripts\activate   # On Windows (PowerShell or cmd)
pip install --upgrade pip
pip install -r requirements.txt
```

## Running the script from the terminal

With your virtual environment activated and `.env` configured:

```bash
cd yaml-prompting-sample
python main.py --subject "We are an independent coffee shop in South London serving single-origin espresso, fresh pastries, and free Wi‑Fi for remote workers."
```

The script will output a single-line, flattened dictionary, for example:

```text
{'output': '...', 'prompt_tokens': 123, 'completion_tokens': 456, 'total_tokens': 579, 'total_cost': 0.0123}
```

You can redirect this output to a file for further analysis or ingestion into analytics tooling, for example:

```bash
python main.py --subject "Short description of your business..." > promo_output.txt
```

## Customising prompts and model behaviour

- Edit [prompt.yaml](yaml-prompting-sample/prompt.yaml) to change tone, structure, or call-to-action style while keeping the Python code untouched.
- Edit [model_config.yaml](yaml-prompting-sample/model_config.yaml) to point to a different Azure deployment or adjust model parameters such as maximum completion tokens.
