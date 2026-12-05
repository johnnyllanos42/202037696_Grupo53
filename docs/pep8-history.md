# PEP 8 history log

Branch `main` up to `e0270d3` (2026-12-05), 47 commits, oldest first. Each commit's tree is checked with `flake8 --isolated --max-line-length=79`, the same rule for every commit, so counts are comparable.

Regenerate with `python tools/pep8_history.py`.

## Summary

| # | Commit | Date | Subject | Total | By code | Change |
|---|--------|------|---------|------:|---------|-------:|
| 1 | `a85d255` | 2026-12-02 | Initial commit | 0 | - |  |
| 2 | `911c7f3` | 2026-12-05 | feat(tareas): crear paquete para los scripts de las tareas | 0 | - | +0 |
| 3 | `4b0c32a` | 2026-12-05 | feat(tarea1): agregar verificación de presión del transductor | 3 | E302×1, E305×1, W292×1 | +3 |
| 4 | `09acf07` | 2026-12-05 | feat(tarea2): agregar simulador del actuador de autoclave | 26 | E302×1, E305×1, E501×23, W292×1 | +23 |
| 5 | `8e402f6` | 2026-12-05 | feat(tarea3): agregar consulta de registros del BME680 | 27 | E302×1, E305×1, E501×23, W292×2 | +1 |
| 6 | `684a6ee` | 2026-12-05 | feat(tarea4): agregar detección de sobrecorriente en subestación | 29 | E302×1, E305×2, E501×23, W292×3 | +2 |
| 7 | `3ddb344` | 2026-12-05 | *Merge pull request #10 from johnnyllanos42/feat/1-integrar-tareas-atomico* | 29 | E302×1, E305×2, E501×23, W292×3 | +0 |
| 8 | `4758fbb` | 2026-12-05 | style(tarea1): corregir espaciado según PEP 8 | 26 | E305×1, E501×23, W292×2 | -3 |
| 9 | `c187f95` | 2026-12-05 | *Merge pull request #11 from johnnyllanos42/fix/2-pep8-tarea1* | 26 | E305×1, E501×23, W292×2 | +0 |
| 10 | `3d722da` | 2026-12-05 | style(tarea2): ajustar líneas a 79 caracteres según PEP 8 | 3 | E305×1, W292×2 | -23 |
| 11 | `c4b4744` | 2026-12-05 | docs(tarea2): actualizar el comando de ejecución en el docstring | 3 | E305×1, W292×2 | +0 |
| 12 | `beea4e6` | 2026-12-05 | *Merge pull request #12 from johnnyllanos42/fix/3-pep8-tarea2* | 3 | E305×1, W292×2 | +0 |
| 13 | `c0ede0a` | 2026-12-05 | style(tarea3): agregar salto de línea al final del archivo | 2 | E305×1, W292×1 | -1 |
| 14 | `07b671f` | 2026-12-05 | refactor(tarea3): nombrar constantes de módulo en mayúsculas | 2 | E305×1, W292×1 | +0 |
| 15 | `2a40004` | 2026-12-05 | docs(tarea3): documentar print_register | 2 | E305×1, W292×1 | +0 |
| 16 | `5bb6ed6` | 2026-12-05 | *Merge pull request #13 from johnnyllanos42/fix/4-pep8-tarea3* | 2 | E305×1, W292×1 | +0 |
| 17 | `d01f65a` | 2026-12-05 | style(tarea4): corregir espaciado según PEP 8 | 0 | - | -2 |
| 18 | `db38d39` | 2026-12-05 | *Merge pull request #14 from johnnyllanos42/fix/5-pep8-tarea4* | 0 | - | +0 |
| 19 | `bcadf70` | 2026-12-05 | refactor(tarea1): mover la ejecución a main() | 0 | - | +0 |
| 20 | `bdec78e` | 2026-12-05 | refactor(tarea4): mover la ejecución a main() | 0 | - | +0 |
| 21 | `c97dbae` | 2026-12-05 | feat: agregar main.py como entrypoint de las tareas | 0 | - | +0 |
| 22 | `d666b8b` | 2026-12-05 | *Merge pull request #15 from johnnyllanos42/feat/6-entrypoint* | 0 | - | +0 |
| 23 | `8349b22` | 2026-12-05 | docs: agregar README con estructura, uso y flujo de trabajo | 0 | - | +0 |
| 24 | `3e1f3c8` | 2026-12-05 | *Merge pull request #16 from johnnyllanos42/docs/7-readme* | 0 | - | +0 |
| 25 | `0edb4b3` | 2026-12-05 | chore: agregar configuración de flake8 | 0 | - | +0 |
| 26 | `1125f04` | 2026-12-05 | ci: verificar PEP 8 con flake8 en cada push y PR a main | 0 | - | +0 |
| 27 | `2f8b1ff` | 2026-12-05 | docs: agregar el badge del workflow de PEP 8 al README | 0 | - | +0 |
| 28 | `60f9632` | 2026-12-05 | *Merge pull request #17 from johnnyllanos42/ci/8-flake8* | 0 | - | +0 |
| 29 | `3f844ae` | 2026-12-05 | feat(consola): agregar helper para forzar la salida en UTF-8 | 0 | - | +0 |
| 30 | `54e0eaf` | 2026-12-05 | fix(tarea1): forzar la salida en UTF-8 al ejecutar la tarea | 0 | - | +0 |
| 31 | `01fd1fd` | 2026-12-05 | fix(tarea2): forzar la salida en UTF-8 al ejecutar la tarea | 0 | - | +0 |
| 32 | `a7f26f5` | 2026-12-05 | fix(tarea3): forzar la salida en UTF-8 al ejecutar la tarea | 0 | - | +0 |
| 33 | `d1d5a50` | 2026-12-05 | fix(tarea4): forzar la salida en UTF-8 al ejecutar la tarea | 0 | - | +0 |
| 34 | `3488c10` | 2026-12-05 | refactor: usar el helper de consola en main.py | 0 | - | +0 |
| 35 | `bda6c29` | 2026-12-05 | docs: documentar el helper de consola y la ejecución directa | 0 | - | +0 |
| 36 | `82deeee` | 2026-12-05 | *Merge pull request #20 from johnnyllanos42/fix/18-salida-utf8* | 0 | - | +0 |
| 37 | `0371eb6` | 2026-12-05 | refactor: rename tareas package and modules to English | 0 | - | +0 |
| 38 | `50a763b` | 2026-12-05 | refactor(console): translate the UTF-8 output helper | 0 | - | +0 |
| 39 | `7ae4610` | 2026-12-05 | refactor(task1): translate identifiers and messages to English | 0 | - | +0 |
| 40 | `0b524b9` | 2026-12-05 | refactor(task4): translate identifiers and messages to English | 0 | - | +0 |
| 41 | `913c1f5` | 2026-12-05 | refactor(task2): translate identifiers, comments and messages to English | 0 | - | +0 |
| 42 | `4fcc2f4` | 2026-12-05 | docs(task3): add module and main() docstrings | 0 | - | +0 |
| 43 | `3e47d9c` | 2026-12-05 | docs(tasks): translate the package docstring | 0 | - | +0 |
| 44 | `0159e40` | 2026-12-05 | refactor: translate main.py entry point to English | 0 | - | +0 |
| 45 | `5559b32` | 2026-12-05 | ci: translate workflow step names to English | 0 | - | +0 |
| 46 | `fdd46ef` | 2026-12-05 | docs: translate README to English | 0 | - | +0 |
| 47 | `e0270d3` | 2026-12-05 | *Merge pull request #21 from johnnyllanos42/refactor/19-translate-english* | 0 | - | +0 |

## Introduced and fixed per commit

Compared against the first parent. Findings are matched by file, code and message, so moved lines do not count as changes. Merge commits are skipped.

### `4b0c32a` feat(tarea1): agregar verificación de presión del transductor

**Introduced** (3):

- `tareas/tarea1_escenario2.py` E302 expected 2 blank lines, found 1
- `tareas/tarea1_escenario2.py` E305 expected 2 blank lines after class or function definition, found 1
- `tareas/tarea1_escenario2.py` W292 no newline at end of file

### `09acf07` feat(tarea2): agregar simulador del actuador de autoclave

**Introduced** (23):

- `tareas/tarea2_escenario1.py` E501 line too long (80 > 79 characters) ×7
- `tareas/tarea2_escenario1.py` E501 line too long (81 > 79 characters) ×3
- `tareas/tarea2_escenario1.py` E501 line too long (82 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (83 > 79 characters) ×3
- `tareas/tarea2_escenario1.py` E501 line too long (84 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (89 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (91 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (92 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (93 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (95 > 79 characters)

### `8e402f6` feat(tarea3): agregar consulta de registros del BME680

**Introduced** (1):

- `tareas/tarea3_escenario1.py` W292 no newline at end of file

### `684a6ee` feat(tarea4): agregar detección de sobrecorriente en subestación

**Introduced** (2):

- `tareas/tarea4_escenario1.py` E305 expected 2 blank lines after class or function definition, found 1
- `tareas/tarea4_escenario1.py` W292 no newline at end of file

### `4758fbb` style(tarea1): corregir espaciado según PEP 8

**Fixed** (3):

- `tareas/tarea1_escenario2.py` E302 expected 2 blank lines, found 1
- `tareas/tarea1_escenario2.py` E305 expected 2 blank lines after class or function definition, found 1
- `tareas/tarea1_escenario2.py` W292 no newline at end of file

### `3d722da` style(tarea2): ajustar líneas a 79 caracteres según PEP 8

**Fixed** (23):

- `tareas/tarea2_escenario1.py` E501 line too long (80 > 79 characters) ×7
- `tareas/tarea2_escenario1.py` E501 line too long (81 > 79 characters) ×3
- `tareas/tarea2_escenario1.py` E501 line too long (82 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (83 > 79 characters) ×3
- `tareas/tarea2_escenario1.py` E501 line too long (84 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (89 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (91 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (92 > 79 characters) ×2
- `tareas/tarea2_escenario1.py` E501 line too long (93 > 79 characters)
- `tareas/tarea2_escenario1.py` E501 line too long (95 > 79 characters)

### `c0ede0a` style(tarea3): agregar salto de línea al final del archivo

**Fixed** (1):

- `tareas/tarea3_escenario1.py` W292 no newline at end of file

### `d01f65a` style(tarea4): corregir espaciado según PEP 8

**Fixed** (2):

- `tareas/tarea4_escenario1.py` E305 expected 2 blank lines after class or function definition, found 1
- `tareas/tarea4_escenario1.py` W292 no newline at end of file

## Current state

`e0270d3`: 0 findings.
