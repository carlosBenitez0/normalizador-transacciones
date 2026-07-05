from collections import Counter, defaultdict


def calcular_metricas(transacciones):
    total = len(transacciones)
    validas = [t for t in transacciones if t["valid"]]
    invalidas = [t for t in transacciones if not t["valid"]]

    conteo_por_estado = Counter(t["status"] for t in validas if t["status"])

    totales_por_moneda = defaultdict(float)
    for t in validas:
        totales_por_moneda[t["currency"]] += t["amount"]

    conteo_errores = Counter()
    for t in invalidas:
        for err in t["errors"]:
            conteo_errores[err] += 1

    return {
        "total_procesadas": total,
        "total_validas": len(validas),
        "total_invalidas": len(invalidas),
        "conteo_por_estado": dict(conteo_por_estado),
        "totales_por_moneda": {k: round(v, 2) for k, v in totales_por_moneda.items()},
        "conteo_errores": dict(conteo_errores),
    }
