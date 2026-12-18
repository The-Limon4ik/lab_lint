# Отчёт по лабораторной работе №7: «Статический анализ и линтеры»

**Репозиторий:** https://github.com/<USER>/lint-lab-<фамилия>  <!-- ЗАМЕНИТЬ -->

## 1. Baseline («снимок до»)

Файлы: `reports/ruff-baseline.txt`, `reports/mypy-baseline.txt`, `reports/bandit-baseline.txt`
(доп.: `ruff-baseline.sarif`, `mypy-strict-baseline.txt`, `bandit-baseline-all-levels.txt`).

| Инструмент | Результат до исправлений | Преобладающие категории |
|---|---|---|
| ruff check | **21** замечание (7 авто-исправимых) | W292 ×4, RET504 ×2, F401 ×2, остальные по 1; из них 4 security (S105, S307, S311, S324) |
| ruff format --check | **4 файла** требуют форматирования | отсутствие перевода строки в конце, стиль |
| mypy src (config из starter, `strict=false`) | **0** ошибок | — (mypy не проверяет тела функций без аннотаций) |
| mypy src --strict (справочно) | **9** ошибок | все `no-untyped-def` |
| bandit -ll | **2** (1 High, 1 Medium) | B324 (md5), B307 (eval) |
| bandit (все уровни, справочно) | **4** | + B105 (пароль), B311 (random), оба Low |

Перед baseline пришлось исправить только инфраструктуру: файл `tests/test_legacy_module.py.py`
переименован в `tests/test_legacy_module.py` — с двойным расширением pytest не мог его импортировать
(`ModuleNotFoundError`), поэтому `pytest -q` не проходил. Код в `src/` не менялся.

## 2. Классификация проблем

| № | Файл:строка (до) | Инструмент | Правило | Описание | Категория | Решение |
|---|---|---|---|---|---|---|
| 1 | src/__init__.py:1 | ruff | W292 | Нет перевода строки в конце файла | Стиль | Исправить |
| 2 | legacy_module.py:6 | ruff | I001 | Импорты не отсортированы | Стиль | Исправить |
| 3 | legacy_module.py:7 | ruff | F401 | Неиспользуемый импорт `sys` | Стиль | Исправить |
| 4 | legacy_module.py:11 | ruff | F401 | Неиспользуемый импорт `typing.Optional` | Стиль | Исправить |
| 5 | legacy_module.py:14 | ruff / bandit | S105 / B105 | Пароль администратора в коде | Безопасность | Исправить (env) |
| 6 | legacy_module.py:17 | ruff | B006 | Мутабельный аргумент по умолчанию `items=[]` | Баг | Исправить |
| 7 | legacy_module.py:19 | ruff | E711 | `price == None` | Баг | Исправить (`is None`) |
| 8 | legacy_module.py:25 | ruff | RET504 | Лишнее присваивание `result` перед return | Стиль | Исправить |
| 9 | legacy_module.py:32 | ruff | RET504 | Лишнее присваивание `data` перед return | Стиль | Исправить |
| 10 | legacy_module.py:33 | ruff | E722 | Голый `except:` | Баг | Исправить (`OSError`, `JSONDecodeError`) |
| 11 | legacy_module.py:39 | ruff | SIM103 | `if cond: return True / return False` | Стиль | Исправить |
| 12 | legacy_module.py:46 | ruff / bandit | S307 / B307 | `eval` пользовательского ввода | Безопасность | Исправить (`ast.literal_eval`) |
| 13 | legacy_module.py:50 | ruff | E721 | `type(data) == str` | Баг | Исправить (`isinstance`) |
| 14 | legacy_module.py:52 | ruff / bandit | S324 / B324 | MD5 | Безопасность | Исправить (SHA-256) |
| 15 | legacy_module.py:57 | ruff | B007 | Неиспользуемая переменная цикла `dirs` | Стиль | Исправить (`_dirs`) |
| 16 | legacy_module.py:65 | ruff / bandit | S311 / B311 | `random.choice` не для криптографии | Ложное срабатывание | Подавить с обоснованием |
| 17 | legacy_module.py:69 | ruff | SIM102 | Вложенные `if`; проверка `data is not None` после `len(data)` — мёртвая | Баг / стиль | Исправить |
| 18 | legacy_module.py:80 | ruff | F841 | Неиспользуемая переменная `unused` | Баг (мёртвый код) | Исправить |
| 19 | legacy_module.py:81 | ruff | W292 | Нет перевода строки в конце файла | Стиль | Исправить |
| 20 | tests/__init__.py:1 | ruff | W292 | Нет перевода строки в конце файла | Стиль | Исправить |
| 21 | tests/test_legacy_module.py:24 | ruff | W292 | Нет перевода строки в конце файла | Стиль | Исправить |
| 22 | legacy_module.py:17–75 | mypy --strict | no-untyped-def ×9 | Нет аннотаций типов у всех функций | Типы | Исправить |
| 23 | legacy_module.py:75–81 | ручной разбор | — | `long_function`: лишняя переменная `message`, «мёртвый» код | Стиль | Исправить (упростить) |
| 24 | legacy_module.py:21 (новое правило) | ruff | PLR2004 | Магическое число `100` | Стиль | Исправить (константа `MAX_DISCOUNT`) |
| 25 | docstring/комментарии | ruff | RUF002/003 | Кириллица «похожа» на латиницу | Ложное срабатывание | Отключить в конфиге |
| 26 | после правки, legacy_module.py:17 | ruff / bandit | S105 / B105 | Константа с именем `PASSWORD_ENV_VAR` — это имя переменной, не пароль | Ложное срабатывание | Подавить с обоснованием |

## 3. Список исправлений

- Удалены `sys`, `Optional`; импорты отсортированы; добавлены переводы строки (ruff format).
- Пароль убран из кода: читается из переменной окружения `ADMIN_PASSWORD`, сравнение через `hmac.compare_digest`; если переменная не задана — вход запрещён (безопасное поведение по умолчанию).
- `eval` заменён на `ast.literal_eval` — разбирает только литералы, не выполняет код.
- `except:` → `except (OSError, json.JSONDecodeError)`; добавлен `encoding="utf-8"`.
- `== None` → `is None`; `type(x) == str` → `isinstance`.
- `items=[]` → `items: list[float] | None = None` (список больше не общий между вызовами).
- MD5 → SHA-256 (тест подправлен: ожидаемое значение теперь считается через `hashlib.sha256`).
- Добавлены type hints для всех функций; `long_function` упрощена (удалены мёртвая переменная и лишняя переменная `message`).
- `process`: мёртвая проверка `data is not None` заменена на `if not data: return []`. **Изменение поведения:** `process(None)` раньше падал с `TypeError`, теперь возвращает `[]`.
- Тесты расширены с 4 до 15 (покрыты новые ветки: пароль из env, `ValueError`, пустой конфиг, битый JSON и т. д.).

## 4. Diff «до/после» (ключевые места)

Полный diff: `reports/diff-legacy_module.patch`.

```diff
-ADMIN_PASSWORD = "SuperSecret123"
+PASSWORD_ENV_VAR = "ADMIN_PASSWORD"  # noqa: S105  # nosec B105 - имя переменной, не пароль
...
-def authenticate(user, password):
-    if password == ADMIN_PASSWORD:
-        return True
-    return False
+def authenticate(user: str, password: str) -> bool:
+    expected = os.environ.get(PASSWORD_ENV_VAR)
+    if not expected:
+        return False
+    return hmac.compare_digest(password.encode(), expected.encode())
```
```diff
-    value = input(prompt)
-    return eval(value)
+    value = input(prompt)
+    return ast.literal_eval(value)
```
```diff
-def calculate_discount(price, discount=0, items=[]):
-    if price == None:
+def calculate_discount(price: float | None, discount: float = 0,
+                       items: list[float] | None = None) -> float:
+    if price is None:
```
```diff
-    if type(data) == str:
+    if isinstance(data, str):
         data = data.encode()
-    return hashlib.md5(data).hexdigest()
+    return hashlib.sha256(data).hexdigest()
```
```diff
-    except:
-        return {}
+    except (OSError, json.JSONDecodeError):
+        return {}
```

## 5. Вывод инструментов до и после

| Инструмент | До | После |
|---|---|---|
| ruff check | 21 ошибка | `All checks passed!` |
| ruff format --check | 4 файла | `4 files already formatted` |
| mypy src | 0 (strict=false) / 9 (strict) | `Success: no issues found in 2 source files` (с strict-режимом) |
| bandit -ll | 2 (High + Medium) | `No issues identified` |
| pytest -q | 4 passed (после переименования файла) | 15 passed |

Полные выводы: `reports/*-baseline.txt` и `reports/*-after.txt`; SARIF: `reports/ruff-baseline.sarif`, `reports/ruff-after.sarif`.

## 6. Конфигурация

**ruff** (`pyproject.toml`): к базовому набору `E,F,W,I,B,UP,S,SIM,C4,RET` добавлены 4 семейства:
`PL` (pylint: магические числа, число аргументов, сложность), `RUF` (специфичные правила ruff, в т. ч. неиспользуемые `noqa`),
`N` (именование), `PT` (стиль pytest). На исходном коде они нашли ещё 10 замечаний (9 × RUF002 и 1 × PLR2004);
после рефакторинга сборка зелёная.

**per-file-ignores:** `tests/*` → `S101`, потому что `assert` — основной способ проверки в pytest (пояснение в комментарии рядом).

**Глобальный ignore:** `RUF001–RUF003` — код и комментарии на русском, кириллические буквы (а, е, о, р, с, х) визуально совпадают с латинскими,
правило даёт 9 срабатываний на корректных docstring и не находит реальных ошибок.

**mypy:** режим strict включён только для `src/`: `mypy` не разрешает ключ `strict` внутри `[[tool.mypy.overrides]]`,
поэтому в override для `module = ["src", "src.*"]` явно перечислены все флаги, которые включает `--strict`
(`disallow_untyped_defs`, `disallow_any_generics`, `warn_return_any`, `no_implicit_reexport` и др.). Проверено: добавление
неаннотированной функции в `src/` даёт `no-untyped-def`, `mypy src --strict` проходит. Типы исправлены, а не отключены.

## 7. Подавленные предупреждения (ложные срабатывания)

| Где | Код | Обоснование | Что будет без подавления |
|---|---|---|---|
| `pick_random` | `# noqa: S311  # nosec B311` | Выбор случайного элемента для не-криптографических целей; для паролей/токенов нужен `secrets`, здесь он не нужен | CI падает на правильном коде; разработчики привыкают игнорировать S311 или отключают правило целиком |
| `PASSWORD_ENV_VAR = "ADMIN_PASSWORD"` | `# noqa: S105  # nosec B105` | Правило срабатывает по имени переменной (содержит PASSWORD); значение — имя переменной окружения, а не секрет | Тот же эффект; снова придётся хардкодить обход |
| Глобально: RUF001–003 | `ignore` в pyproject | см. п. 6 | 9 предупреждений на русском тексте |

Подавления сделаны **точечно** (на одной строке, с кодом правила и пояснением), а не файловым игнором.

## 8. CI

- Workflow `.github/workflows/lint.yml` без изменений: ruff check, ruff format --check, mypy src, bandit -r src -ll, pytest.
- В README добавлен бейдж (подставить `<USER>/<REPO>`).
- **Красный пайплайн:** коммит с `import sys` в `src/__init__.py`.
  Локальная репетиция: `reports/ci-red-simulation.txt` (ruff: `F401 sys imported but unused`, exit code 1).
  Скриншот: `[ВСТАВИТЬ СКРИНШОТ КРАСНОГО CI]`
- **Зелёный пайплайн:** коммит, удаляющий лишний импорт.
  Скриншот: `[ВСТАВИТЬ СКРИНШОТ ЗЕЛЁНОГО CI]`

## 9. Дополнительно (+баллы)

- `.pre-commit-config.yaml` с ruff, ruff-format, mypy, bandit.
- `ruff format` применён ко всему проекту.
- Отчёты ruff в формате SARIF (`reports/*.sarif`).

## 10. Выводы

- **Ловят линтеры:** неиспользуемый код и импорты, `== None`, голый `except`, мутабельные значения по умолчанию, `eval`, MD5, хардкод пароля, отсутствие аннотаций (mypy strict).
- **Только тесты/ревью:** корректность формулы скидки, смысл «неверного пароля» и обработки пустого ввода, правильность бизнес-логики. Например, `process(None)` линтеры не пометили: мёртвую проверку нашёл только ручной разбор (SIM102 указал лишь на вложенность).
- **Ложные срабатывания:** S311/B311 на `random.choice`, S105/B105 на имени переменной окружения, RUF001–003 на кириллице.
- **Урок про mypy:** с `strict=false` mypy показал 0 ошибок, потому что не проверяет тела неаннотированных функций; «зелёный» результат не означает «код безопасен по типам».

## 11. Ответы на контрольные вопросы

1. **Линтер vs статический анализатор.** Линтер проверяет стиль и простые подозрительные конструкции, анализатор ищет более глубокие дефекты (типы, потоки данных, безопасность). Граница размыта.
2. **eval — безопасность.** `eval` выполняет произвольный код, поэтому пользовательский ввод превращается в удалённое выполнение кода (CWE-78/95), а не просто «плохой стиль».
3. **`# noqa`.** Подавляет предупреждение линтера на строке. Уместно для подтверждённого ложного срабатывания, с кодом правила и обоснованием.
4. **mypy --strict может ломать сборку.** Он требует аннотаций везде и запрещает неявный `Any`. Это стоит воспринимать как список реальных пробелов в типах, а не отключать режим.
5. **Что не находит.** Ошибки бизнес-логики, неверные формулы, проблемы производительности и конкурентности во время выполнения, неверные требования.
6. **Baseline.** Нужен, чтобы измерить эффект от исправлений и отделить старые проблемы от новых.
7. **Мутабельный аргумент по умолчанию.** Объект создаётся один раз при определении функции и разделяется между вызовами, поэтому состояние «утекает» между ними.
8. **Голый `except:`.** Перехватывает всё, включая `KeyboardInterrupt` и `SystemExit`, и скрывает реальные ошибки.
