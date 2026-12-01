def obtener_mes_pago(anio: int, mes: int) -> tuple[int, int]:
    """Devuelve el año y el mes de pago para un mes de producción.

    Regla: la comisión se paga el mes siguiente a la producción.
    """
    if not 1 <= mes <= 12:
        raise ValueError(f"Mes inválido: {mes}. Debe estar entre 1 y 12.")

    if mes == 12:
        return anio + 1, 1

    return anio, mes + 1