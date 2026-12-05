try:
    from tasks.console import force_utf8_output
except ImportError:  # run as a script: python tasks/<file>.py
    from console import force_utf8_output

PRESION_CRITICA_PSI = 45.0


def verificar_presion(presion_psi):
    print("🔍 Analizando transductor de presión...")
    if presion_psi >= PRESION_CRITICA_PSI:
        print("🔴 Estado crítico: Presión alta detectada en el lazo.")
    else:
        print("🟢 Estado normal: Presión dentro del rango esperado.")


def main():
    """Verifica una lectura actual y una de referencia."""
    force_utf8_output()
    lectura_presion_actual_psi = 50
    lectura_presion_referencia_psi = 40

    verificar_presion(lectura_presion_actual_psi)
    verificar_presion(lectura_presion_referencia_psi)


if __name__ == "__main__":
    main()
