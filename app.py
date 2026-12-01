import streamlit as st
from comisiones.reglas.periodos import obtener_mes_pago


st.set_page_config(
    page_title="Comisiones Corporate",
    page_icon="📊",
    layout="wide",
)

st.title("Sistema de Comisiones Corporate")

st.write(
    "Sistema para calcular, validar y generar las liquidaciones "
    "mensuales del equipo Corporate."
)

st.info("Primera versión del sistema en construcción.")
st.subheader("Prueba: período de pago")

anio_prod = st.number_input("Año de producción", min_value=2020, max_value=2100, value=2026)
mes_prod = st.number_input("Mes de producción", min_value=1, max_value=12, value=10)

anio_pago, mes_pago = obtener_mes_pago(int(anio_prod), int(mes_prod))

st.write(f"Producción {mes_prod}/{anio_prod} → se paga en {mes_pago}/{anio_pago}")