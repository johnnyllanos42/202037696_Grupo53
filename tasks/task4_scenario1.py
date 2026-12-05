"""Task 4, scenario 1: overcurrent detection in a substation current log."""

try:
    from tasks.console import force_utf8_output
except ImportError:  # run as a script: python tasks/<file>.py
    from console import force_utf8_output

OVERCURRENT_THRESHOLD_A = 25.0

current_history = [1.5, 2.0, 12.8, 4.5, 30.2, 1.1] * 5000
recorded_readings = frozenset(current_history)


def critical_value_exists(value, readings=recorded_readings):
    """Tell whether `value` is in the log and warn if it is overcurrent."""
    exists = value in readings
    if exists and value > OVERCURRENT_THRESHOLD_A:
        print("OVERCURRENT ALERT in the substation: "
              "the value exceeds the limits.")
    return exists


def main():
    """Check a set of sample readings against the log."""
    force_utf8_output()
    for reading in (30.2, 12.8, 99.9, 1.1):
        critical_value_exists(reading)


if __name__ == "__main__":
    main()
