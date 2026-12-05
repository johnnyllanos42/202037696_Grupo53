try:
    from tareas.consola import configurar_salida_utf8
except ImportError:  # ejecutado como script: python tareas/<archivo>.py
    from consola import configurar_salida_utf8

UMBRAL_SOBRECORRIENTE_A = 25.0

historial_corriente = [1.5, 2.0, 12.8, 4.5, 30.2, 1.1] * 5000
lecturas_registradas = frozenset(historial_corriente)


def existe_valor_critico(valor, lecturas=lecturas_registradas):
    """Indica si `valor` está en el historial y avisa si es sobrecorriente."""
    existe = valor in lecturas
    if existe and valor > UMBRAL_SOBRECORRIENTE_A:
        print("ALERTA DE SOBRECORRIENTE en la subestación: "
              "el valor supera los límites.")
    return existe


def main():
    """Revisa un conjunto de lecturas de ejemplo contra el historial."""
    configurar_salida_utf8()
    for lectura in (30.2, 12.8, 99.9, 1.1):
        existe_valor_critico(lectura)


if __name__ == "__main__":
    main()
