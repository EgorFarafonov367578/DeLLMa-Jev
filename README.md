# DeLLMa и модель решений: кто должен прогнозировать состояния

Практика ИТМО в AIRI, проект «LLM: Agent Uncertainty». Автор: Егор Фарафонов.

**Вопрос исследования.** В [DeLLMa](https://dellma.github.io) (ICLR 2025) вероятности будущих значений скрытых факторов оценивает LLM — словами «likely» / «unlikely». Что изменится, если этот единственный шаг отдать модели решений (Jev, TypeSafe AI) или просто равномерному распределению, и помогает ли это принимать лучшие решения?

## С чего начать

| Где | Что |
|---|---|
| [`Notes/`](Notes/) | изложение работы на русском (хранилище Obsidian). Начать с `Notes/DeLLMa/DeLLMa — хаб.md`: идея и новизна, итог в одной таблице, что показывают контролы, границы, открытые вопросы. Заметки об отдельных экспериментах — в `Notes/DeLLMa/Эксперименты/` |
| [`reports/`](reports/) | таблицы, на которые ссылаются заметки, и обзор бенчмарков. В конце каждой таблицы — команда, которая её пересоздаёт |
| [`research_notes/`](research_notes/) | обзор бенчмарков и источников данных со многими независимыми исходами (1.11.2026) |
| [`DeLLMa/`](DeLLMa/) | код: пере-реализация DeLLMa, проверенная против кода авторов, Jev на шаге прогноза, контролы, команды анализа. Описание — в [`DeLLMa/README.md`](DeLLMa/README.md) |

## Содержание Notes

Ссылки внутри заметок — в формате Obsidian (`[[…]]`); на GitHub они не нажимаются, поэтому оглавление продублировано здесь.

- [DeLLMa — хаб](<Notes/DeLLMa/DeLLMa — хаб.md>) — с чего начать

**Эксперименты**

- [2026-10-11 Mistral Small 3.2 — Zero-shot, CoT и Pairs](<Notes/DeLLMa/Эксперименты/2026-10-11 Mistral Small 3.2 — Zero-shot, CoT и Pairs.md>) — воспроизведение на Mistral: Pairs 24.2%
- [2026-10-11 qwen3.7-flash — Zero-shot и Pairs](<Notes/DeLLMa/Эксперименты/2026-10-11 qwen3.7-flash — Zero-shot и Pairs.md>) — воспроизведение на qwen3.7-flash: Pairs 43.3%
- [2026-10-24 Jev — zero-shot](<Notes/DeLLMa/Эксперименты/2026-10-24 Jev — zero-shot.md>) — Jev без рамки DeLLMa: 44.2%
- [2026-11-01 CoT-Jev — Stocks](<Notes/DeLLMa/Эксперименты/2026-11-01 CoT-Jev — Stocks.md>) — на акциях метод развалился и почему
- [2026-11-01 CoT-Jev](<Notes/DeLLMa/Эксперименты/2026-11-01 CoT-Jev.md>) — рассуждает LLM, решает Jev: 50.0%
- [2026-11-02 deepseek-v4-flash — Jev на шагах DeLLMa](<Notes/DeLLMa/Эксперименты/2026-11-02 deepseek-v4-flash — Jev на шагах DeLLMa.md>) — Jev на шагах DeLLMa и число сэмплов (deepseek)
- [2026-11-09 Три прогнозиста — LLM, Jev и равномерный](<Notes/DeLLMa/Эксперименты/2026-11-09 Три прогнозиста — LLM, Jev и равномерный.md>) — **основной результат**: LLM 43.3% → равномерный 69.2% → Jev-1.14 78.3%
- [2026-11-13 Прогноз состояний против случившегося](<Notes/DeLLMa/Эксперименты/2026-11-13 Прогноз состояний против случившегося.md>) — качество прогноза на случившемся исходе
- [2026-11-29 Акции — три прогнозиста](<Notes/DeLLMa/Эксперименты/2026-11-29 Акции — три прогнозиста.md>) — второй домен: эффекта нет
- [2026-11-30 Фиксированная таблица полезности](<Notes/DeLLMa/Эксперименты/2026-11-30 Фиксированная таблица полезности.md>) — меняются только вероятности: веса Jev не помогают
- [2026-12-19 Контролы прогноза — оракул, перестановки, другие модели, seeds](<Notes/DeLLMa/Эксперименты/2026-12-19 Контролы прогноза — оракул, перестановки, другие модели, seeds.md>) — оракул, перестановки, другие модели, seeds, персик
- [2026-12-20 Что решает таблица, а что веса](<Notes/DeLLMa/Эксперименты/2026-12-20 Что решает таблица, а что веса.md>) — прогноз действует через таблицу, а не через веса

**Справка**

- [Статья DeLLMa (ICLR 2025)](<Notes/DeLLMa/Статья DeLLMa (ICLR 2025).md>)
- [Изменения в коде](<Notes/DeLLMa/Изменения в коде.md>)
- [Как запускать](<Notes/DeLLMa/Как запускать.md>)
- [Гипотезы и идеи улучшения](<Notes/DeLLMa/Гипотезы и идеи улучшения.md>)
- [Рефакторинг — обзор](<Notes/DeLLMa/Рефакторинг/Рефакторинг — обзор.md>)
- [Архитектура нового кода](<Notes/DeLLMa/Рефакторинг/Архитектура нового кода.md>)
- [Проверка эквивалентности](<Notes/DeLLMa/Рефакторинг/Проверка эквивалентности.md>)
- [Ход рефакторинга](<Notes/DeLLMa/Рефакторинг/Ход рефакторинга.md>)
- [План](<Notes/План.md>)

**Таблицы** (`reports/`; в конце каждой таблицы — команда, последняя ссылка — обзор бенчмарков, текст без команды)

- [decisions-agriculture-2021-deepseek-v4-flash](reports/controls/decisions-agriculture-2021-deepseek-v4-flash.md)
- [decisions-agriculture-2021-qwen3.7-flash-jev-versions](reports/controls/decisions-agriculture-2021-qwen3.7-flash-jev-versions.md)
- [decisions-agriculture-2021-qwen3.7-flash-seed0](reports/controls/decisions-agriculture-2021-qwen3.7-flash-seed0.md)
- [rules-agriculture-2021](reports/controls/rules-agriculture-2021.md)
- [seeds-agriculture-2021-qwen3.7-flash](reports/controls/seeds-agriculture-2021-qwen3.7-flash.md)
- [weighing-agriculture-2021-deepseek-v4-flash](reports/controls/weighing-agriculture-2021-deepseek-v4-flash.md)
- [weighing-agriculture-2021-qwen3.7-flash-top1](reports/controls/weighing-agriculture-2021-qwen3.7-flash-top1.md)
- [weighing-agriculture-2021-qwen3.7-flash](reports/controls/weighing-agriculture-2021-qwen3.7-flash.md)
- [agriculture-2021-deepseek-v4-flash](reports/exploratory/agriculture-2021-deepseek-v4-flash.md)
- [agriculture-2021-qwen3.7-flash-jev](reports/exploratory/agriculture-2021-qwen3.7-flash-jev.md)
- [stocks-2023-12-deepseek-v4-flash](reports/exploratory/stocks-2023-12-deepseek-v4-flash.md)
- [agriculture-2021-grid-qwen3.7-flash-full-forecast](reports/forecasting/agriculture-2021-grid-qwen3.7-flash-full-forecast.md)
- [agriculture-2021-grid10-qwen3.7-flash-full-forecast](reports/forecasting/agriculture-2021-grid10-qwen3.7-flash-full-forecast.md)
- [agriculture-2021-qwen3.7-flash-full-forecast-regenerated-2026-11-13](reports/forecasting/agriculture-2021-qwen3.7-flash-full-forecast-regenerated-2026-11-13.md)
- [agriculture-2021-qwen3.7-flash-full-forecast](reports/forecasting/agriculture-2021-qwen3.7-flash-full-forecast.md)
- [decisions-agriculture-2021-qwen3.7-flash](reports/main/decisions-agriculture-2021-qwen3.7-flash.md)
- [decisions-stocks-2023-12-qwen3.7-flash](reports/main/decisions-stocks-2023-12-qwen3.7-flash.md)
- [fixed-utility-agriculture-2021-qwen3.7-flash](reports/main/fixed-utility-agriculture-2021-qwen3.7-flash.md)
- [Бенчмарки решений при неопределённости](reports/%D0%91%D0%B5%D0%BD%D1%87%D0%BC%D0%B0%D1%80%D0%BA%D0%B8%20%D1%80%D0%B5%D1%88%D0%B5%D0%BD%D0%B8%D0%B9%20%D0%BF%D1%80%D0%B8%20%D0%BD%D0%B5%D0%BE%D0%BF%D1%80%D0%B5%D0%B4%D0%B5%D0%BB%D1%91%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D0%B8.md)

## Результат в трёх строках
Agriculture-2021 (120 задач), qwen3.7-flash упорядочивает пары; точность DeLLMa-Pairs.

1. **Вербальный прогноз LLM вредит.** Равномерный прогноз вместо него поднимает точность с 43.3% до 69.7%.
2. **Jev-1.14 в роли прогнозиста даёт 75.0 ± 3.8%** за три seeds и решения, которые вдвое чаще совпадают от seed к seed (77% задач против 50%). При этом как прогноз он не лучше LLM (Brier 0.745 против 0.716), а весь выигрыш приходится на 63 задачи с персиком: без него Jev-1.14 и равномерный прогноз равны (57%).
3. **Прогноз действует через то, какие ситуации достаются LLM на ранжирование, а не через веса ожидаемой полезности:** на фиксированной таблице вероятности Jev дают 52.5%, а таблица Jev под равномерными весами — 70.8% против 75.8% у равномерной.

Границы: один бенчмарк, 120 зависимых задач и одна реализация исхода; на акциях все три прогнозиста на уровне случайного выбора; вторая decisions-модель (clef-2) и Jev-1.16 преимущества не дают; прогноз той же остроты, но правый (оракул), решает хуже равномерного — 40.6%. Подробно и с интервалами — разделы «Что показывают контролы» и «Границы» в хабе.

## Воспроизведение
```bash
cd DeLLMa
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/pytest -m "not legacy"         # 127 тестов, ~25 с, без API
```
- Ключ нужен только платным прогонам: `echo "LLM_API_KEY=..." > DeLLMa/.env`.
- Кэш прогнозов лежит в `DeLLMa/artifacts/` и входит в репозиторий. По нему без API воспроизводятся прогноз против случившегося исхода (`dellma forecast-table`) и правила без LLM (`dellma rules`).
- Остальные таблицы читают сохранённые прогоны (`DeLLMa/runs/`, 2,4 ГБ, не в репозитории). На свежей копии их нужно повторить (платно; команды — в заметках; один прогон на агрокультуре — около 1200 вызовов и 46–56 ₽ на qwen3.7-flash) либо запросить папку `runs/` у автора. Команда каждой таблицы записана в конце её файла.
- Ответы LLM не сидируются: повторный платный прогон даёт другие ответы, выборка ситуаций при том же `--seed` — ту же.
