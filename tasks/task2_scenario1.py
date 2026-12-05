"""Interactive simulator of the autoclave actuator.

Combines the thermal plant, the MAX31855 sensor and the controller.

Run directly:  python -m tasks.task2_scenario1
Pick a scenario by number and watch the state trace in the console.
"""

from __future__ import annotations

import dataclasses
import logging
import time
from dataclasses import dataclass
from enum import Enum, auto

try:
    from tasks.console import force_utf8_output
except ImportError:  # run as a script: python tasks/<file>.py
    from console import force_utf8_output

# Typical MAX31855 tCONV (datasheet, Thermal Characteristics): 70-100 ms.
TCONV_S = 0.1


# ==========================================================================
# BLOCK 1 — Process parameters
# ==========================================================================

@dataclass(frozen=True)
class ProcessParameters:
    """Thresholds (°C) and rates of change (°C/min) of the thermal process.

    process_alarm_temp is set with a wide margin over
    sterilization_max_temp because, outside -20/+85°C ambient, the
    MAX31855K has an error of up to ±6°C (datasheet, Thermal
    Characteristics); a 9°C margin is not enough.
    """

    process_alarm_temp: float = 135.0
    sterilization_min_temp: float = 115.0
    sterilization_max_temp: float = 121.0

    heating_rate_c_min: float = 4.0
    sterilization_rate_c_min: float = 1.0
    cooling_rate_c_min: float = -6.0


class ProcessState(Enum):
    """States of the thermal control cycle."""

    HEATING = auto()
    STERILIZING = auto()
    COOLING = auto()
    EMERGENCY_STOP = auto()  # process alarm (real overtemperature)
    SENSOR_FAULT = auto()    # MAX31855 fault (D0/D1/D2 → D16)


# ==========================================================================
# BLOCK 2 — Physical plant (autoclave chamber)
# ==========================================================================

class AutoclavePlant:
    """Real thermal dynamics of the autoclave chamber."""

    def __init__(self, initial_temperature: float) -> None:
        """Initialize the plant with a starting temperature (°C)."""
        self._temperature = initial_temperature

    def apply_power(self, delta: float) -> None:
        """Apply the heating/cooling effect to the real temperature."""
        self._temperature += delta

    @property
    def real_temperature(self) -> float:
        """Current physical temperature of the chamber (°C)."""
        return self._temperature


# ==========================================================================
# BLOCK 3 — MAX31855 sensor (simulated)
# ==========================================================================

@dataclass
class MAX31855Reading:
    """Reading equivalent to bits D[31:18], D0, D1, D2 and D16."""

    temperature: float
    oc: bool = False   # D0: thermocouple open circuit
    scg: bool = False  # D1: short to GND
    scv: bool = False  # D2: short to VCC

    @property
    def fault(self) -> bool:
        """Equivalent to bit D16: sensor fault (not a process fault)."""
        return self.oc or self.scg or self.scv


class MAX31855:
    """Simulate the MAX31855 thermocouple-to-digital sensor on the plant."""

    def __init__(self, plant: AutoclavePlant) -> None:
        """Attach the sensor to the physical plant it reads."""
        self._plant = plant
        self._injected_fault = MAX31855Reading(temperature=0.0)

    def inject_fault(
        self, oc: bool = False, scg: bool = False, scv: bool = False
    ) -> None:
        """Simulate a physical thermocouple fault (for tests/demos)."""
        self._injected_fault = MAX31855Reading(
            temperature=0.0, oc=oc, scg=scg, scv=scv
        )

    def read_temperature(self) -> MAX31855Reading:
        """Return the current reading, including the sensor fault bits."""
        return MAX31855Reading(
            temperature=self._plant.real_temperature,
            oc=self._injected_fault.oc,
            scg=self._injected_fault.scg,
            scv=self._injected_fault.scv,
        )


# ==========================================================================
# BLOCK 4 — Decision logic (pure)
# ==========================================================================

def determine_state(
    reading: MAX31855Reading, params: ProcessParameters
) -> ProcessState:
    """Determine the state from a reading, telling sensor from process."""
    if reading.fault:
        return ProcessState.SENSOR_FAULT
    if reading.temperature >= params.process_alarm_temp:
        return ProcessState.EMERGENCY_STOP
    if reading.temperature < params.sterilization_min_temp:
        return ProcessState.HEATING
    if reading.temperature <= params.sterilization_max_temp:
        return ProcessState.STERILIZING
    return ProcessState.COOLING


_STATE_MESSAGES = {
    ProcessState.HEATING: "State: Heating autoclave",
    ProcessState.STERILIZING: "State: Stable sterilization phase",
    ProcessState.COOLING: "State: Active cooling",
    ProcessState.EMERGENCY_STOP: "CRITICAL ALERT: process overtemperature",
    ProcessState.SENSOR_FAULT: "ALERT: MAX31855 sensor fault",
}

_LATCHED_STATES = (
    ProcessState.EMERGENCY_STOP,
    ProcessState.SENSOR_FAULT,
)


# ==========================================================================
# BLOCK 5 — Actuator / controller (control loop)
# ==========================================================================

class AutoclaveActuator:
    """Control loop: reads the MAX31855 and drives the thermal plant."""

    def __init__(
        self,
        sensor: MAX31855,
        plant: AutoclavePlant,
        params: ProcessParameters,
        logger: logging.Logger,
        interval_s: float = TCONV_S,
    ) -> None:
        """Assemble the actuator; interval_s is the physical time base."""
        self._sensor = sensor
        self._plant = plant
        self._params = params
        self._logger = logger
        self._interval_s = interval_s
        self._latched = False

    def reset(self) -> None:
        """Release the latched state (manual operator reset)."""
        self._latched = False

    def cycle(self) -> ProcessState:
        """Run one control cycle (read, decide, act) and return the state."""
        reading = self._sensor.read_temperature()
        state = determine_state(reading, self._params)
        self._logger.log(
            logging.CRITICAL if state in _LATCHED_STATES else logging.INFO,
            "%s (T=%.2f°C)", _STATE_MESSAGES[state], reading.temperature,
        )

        if state in _LATCHED_STATES:
            self._latched = True
            return state

        if not self._latched:
            params = self._params
            rate_c_min = {
                ProcessState.HEATING: params.heating_rate_c_min,
                ProcessState.STERILIZING: params.sterilization_rate_c_min,
                ProcessState.COOLING: params.cooling_rate_c_min,
            }[state]
            delta = rate_c_min * (self._interval_s / 60.0)
            self._plant.apply_power(delta)

        return state

    def run(
        self, max_cycles: int | None = None, real_time: bool = False
    ) -> None:
        """Run the control loop continuously (like a real actuator).

        real_time=True waits interval_s real seconds between cycles
        (useful to watch live); False runs as fast as possible.
        """
        cycles = 0
        while max_cycles is None or cycles < max_cycles:
            state = self.cycle()
            if state in _LATCHED_STATES:
                self._logger.warning(
                    "System latched, manual reset required."
                )
                break
            cycles += 1
            if real_time and self._interval_s:
                time.sleep(self._interval_s)


# ==========================================================================
# BLOCK 6 — Simulation scenario definitions
# ==========================================================================

@dataclass
class Scenario:
    """Group the configuration needed to run a test scenario."""

    name: str
    initial_temp: float
    params: ProcessParameters
    initial_fault: dict | None = None
    max_cycles: int = 300


def build_scenarios() -> list[Scenario]:
    """Define the catalog of scenarios available in the menu."""
    normal_params = ProcessParameters()

    # Actuator fault: the cooler adds heat instead of cooling.
    actuator_fault_params = dataclasses.replace(
        normal_params, cooling_rate_c_min=1.0
    )

    return [
        Scenario("Cold start (20°C)", 20.0, normal_params),
        Scenario("Start in the cooling zone (125°C)", 125.0, normal_params),
        Scenario("Start in process alarm (136°C)", 136.0, normal_params),
        Scenario(
            "Sensor fault (open circuit) from the start",
            118.0, normal_params, initial_fault={"oc": True},
        ),
        Scenario(
            "Actuator fault (broken cooler adds heat)",
            20.0, actuator_fault_params,
        ),
    ]


def run_scenario(scenario: Scenario, real_time: bool = False) -> None:
    """Run a scenario, printing the full state trace to the console."""
    logger = logging.getLogger(scenario.name)
    logger.setLevel(logging.INFO)

    plant = AutoclavePlant(scenario.initial_temp)
    sensor = MAX31855(plant)
    if scenario.initial_fault:
        sensor.inject_fault(**scenario.initial_fault)

    actuator = AutoclaveActuator(
        sensor, plant, scenario.params, logger, interval_s=60.0
    )

    print(f"\n{'=' * 70}")
    print(f"Scenario: {scenario.name}")
    print(f"Initial temperature: {scenario.initial_temp}°C")
    print(f"{'=' * 70}\n")

    actuator.run(max_cycles=scenario.max_cycles, real_time=real_time)

    print(
        "\n--- End of scenario. Final temperature: "
        f"{plant.real_temperature:.2f}°C ---\n"
    )


# ==========================================================================
# BLOCK 7 — Interactive menu
# ==========================================================================

def show_menu(scenarios: list[Scenario]) -> None:
    """Print the list of available scenarios."""
    print("\nAvailable scenarios:")
    for i, scenario in enumerate(scenarios, start=1):
        print(f"  {i}. {scenario.name}")
    print("  0. Exit")


def main() -> None:
    """Entry point: interactive console menu."""
    force_utf8_output()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    scenarios = build_scenarios()

    while True:
        show_menu(scenarios)
        choice = input("\nChoose a scenario (number): ").strip()

        if choice == "0":
            print("Exiting.")
            break

        valid = choice.isdigit() and 1 <= int(choice) <= len(scenarios)
        if not valid:
            print("Invalid option, try again.")
            continue

        run_scenario(scenarios[int(choice) - 1])


if __name__ == "__main__":
    main()
