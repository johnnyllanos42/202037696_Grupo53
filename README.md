# 202037696_Grupo53

[![PEP 8](https://github.com/johnnyllanos42/202037696_Grupo53/actions/workflows/pep8.yml/badge.svg)](https://github.com/johnnyllanos42/202037696_Grupo53/actions/workflows/pep8.yml)

Repositorio central con las tareas del curso. Cada tarea se desarrolló sobre
un escenario de aplicación (instrumentación, control térmico, sensores y
protección eléctrica).

## Estructura

```
.
├── main.py                     # entrypoint: ejecuta cualquier tarea
└── tareas/
    ├── __init__.py
    ├── consola.py              # salida UTF-8 en cualquier consola
    ├── tarea1_escenario2.py    # verificación de presión del transductor
    ├── tarea2_escenario1.py    # simulador del actuador de autoclave
    ├── tarea3_escenario1.py    # consulta de registros del BME680
    └── tarea4_escenario1.py    # detección de sobrecorriente en subestación
```

| Tarea | Escenario | Descripción |
|-------|-----------|-------------|
| 1 | 2 | Compara la lectura de un transductor de presión con un umbral crítico (45 psi). |
| 2 | 1 | Simula el lazo de control de un autoclave: planta térmica, sensor MAX31855 (con fallas OC/SCG/SCV) y actuador con parada de emergencia. Menú con 5 escenarios. |
| 3 | 1 | Consulta interactiva del mapa de registros del sensor BME680 (I2C, 0x76), por nombre o por dirección. |
| 4 | 1 | Busca lecturas de corriente en un historial y alerta si superan 25 A. |

## Requisitos

- Python 3.10 o superior (probado con 3.12). No usa dependencias externas.

## Uso

```bash
python main.py            # menú interactivo
python main.py 2          # ejecuta la tarea 2
python main.py --list     # lista las tareas
```

Cada tarea también se puede ejecutar como módulo o como archivo:

```bash
python -m tareas.tarea3_escenario1
python tareas/tarea3_escenario1.py
```

La salida se fuerza a UTF-8, así que los emojis y las tildes se ven bien
en Windows, Linux y macOS, incluso con la salida redirigida a un archivo.

## Estilo (PEP 8)

El código sigue PEP 8 y se verifica con `flake8` (configurado en
`setup.cfg`). GitHub Actions corre la misma verificación en cada push y
pull request a `main`:

```bash
python -m pip install flake8
python -m flake8 .
```

## Flujo de trabajo

- Cada cambio parte de un issue y se hace en su propia rama
  (`feat/<n>-...`, `fix/<n>-...`, `docs/<n>-...`, `ci/<n>-...`).
- Los commits siguen [Conventional Commits](https://www.conventionalcommits.org/)
  y referencian el issue (`Refs #n`).
- El pull request cierra el issue (`Closes #n`) y se integra a `main`.
