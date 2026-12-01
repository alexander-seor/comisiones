import pytest

from comisiones.reglas.periodos import obtener_mes_pago


def test_septiembre_se_paga_en_octubre():
    assert obtener_mes_pago(2026, 9) == (2026, 10)


def test_octubre_se_paga_en_noviembre():
    assert obtener_mes_pago(2026, 10) == (2026, 11)


def test_diciembre_se_paga_en_enero_del_anio_siguiente():
    assert obtener_mes_pago(2026, 12) == (2027, 1)


def test_mes_invalido_lanza_error():
    with pytest.raises(ValueError):
        obtener_mes_pago(2026, 13)