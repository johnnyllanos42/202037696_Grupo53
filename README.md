# 202037696_Grupo53

[![PEP 8](https://github.com/johnnyllanos42/202037696_Grupo53/actions/workflows/pep8.yml/badge.svg)](https://github.com/johnnyllanos42/202037696_Grupo53/actions/workflows/pep8.yml)

Central repository for the course tasks. Each task was built around an
application scenario (instrumentation, thermal control, sensors and
electrical protection).

## Structure

```
.
├── docs/                   # generated PEP 8 history log
├── main.py                 # entry point: runs any task
├── tools/
│   └── pep8_history.py     # PEP 8 log across git history
└── tasks/
    ├── __init__.py
    ├── console.py          # UTF-8 output on any console
    ├── task1_scenario2.py  # pressure transducer check
    ├── task2_scenario1.py  # autoclave actuator simulator
    ├── task3_scenario1.py  # BME680 register lookup
    └── task4_scenario1.py  # substation overcurrent detection
```

| Task | Scenario | Description |
|------|----------|-------------|
| 1 | 2 | Compares a pressure transducer reading against a critical threshold (45 psi). |
| 2 | 1 | Simulates an autoclave control loop: thermal plant, MAX31855 sensor (with OC/SCG/SCV faults) and an actuator with emergency stop. Menu with 5 scenarios. |
| 3 | 1 | Interactive lookup of the BME680 sensor register map (I2C, 0x76), by name or by address. |
| 4 | 1 | Looks up current readings in a log and alerts when they exceed 25 A. |

## Requirements

- Python 3.10 or later (tested with 3.12). No external dependencies.

## Usage

```bash
python main.py            # interactive menu
python main.py 2          # run task 2
python main.py --list     # list the tasks
```

Each task can also be run as a module or as a file:

```bash
python -m tasks.task3_scenario1
python tasks/task3_scenario1.py
```

Output is forced to UTF-8, so emojis and accented characters display
correctly on Windows, Linux and macOS, even when output is redirected to a
file.

## Style (PEP 8)

The code follows PEP 8 and is checked with `flake8` (configured in
`setup.cfg`). GitHub Actions runs the same check on every push and pull
request to `main`:

```bash
python -m pip install flake8
python -m flake8 .
```

### PEP 8 history

[`docs/pep8-history.md`](docs/pep8-history.md) logs the flake8 findings of
every commit on `main`: totals per commit, what each commit introduced or
fixed, and the current state. [`docs/pep8-history.csv`](docs/pep8-history.csv)
has the same data with one row per finding. To regenerate both:

```bash
python tools/pep8_history.py            # branch main, output in docs/
python tools/pep8_history.py dev out/   # another branch and directory
```

## Workflow

- Every change starts from an issue and is made on its own branch
  (`feat/<n>-...`, `fix/<n>-...`, `refactor/<n>-...`, `docs/<n>-...`,
  `ci/<n>-...`).
- Commits follow [Conventional Commits](https://www.conventionalcommits.org/)
  and reference the issue (`Refs #n`).
- The pull request closes the issue (`Closes #n`) and is merged into `main`.
