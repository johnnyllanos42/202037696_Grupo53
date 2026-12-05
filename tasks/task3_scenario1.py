"""Task 3, scenario 1: interactive lookup of the BME680 register map."""

try:
    from tasks.console import force_utf8_output
except ImportError:  # run as a script: python tasks/<file>.py
    from console import force_utf8_output

PROTOCOL = "I2C"
I2C_ADDR = 0x76

BME680_MAP = {
    0x60: {"name": "res_heat_6", "type": "control", "access": "RW",
           "reset": 0x00, "range": (0x00, 0xFF), "profile": 6},
    0x61: {"name": "res_heat_7", "type": "control", "access": "RW",
           "reset": 0x00, "range": (0x00, 0xFF), "profile": 7},
    0x62: {"name": "res_heat_8", "type": "control", "access": "RW",
           "reset": 0x00, "range": (0x00, 0xFF), "profile": 8},
}

# --- Numeric limits for the search loop -------------------------------
MAX_QUERIES = 10        # total iterations allowed per run
MAX_INVALID = 3         # consecutive invalid inputs before stopping
MAX_INPUT_LEN = 16      # longest input accepted (characters)
ADDR_MIN, ADDR_MAX = 0x00, 0xFF   # 8-bit address space

EXIT_WORDS = ("q", "quit", "exit")

# Name -> address index, built once from the map.
NAME_INDEX = {reg.get("name", "").lower(): addr
              for addr, reg in BME680_MAP.items()}


def parse_address(text):
    """Return an int address from '0x60', '60' or '60h', or None."""
    t = text.lower()
    if t.startswith("0x"):
        t = t[2:]
    elif t.endswith("h"):
        t = t[:-1]
    if not t or len(t) > 2:
        return None
    try:
        value = int(t, 16)
    except ValueError:
        return None
    return value if ADDR_MIN <= value <= ADDR_MAX else None


def find_register(query):
    """Look up by name first, then by hex address. Returns (addr, reg)."""
    addr = NAME_INDEX.get(query.lower())
    if addr is None:
        addr = parse_address(query)
    if addr is None:
        return None, None
    return addr, BME680_MAP.get(addr)


def print_register(addr, reg):
    """Print a register's fields as an aligned table."""
    low, high = reg.get("range", (None, None))
    reset = reg.get("reset")
    rows = [
        ("Address", f"0x{addr:02X}"),
        ("Name", reg.get("name", "n/a")),
        ("Type", reg.get("type", "n/a")),
        ("Access", reg.get("access", "n/a")),
        ("Reset value", f"0x{reset:02X}" if reset is not None else "n/a"),
        ("Range", f"0x{low:02X} - 0x{high:02X}"
                  if low is not None and high is not None else "n/a"),
        ("Heater profile", reg.get("profile", "n/a")),
        ("Protocol", f"{PROTOCOL} (device 0x{I2C_ADDR:02X})"),
    ]
    width = max(len(label) for label, _ in rows)
    line = "-" * (width + 20)
    print(line)
    for label, value in rows:
        print(f"  {label:<{width}} : {value}")
    print(line)


def main():
    """Run the interactive register lookup loop."""
    force_utf8_output()
    print("BME680 register lookup")
    print("Available: " + ", ".join(
        f"0x{a:02X} ({r.get('name', '?')})" for a, r in BME680_MAP.items()))
    print(f"Type an address or name. 'q' to quit. "
          f"Limit: {MAX_QUERIES} queries.\n")

    queries = 0
    invalid = 0
    while queries < MAX_QUERIES:
        queries += 1
        try:
            raw = input(f"[{queries}/{MAX_QUERIES}] Register: ")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed.")
            break

        query = raw.strip()[:MAX_INPUT_LEN + 1]
        if query.lower() in EXIT_WORDS:
            break
        if not query or len(query) > MAX_INPUT_LEN:
            invalid += 1
            print(f"  Invalid input (empty or longer than "
                  f"{MAX_INPUT_LEN} characters).")
        else:
            addr, reg = find_register(query)
            if reg is not None:
                invalid = 0
                print_register(addr, reg)
            elif addr is not None:
                invalid = 0
                print(f"  0x{addr:02X} is a valid address but is not "
                      f"defined in BME680_MAP.")
            else:
                invalid += 1
                print(f"  '{query}' is not a register name or an address "
                      f"between 0x{ADDR_MIN:02X} and 0x{ADDR_MAX:02X}.")

        if invalid >= MAX_INVALID:
            print(f"Stopped after {MAX_INVALID} invalid inputs in a row.")
            break
    else:
        print(f"Query limit reached ({MAX_QUERIES}).")

    print("Done.")


if __name__ == "__main__":
    main()
