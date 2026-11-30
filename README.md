# Morse for Open WebUI

A manifold pipe that adds every [Morse](https://trymorse.ai/inference) chat model to Open WebUI's model picker. Morse is a private, OpenAI-compatible inference API: Morse keeps no prompt and no response, and providers see Morse as the customer, not you. Some models also run in a TEE.

The function runs inside Open WebUI's backend: it loads the model list from `https://inference.trymorse.ai/v1/models` and streams chat completions from `https://inference.trymorse.ai/v1/chat/completions`.

## Install

1. In Open WebUI, go to **Admin Panel > Functions > +** and paste `morse_pipe.py` (or import it from openwebui.com).
2. Turn the function on, open its **Valves**, and paste a key from [console.trymorse.ai](https://console.trymorse.ai). Setting `MORSE_API_KEY` in the server's environment also works.
3. Pick any **Morse:** model in a new chat.

## Valves

| Valve | Default | What it does |
|---|---|---|
| `MORSE_API_KEY` | `$MORSE_API_KEY` | Your Morse API key |
| `MORSE_API_BASE_URL` | `https://inference.trymorse.ai/v1` | API base URL |
| `NAME_PREFIX` | `Morse: ` | Prefix before each model name |
| `MIN_PRIVACY` | empty | Least private tier a request may run at (`private` or `tee`), sent as `provider.min_privacy` |
| `TEE_MODELS_ONLY` | off | List only models that can run in a TEE |
| `MODEL_FILTER` | empty | Comma-separated model ids to list |

Models that can run in a TEE show "(TEE)" after their name. Docs: [trymorse.ai/inference/docs](https://trymorse.ai/inference/docs).

## License

MIT
