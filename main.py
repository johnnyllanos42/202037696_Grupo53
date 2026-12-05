"""Entry point to run the course tasks.

Usage:
    python main.py          # show the task menu
    python main.py 2        # run task 2 directly
    python main.py --list   # list the available tasks
"""

import argparse
import importlib
import sys

from tasks.console import force_utf8_output

# task number -> (module, description)
TASKS = {
    1: ("tasks.task1_scenario2",
        "Scenario 2: pressure transducer check"),
    2: ("tasks.task2_scenario1",
        "Scenario 1: autoclave actuator simulator"),
    3: ("tasks.task3_scenario1",
        "Scenario 1: BME680 register lookup"),
    4: ("tasks.task4_scenario1",
        "Scenario 1: substation overcurrent detection"),
}


def list_tasks():
    """Print the available tasks."""
    for number, (_, description) in TASKS.items():
        print(f"  {number}. Task {number} - {description}")


def run_task(number):
    """Import the task's module and run its main() function."""
    module, description = TASKS[number]
    print(f"\n>>> Task {number} - {description}\n")
    importlib.import_module(module).main()


def ask_task():
    """Show the menu and return the chosen number, or None to exit."""
    while True:
        print("\nAvailable tasks:")
        list_tasks()
        print("  0. Exit")
        try:
            choice = input("\nChoose a task (number): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if choice == "0":
            return None
        if choice.isdigit() and int(choice) in TASKS:
            return int(choice)
        print("Invalid option, try again.")


def main(argv=None):
    """Run the task given as an argument or chosen from the menu."""
    force_utf8_output()

    parser = argparse.ArgumentParser(description="Run the course tasks.")
    parser.add_argument("task", nargs="?", type=int, choices=TASKS,
                        help="number of the task to run")
    parser.add_argument("--list", action="store_true",
                        help="list the available tasks and exit")
    args = parser.parse_args(argv)

    if args.list:
        list_tasks()
        return 0

    number = args.task if args.task is not None else ask_task()
    if number is not None:
        run_task(number)
    return 0


if __name__ == "__main__":
    sys.exit(main())
