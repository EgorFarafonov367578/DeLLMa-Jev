---
tags: [dellma, experiment, jev]
date: 2026-10-24
model: typesafe/jev-1.13
provider: routerai (decisions API)
dataset: agriculture
problems: 120
---
# Jev — zero-shot, Agriculture (120 задач)

Хаб: [[DeLLMa — хаб]] · Сравнить с: [[2026-10-11 qwen3.7-flash — Zero-shot и Pairs]]
Источник цифр: `dellma report` по прогонам `runs/agriculture-2021/qwen3.7-flash/{zero-shot,jev-zero-shot,cot,dellma}`, 2026-10-24. Таблица сохранена в `reports/exploratory/agriculture-2021-qwen3.7-flash-jev.md`.

## Запуск
Jev получает то же, что LLM в zero-shot: контекст (саммари отчёта USDA от qwen3.7-flash и статистика 2021), цель и список действий. Вопрос один, `choice`: «Which of the actions above should I take to best achieve my goal?», варианты — метки действий. Выбирается действие с наибольшей вероятностью. LLM не вызывалась: от qwen взято только готовое саммари из `artifacts/agriculture-2021/qwen3.7-flash/`.
```bash
.venv/bin/dellma run -d agriculture-2021 -l qwen3.7-flash -m jev-zero-shot
```
120 запросов к Jev, 17 с. Стоимость не измерена: запросы Jev не пишутся в `transcript.jsonl`. Оценка по длине промптов — около 0.8 ₽.

## Accuracy, % (по числу фруктов)
| Метод | 2 | 3 | 4 | 5 | 6 | 7 | All | Norm. utility |
|---|---|---|---|---|---|---|---|---|
| **Jev zero-shot** | 71.4 | 57.1 | 37.1 | 23.8 | 0.0 | 0.0 | **44.2** | **89.6** |
| qwen3.7-flash zero-shot | 76.2 | 40.0 | 20.0 | 9.5 | 0.0 | 0.0 | 32.5 | 84.5 |
| qwen3.7-flash CoT | 57.1 | 60.0 | 37.1 | 23.8 | 14.3 | 0.0 | 43.3 | 79.9 |
| qwen3.7-flash DeLLMa-Pairs | 28.6 | 51.4 | 54.3 | 23.8 | 57.1 | 0.0 | 43.3 | 78.5 |
| qwen3.7-flash DeLLMa-Top1 | 19.0 | 45.7 | 42.9 | 14.3 | 42.9 | 0.0 | 34.2 | 75.7 |
| *Случайный выбор* | 50 | 33.3 | 25 | 20 | 16.7 | 14.3 | ≈30.4 | |

## Кратко
- Jev zero-shot по accuracy (44.2%) на уровне лучших методов qwen (CoT и Pairs, 43.3%), а по normalized utility лучше всех (89.6).
- В 89 задачах из 120 Jev выбрал то же, что qwen zero-shot.
- Оба чаще всего выбирают авокадо (58 раз), хотя оптимален он лишь в 15 задачах. Разница — в персике: Jev выбрал его 27 раз, qwen 16. Персик оптимален в 63 задачах из 120.
- Jev не очень уверен: медиана вероятности выбранного действия 0.60, минимум 0.33. Ничьих нет.

## Оговорки
- Один прогон, одна формулировка вопроса. Как ответ Jev зависит от формулировки, не проверялось.
- Контекст — саммари qwen, то есть Jev и qwen видят одно и то же. С саммари другой модели результат может быть другим.
- Возможна утечка: Jev — модель 2026 года, а ответ — урожай и цены 2022 года.
