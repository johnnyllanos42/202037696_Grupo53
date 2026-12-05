"""Simulador interactivo del actuador de autoclave.

Integra la planta térmica, el sensor MAX31855 y el control.

Ejecutar directamente:  python -m tareas.tarea2_escenario1
Elige un escenario por número y observa la traza de estados en consola.
"""

from __future__ import annotations

import dataclasses
import logging
import time
from dataclasses import dataclass
from enum import Enum, auto

try:
    from tareas.consola import configurar_salida_utf8
except ImportError:  # ejecutado como script: python tareas/<archivo>.py
    from consola import configurar_salida_utf8

# tCONV típico del MAX31855 (datasheet, Thermal Characteristics): 70-100 ms.
TCONV_S = 0.1


# ==========================================================================
# BLOQUE 1 — Parámetros del proceso
# ==========================================================================

@dataclass(frozen=True)
class ParametrosProceso:
    """Umbrales (°C) y tasas de cambio (°C/min) del proceso térmico.

    temp_alarma_proceso se fija con margen amplio sobre temp_esterilizacion_max
    porque, fuera de -20/+85°C ambiente, el MAX31855K tiene error de hasta
    ±6°C (datasheet, Thermal Characteristics); un margen de 9°C es
    insuficiente.
    """

    temp_alarma_proceso: float = 135.0
    temp_esterilizacion_min: float = 115.0
    temp_esterilizacion_max: float = 121.0

    tasa_calentamiento_c_min: float = 4.0
    tasa_esterilizacion_c_min: float = 1.0
    tasa_enfriamiento_c_min: float = -6.0


class EstadoProceso(Enum):
    """Estados del ciclo de control térmico."""

    CALENTANDO = auto()
    ESTERILIZANDO = auto()
    ENFRIANDO = auto()
    PARADA_EMERGENCIA = auto()  # alarma de proceso (sobretemperatura real)
    FALLA_SENSOR = auto()       # falla del MAX31855 (D0/D1/D2 → D16)


# ==========================================================================
# BLOQUE 2 — Planta física (cámara del autoclave)
# ==========================================================================

class PlantaAutoclave:
    """Dinámica térmica real de la cámara del autoclave."""

    def __init__(self, temperatura_inicial: float) -> None:
        """Inicializa la planta con una temperatura de partida (°C)."""
        self._temperatura = temperatura_inicial

    def aplicar_potencia(self, delta: float) -> None:
        """Aplica el efecto de calentar/enfriar sobre la temperatura real."""
        self._temperatura += delta

    @property
    def temperatura_real(self) -> float:
        """Temperatura física actual de la cámara (°C)."""
        return self._temperatura


# ==========================================================================
# BLOQUE 3 — Sensor MAX31855 (simulado)
# ==========================================================================

@dataclass
class LecturaMAX31855:
    """Lectura equivalente a los bits D[31:18], D0, D1, D2 y D16."""

    temperatura: float
    oc: bool = False   # D0: termopar en circuito abierto
    scg: bool = False  # D1: corto a GND
    scv: bool = False  # D2: corto a VCC

    @property
    def fault(self) -> bool:
        """Equivalente al bit D16: falla del sensor (no del proceso)."""
        return self.oc or self.scg or self.scv


class MAX31855:
    """Simula el sensor termopar-a-digital MAX31855 leyendo la planta."""

    def __init__(self, planta: PlantaAutoclave) -> None:
        """Vincula el sensor a la planta física que va a leer."""
        self._planta = planta
        self._falla_inyectada = LecturaMAX31855(temperatura=0.0)

    def inyectar_falla(
        self, oc: bool = False, scg: bool = False, scv: bool = False
    ) -> None:
        """Simula una falla física del termopar (para pruebas/demostración)."""
        self._falla_inyectada = LecturaMAX31855(
            temperatura=0.0, oc=oc, scg=scg, scv=scv
        )

    def leer_temperatura(self) -> LecturaMAX31855:
        """Devuelve la lectura actual, incluyendo bits de falla del sensor."""
        return LecturaMAX31855(
            temperatura=self._planta.temperatura_real,
            oc=self._falla_inyectada.oc,
            scg=self._falla_inyectada.scg,
            scv=self._falla_inyectada.scv,
        )


# ==========================================================================
# BLOQUE 4 — Lógica de decisión (pura)
# ==========================================================================

def determinar_estado(
    lectura: LecturaMAX31855, params: ParametrosProceso
) -> EstadoProceso:
    """Determina el estado de la lectura, separando sensor vs proceso."""
    if lectura.fault:
        return EstadoProceso.FALLA_SENSOR
    if lectura.temperatura >= params.temp_alarma_proceso:
        return EstadoProceso.PARADA_EMERGENCIA
    if lectura.temperatura < params.temp_esterilizacion_min:
        return EstadoProceso.CALENTANDO
    if lectura.temperatura <= params.temp_esterilizacion_max:
        return EstadoProceso.ESTERILIZANDO
    return EstadoProceso.ENFRIANDO


_MENSAJES_ESTADO = {
    EstadoProceso.CALENTANDO: "Estado: Calentando autoclave",
    EstadoProceso.ESTERILIZANDO: "Estado: Fase estable de esterilización",
    EstadoProceso.ENFRIANDO: "Estado: Enfriamiento activo",
    EstadoProceso.PARADA_EMERGENCIA: (
        "ALERTA CRÍTICA: sobretemperatura de proceso"
    ),
    EstadoProceso.FALLA_SENSOR: "ALERTA: falla del sensor MAX31855",
}

_ESTADOS_LATCHED = (
    EstadoProceso.PARADA_EMERGENCIA,
    EstadoProceso.FALLA_SENSOR,
)


# ==========================================================================
# BLOQUE 5 — Actuador / controlador (loop de control)
# ==========================================================================

class ActuadorAutoclave:
    """Loop de control: lee el MAX31855 y comanda la planta térmica."""

    def __init__(
        self,
        sensor: MAX31855,
        planta: PlantaAutoclave,
        params: ParametrosProceso,
        logger: logging.Logger,
        intervalo_s: float = TCONV_S,
    ) -> None:
        """Ensambla el actuador; intervalo_s es la base de tiempo física."""
        self._sensor = sensor
        self._planta = planta
        self._params = params
        self._logger = logger
        self._intervalo_s = intervalo_s
        self._latched = False

    def reiniciar(self) -> None:
        """Libera el estado retenido (reset manual del operador)."""
        self._latched = False

    def ciclo(self) -> EstadoProceso:
        """Ejecuta un ciclo de control (lee, decide, actúa) y da el estado."""
        lectura = self._sensor.leer_temperatura()
        estado = determinar_estado(lectura, self._params)
        self._logger.log(
            logging.CRITICAL if estado in _ESTADOS_LATCHED else logging.INFO,
            "%s (T=%.2f°C)", _MENSAJES_ESTADO[estado], lectura.temperatura,
        )

        if estado in _ESTADOS_LATCHED:
            self._latched = True
            return estado

        if not self._latched:
            params = self._params
            tasa_c_min = {
                EstadoProceso.CALENTANDO: params.tasa_calentamiento_c_min,
                EstadoProceso.ESTERILIZANDO: params.tasa_esterilizacion_c_min,
                EstadoProceso.ENFRIANDO: params.tasa_enfriamiento_c_min,
            }[estado]
            delta = tasa_c_min * (self._intervalo_s / 60.0)
            self._planta.aplicar_potencia(delta)

        return estado

    def ejecutar(
        self, max_ciclos: int | None = None, tiempo_real: bool = False
    ) -> None:
        """Corre el loop de control de forma continua (actuador real).

        tiempo_real=True espera intervalo_s segundos reales entre ciclos
        (útil para observar en vivo); False corre tan rápido como sea posible.
        """
        ciclos = 0
        while max_ciclos is None or ciclos < max_ciclos:
            estado = self.ciclo()
            if estado in _ESTADOS_LATCHED:
                self._logger.warning(
                    "Sistema retenido, requiere reinicio manual."
                )
                break
            ciclos += 1
            if tiempo_real and self._intervalo_s:
                time.sleep(self._intervalo_s)


# ==========================================================================
# BLOQUE 6 — Definición de escenarios de simulación
# ==========================================================================

@dataclass
class Escenario:
    """Agrupa la configuración necesaria para correr un escenario de prueba."""

    nombre: str
    temp_inicial: float
    params: ParametrosProceso
    falla_inicial: dict | None = None
    max_ciclos: int = 300


def construir_escenarios() -> list[Escenario]:
    """Define el catálogo de escenarios disponibles en el menú."""
    params_normal = ParametrosProceso()

    # Falla de actuador: el enfriador, en vez de enfriar, agrega calor.
    params_falla_actuador = dataclasses.replace(
        params_normal, tasa_enfriamiento_c_min=1.0
    )

    return [
        Escenario("Arranque en frío (20°C)", 20.0, params_normal),
        Escenario(
            "Arranque en zona de enfriamiento (125°C)", 125.0, params_normal,
        ),
        Escenario(
            "Arranque en alarma de proceso (136°C)", 136.0, params_normal,
        ),
        Escenario(
            "Falla de sensor (circuito abierto) desde el inicio",
            118.0, params_normal, falla_inicial={"oc": True},
        ),
        Escenario(
            "Falla de actuador (enfriador agrega calor por avería)",
            20.0, params_falla_actuador,
        ),
    ]


def ejecutar_escenario(
    escenario: Escenario, tiempo_real: bool = False
) -> None:
    """Corre un escenario mostrando la traza completa de estados en consola."""
    logger = logging.getLogger(escenario.nombre)
    logger.setLevel(logging.INFO)

    planta = PlantaAutoclave(escenario.temp_inicial)
    sensor = MAX31855(planta)
    if escenario.falla_inicial:
        sensor.inyectar_falla(**escenario.falla_inicial)

    actuador = ActuadorAutoclave(
        sensor, planta, escenario.params, logger, intervalo_s=60.0
    )

    print(f"\n{'=' * 70}")
    print(f"Escenario: {escenario.nombre}")
    print(f"Temperatura inicial: {escenario.temp_inicial}°C")
    print(f"{'=' * 70}\n")

    actuador.ejecutar(max_ciclos=escenario.max_ciclos, tiempo_real=tiempo_real)

    print(
        "\n--- Fin del escenario. Temperatura final: "
        f"{planta.temperatura_real:.2f}°C ---\n"
    )


# ==========================================================================
# BLOQUE 7 — Menú interactivo
# ==========================================================================

def mostrar_menu(escenarios: list[Escenario]) -> None:
    """Imprime la lista de escenarios disponibles."""
    print("\nEscenarios disponibles:")
    for i, esc in enumerate(escenarios, start=1):
        print(f"  {i}. {esc.nombre}")
    print("  0. Salir")


def main() -> None:
    """Punto de entrada: menú interactivo por consola."""
    configurar_salida_utf8()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    escenarios = construir_escenarios()

    while True:
        mostrar_menu(escenarios)
        seleccion = input("\nElige un escenario (número): ").strip()

        if seleccion == "0":
            print("Saliendo.")
            break

        valida = seleccion.isdigit() and 1 <= int(seleccion) <= len(escenarios)
        if not valida:
            print("Opción inválida, intenta de nuevo.")
            continue

        ejecutar_escenario(escenarios[int(seleccion) - 1])


if __name__ == "__main__":
    main()
