# Tokenisation

Questions mesurées dans `data/propositions_A/questions_A.jsonl`.

| Modèle | Catégorie | Textes | Tokens | Tokens/mot | Tokens/caractère |
|---|---|---|---|---|---|
| HuggingFaceTB/SmolLM2-135M | documentation_anglais | 183 | 36358 | 2.246 | 0.333 |
| HuggingFaceTB/SmolLM2-135M | questions_francais | 20 | 429 | 2.043 | 0.328 |
| HuggingFaceTB/SmolLM2-135M | code_python | 164 | 11382 | 3.358 | 0.439 |
| Qwen/Qwen3-0.6B | documentation_anglais | 183 | 33594 | 2.075 | 0.308 |
| Qwen/Qwen3-0.6B | questions_francais | 20 | 319 | 1.519 | 0.244 |
| Qwen/Qwen3-0.6B | code_python | 164 | 9805 | 2.892 | 0.378 |

## Coût du prompt RAG

Part calculée sur le prompt avec gabarit quand le tokenizer en fournit un.

| Modèle | Question | Passages | Tokens bruts | Tokens chat | Fenêtre | Part (%) |
|---|---|---|---|---|---|---|
| HuggingFaceTB/SmolLM2-135M | QA01 | 5 | 1093 | — | 8192 | 13.342 |
| Qwen/Qwen3-0.6B | QA01 | 5 | 1013 | 1026 | 40960 | 2.505 |
