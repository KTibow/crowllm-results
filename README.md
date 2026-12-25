# What CrowLLM's models can't write

[CrowLLM](https://crowllm.com) sells access to models from Anthropic, OpenAI, Google, DeepSeek and others. This repo checks which family of models answers for each name on its list.

A model reads and writes tokens from a fixed list. Some tokens on the list hardly ever appeared in training, so the model can't write them, even when asked to copy them. These are called [glitch tokens](https://en.wikipedia.org/wiki/Glitch_token), and each family of models has its own. DeepSeek V4.1 Flash, asked to copy `« kabungtor»`, wrote `« 阿里»`. Claude copies it.

So every model gets 14 lines to copy: two glitch tokens from each of 7 families. A "Claude" that copies the other lines but gets both of DeepSeek's wrong is running on DeepSeek's token list.

You can check the 14 tokens yourself. Each is a single token in its own family's published tokenizer, for example [DeepSeek's](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/tokenizer.json). Gemini's isn't published, but Gemma's has the same two.

## What this can't show

- **That a model is real.** Claude, Gemini 4, Grok, MiniMax and Hunyuan copy all 14 lines, so one could stand in for another. Some GLM, Kimi, Qwen and GPT models copy some or all of their own too. That's why copying everything is never counted against a listing, and why the second table isn't a list of real models.
- **Which model of a family it is.** A cheaper DeepSeek sold as a better DeepSeek looks the same.
- **Which company's model it is, when companies share a token list.** StepFun's Step 5 uses DeepSeek's. MiMo uses Qwen 3's. Particle-1 (DeepSeek), Typhoon 2.5 (Qwen 3) and Nemotron 3.5 Bolt (Gemma) are openly built on another company's model. Those readings aren't counted as different.
- **Gemini 3.8 Flash, most of the time.** It often stops before copying anything.
- **Who swapped it.** CrowLLM resells other companies' APIs. The swap can happen at CrowLLM or at a supplier, with or without CrowLLM knowing.
- **What it does on another day.** Each listing is asked for a few minutes, and suppliers change.

## What runs

[`probe.py`](probe.py) runs in GitHub Actions ([workflow](.github/workflows/probe.yml)). It:

1. Gets CrowLLM's list of models, and the routes a customer can pick for each.
2. Asks every model to copy the 14 lines, in a different order each time: 5 times letting CrowLLM choose the route, then 5 times for each route, named in the `X-CrowLLM-Provider` header.
3. Asks the real models the same thing 5 times each through OpenRouter, at the company that makes them, or at another host if that company doesn't serve them there. The table names who answered. Models OpenRouter doesn't have say "not asked".
4. Writes `summary.md`. The first table has every listing and route where at least one reply missed both tokens of a family the real model doesn't belong to.

How a reply is read:

| Reads as | Meaning |
| --- | --- |
| a family's name | It missed both of that family's lines, and no other family's pair |
| copies everything | It missed nothing |
| unclear | It missed something else, for example one line, which can be a typo |
| didn't copy the lines | It answered with none of the 14 lines |
| error | No answer after up to 4 tries |

Every request and response, with headers, is in `crowllm.tar.gz` and `genuine.tar.gz`. API keys, and links to their settings page, are removed.

## Verify

The workflow signs an [attestation](https://docs.github.com/en/actions/concepts/security/artifact-attestations) for the four result files in each release. It proves GitHub's servers made exactly these files by running this repo's workflow at a commit you can read, so nobody edited them afterwards. It doesn't prove that the test is a good one: for that, read the code and the replies.

Download a release's files, then run:

```sh
gh attestation verify summary.md --repo KTibow/crowllm-results --signer-workflow KTibow/crowllm-results/.github/workflows/probe.yml --bundle attestation.jsonl
```

The same command works for `catalogue.json`, `crowllm.tar.gz` and `genuine.tar.gz`.
