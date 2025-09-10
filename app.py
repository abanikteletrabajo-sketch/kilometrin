from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Pedido(BaseModel):
    distancia_ida: float
    pedido: str   # "pequeño" o "grande"
    tiempo_ida_min: float
    precio_rocafonda: float
    peajes: float = 0
    parking: float = 0
    esperas: float = 0
    tarifa_cliente_eur_km: float | None = None

@app.post("/calcular")
def calcular_costes_logistica(p: Pedido):
    # --- Costes fijos ---
    precio_compra_camion = 45000
    vida_util_camion = 8
    amortizacion_anual_camion = 5625
    seguro_anual_camion = 1000
    impuestos_itv_camion = 200
    mantenimiento_taller_camion = 3000
    total_fijo_camion = 9825
    flota_total_camiones = 10
    total_fijo_flota = 98250
    km_flota_anual = 250000
    coste_por_km = round(total_fijo_flota / km_flota_anual, 2)  # 0.39 €/km

    consumibles = {"pequeño": 3.25, "grande": 3.75}
    tiempo_manipulacion = {"pequeño": 80, "grande": 120}
    coste_hora_operario = 16
    n_operarios = 2
    coste_hora_total = 32
    consumo_litros_100km = 10

    # --- Cálculos ---
    km_totales = p.distancia_ida * 4
    tiempo_conduccion_total_min = p.tiempo_ida_min * 4

    coste_vehiculo = km_totales * coste_por_km
    combustible = (km_totales * consumo_litros_100km / 100) * p.precio_rocafonda
    personal = ((tiempo_conduccion_total_min + tiempo_manipulacion[p.pedido] + p.esperas) / 60) * coste_hora_total
    consumible = consumibles[p.pedido]
    peajes_totales = p.peajes * 4

    coste_total = coste_vehiculo + combustible + personal + consumible + peajes_totales + p.parking

    resultado = {
        "km_totales": round(km_totales, 2),
        "coste_vehiculo": round(coste_vehiculo, 2),
        "combustible": round(combustible, 2),
        "personal": round(personal, 2),
        "consumibles": round(consumible, 2),
        "peajes": round(peajes_totales, 2),
        "parking": round(p.parking, 2),
        "coste_total": round(coste_total, 2)
    }

    if p.tarifa_cliente_eur_km is not None:
        ingreso = km_totales * p.tarifa_cliente_eur_km
        beneficio = ingreso - coste_total
        margen = (beneficio / ingreso * 100) if ingreso > 0 else 0
        resultado.update({
            "ingreso": round(ingreso, 2),
            "beneficio": round(beneficio, 2),
            "margen_pct": round(margen, 2)
        })

    return resultado
