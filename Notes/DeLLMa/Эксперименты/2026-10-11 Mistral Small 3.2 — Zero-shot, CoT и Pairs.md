---
tags: [dellma, experiment, mistral]
date: 2026-10-11
model: mistralai/mistral-small-3.2-24b-instruct
provider: DeepInfra
dataset: agriculture
problems: 120
---
# Mistral Small 3.2 (24B) — Zero-shot, CoT и DeLLMa-Pairs, Agriculture (120 задач)

Хаб: [[DeLLMa — хаб]] · Сравнить с: [[2026-10-11 qwen3.7-flash — Zero-shot и Pairs]]
Источник цифр: вывод `evaluate_dellma.py` после запуска пользователем; 2026-10-11 перепроверено повторной оценкой тех же ответов — совпало. Цифры Pairs/Top1 — **после дозапроса** 27 ответов, потерянных из-за сбоя провайдера (см. ниже).

## Запуск
Промпты — оригинальные из статьи. Саммари и прогноз состояний — от Mistral (`fruit-sept-2021.mistral.json`, `farmer_2021_states.mistral.json`). Seed 0. Результаты: `results_mistral/`.
```bash
export LLM_MODEL=mistralai/mistral-small-3.2-24b-instruct LLM_PROVIDER=DeepInfra LLM_CACHE_TAG=mistral
.venv/bin/python main.py --dellma_mode zero-shot --results_path results_mistral
.venv/bin/python main.py --dellma_mode cot --results_path results_mistral
.venv/bin/python main.py --dellma_mode rank-minibatch --sample_size 64 --minibatch_size 32 --overlap_pct 0.25 --results_path results_mistral
.venv/bin/python evaluate_dellma.py --pref_enum_mode zero-shot --results_path results_mistral
.venv/bin/python evaluate_dellma.py --pref_enum_mode cot --results_path results_mistral
.venv/bin/python evaluate_dellma.py --pref_enum_mode rank-minibatch --sample_size 64 --minibatch_size 32 --overlap_pct 0.25 --alpha 2e-3 --results_path results_mistral
```

## Accuracy, % (по числу фруктов)
| Метод | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility |
|---|---|---|---|---|---|---|---|---|
| Zero-shot | 71.4 | 45.7 | 28.6 | 14.3 | 0.0 | 0.0 | **36.7** | 83.0 |
| Chain-of-Thought | 66.7 | 54.3 | 40.0 | 14.3 | 14.3 | 0.0 | **42.5** | 80.5 |
| DeLLMa-Pairs | 38.1 | 37.1 | 14.3 | 14.3 | 0.0 | 0.0 | **24.2** | 75.5 |
| DeLLMa-Top1 (те же ответы, `--mode top1 --alpha 1e-3`) | 42.9 | 20.0 | 5.7 | 9.5 | 0.0 | 0.0 | 16.7 | 77.3 |
| *Случайный выбор* | 50 | 33.3 | 25 | 20 | 16.7 | 14.3 | ≈30.4 | |
| *qwen3.7-flash: Zero-shot / CoT / Pairs* | | | | | | | 32.5 / 43.3 / 43.3 | 84.5 / 79.9 / 78.5 |
| *Статья, GPT-4 (Fig. 2): Zero-shot / CoT / Pairs* | | | | | | | 28.3 / 30.8 / 70.8 | 82.3 / 80.0 / 95.1 |

## Кратко
- Лучший метод у Mistral — **CoT (42.5%)**, затем zero-shot (36.7%).
- **DeLLMa-Pairs (24.2%) и Top1 (16.7%) ниже случайного выбора (≈30.4%)** и хуже всех baselines, в том числе по normalized utility. На 2 фруктах Pairs 38.1% при случайных 50%.
- Baselines Mistral (Zero-shot 36.7%, CoT 42.5%) выше, чем у GPT-4 из статьи (28.3%, 30.8%); DeLLMa-Pairs у GPT-4 — 70.8%. *(Конец этого пункта был потерян при записи заметки; строка восстановлена 2026-12-20 по цифрам таблицы выше.)*

## Качество ответов (Pairs)
- 1174 минибатча (после дозапроса): 849 корректных перестановок 1..32, 324 с дубликатами/пропусками, 1 пустой (JSON модели не распарсился за 3 попытки — `apple-grape-lemon-peach/response_9.json`).
- **Сбой провайдера и дозапрос.** В первом прогоне на ~92–95 % провайдер массово возвращал пустые ответы (`'NoneType' object is not subscriptable`, `0 chars`); 27 ответов сохранились как `""`, в основном в задачах из 6 фруктов (в `apple-avocado-grape-lemon-peach-pear` — 14 из 16 минибатчей). Эти файлы удалены и перезапрошены (те же промпты, seed 0): все 27 получены.
- Итог дозапроса: **accuracy не изменилась ни в одном размере** (Pairs 24.2%, Top1 16.7%; на 6 фруктах по-прежнему 0%). Изменилась только normalized utility: Pairs 75.7 → 75.5, Top1 76.6 → 77.3 (за счёт 6 фруктов). Значит, сбой на выводы не повлиял.
- Zero-shot и CoT: все 120 ответов с полем `decision`, пустых нет.
- Дозапрос делается так: удалить файлы с пустым ответом, и повторить ту же команду `main.py` для Pairs — resume перезапросит только их (~27 вызовов). *(Фраза стояла отдельно, потеряв начало; 2026-12-20 присоединена сюда.)*

## Стоимость
- Все три метода: 1729 вызовов (с перезапросами), **108.3 кредита**; 8 вызовов упёрлись в лимит 4096 токенов.
- Дозапрос пустых ответов: 27 вызовов, **2.9 кредита**.
По `usage.jsonl`.
