"""Task 1, scenario 2: pressure transducer check against a critical limit."""

try:
    from tasks.console import force_utf8_output
except ImportError:  # run as a script: python tasks/<file>.py
    from console import force_utf8_output

CRITICAL_PRESSURE_PSI = 45.0


def check_pressure(pressure_psi):
    """Report whether a pressure reading is critical or normal."""
    print("🔍 Analyzing pressure transducer...")
    if pressure_psi >= CRITICAL_PRESSURE_PSI:
        print("🔴 Critical state: high pressure detected in the loop.")
    else:
        print("🟢 Normal state: pressure within the expected range.")


def main():
    """Check a current reading and a reference reading."""
    force_utf8_output()
    current_pressure_psi = 50
    reference_pressure_psi = 40

    check_pressure(current_pressure_psi)
    check_pressure(reference_pressure_psi)


if __name__ == "__main__":
    main()
