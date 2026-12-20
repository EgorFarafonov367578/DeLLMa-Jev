### Decision rules without an LLM on 120 problems, accuracy

| Rule | Accuracy | Reads |
| --- | --- | --- |
| first action | 8.3 | nothing |
| report season's revenue | 37.5 | the statistics the report summarizes |
| largest revenue change | 33.3 | the revenue change from the report season to the next |
| next season's price x report season's yield | 83.3 | the outcome's prices, nothing of its yields |
| report season's price x next season's yield | 27.5 | the outcome's yields, nothing of its prices |
| realized directions | 43.1 | the way the price and the yield went (stable within 5%) |
| directions LLM (qwen3.7-flash) calls most likely | 13.5 | LLM (qwen3.7-flash)'s most likely value of every price and yield change |
| directions Jev (jev-1.14) calls most likely | 55.7 | Jev (jev-1.14)'s most likely value of every price and yield change |
| directions Jev (jev-1.16) calls most likely | 51.1 | Jev (jev-1.16)'s most likely value of every price and yield change |
| directions clef-2 calls most likely | 24.4 | clef-2's most likely value of every price and yield change |

## Reproduce

```bash
cd DeLLMa
.venv/bin/dellma rules \
  --domain agriculture-2021 --llm qwen3.7-flash --jev jev-1.14,jev-1.16,clef-2 --markdown
```
