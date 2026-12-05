"""Punto de entrada para ejecutar las tareas del curso.

Uso:
    python main.py          # muestra el menú de tareas
    python main.py 2        # ejecuta directamente la tarea 2
    python main.py --list   # lista las tareas disponibles
"""

import argparse
import importlib
import sys

# número de tarea -> (módulo, descripción)
TAREAS = {
    1: ("tareas.tarea1_escenario2",
        "Escenario 2: verificación de presión del transductor"),
    2: ("tareas.tarea2_escenario1",
        "Escenario 1: simulador del actuador de autoclave"),
    3: ("tareas.tarea3_escenario1",
        "Escenario 1: consulta de registros del BME680"),
    4: ("tareas.tarea4_escenario1",
        "Escenario 1: detección de sobrecorriente en subestación"),
}


def listar_tareas():
    """Imprime las tareas disponibles."""
    for numero, (_, descripcion) in TAREAS.items():
        print(f"  {numero}. Tarea {numero} - {descripcion}")


def ejecutar_tarea(numero):
    """Importa el módulo de la tarea y ejecuta su función main()."""
    modulo, descripcion = TAREAS[numero]
    print(f"\n>>> Tarea {numero} - {descripcion}\n")
    importlib.import_module(modulo).main()


def pedir_tarea():
    """Muestra el menú y devuelve el número elegido, o None para salir."""
    while True:
        print("\nTareas disponibles:")
        listar_tareas()
        print("  0. Salir")
        try:
            seleccion = input("\nElige una tarea (número): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if seleccion == "0":
            return None
        if seleccion.isdigit() and int(seleccion) in TAREAS:
            return int(seleccion)
        print("Opción inválida, intenta de nuevo.")


def main(argv=None):
    """Ejecuta la tarea pedida por argumento o elegida en el menú."""
    # La consola de Windows usa cp1252 por defecto y no puede imprimir los
    # emojis ni algunos símbolos que usan las tareas.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Ejecuta las tareas del curso.")
    parser.add_argument("tarea", nargs="?", type=int, choices=TAREAS,
                        help="número de la tarea a ejecutar")
    parser.add_argument("--list", action="store_true",
                        help="lista las tareas disponibles y termina")
    args = parser.parse_args(argv)

    if args.list:
        listar_tareas()
        return 0

    numero = args.tarea if args.tarea is not None else pedir_tarea()
    if numero is not None:
        ejecutar_tarea(numero)
    return 0


if __name__ == "__main__":
    sys.exit(main())
