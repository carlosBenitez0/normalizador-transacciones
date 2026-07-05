def validar_transaccion(tx, config):
    errores = []

    if not tx.get("id"):
        errores.append("id_faltante")

    if tx.get("source") == "desconocida":
        errores.append("fuente_no_reconocida")

    monto = tx.get("amount")
    if monto is None:
        errores.append("monto_invalido")
    elif monto <= 0:
        errores.append("monto_no_positivo")

    moneda = tx.get("currency")
    if moneda is None or moneda not in config["supported_currencies"]:
        errores.append("moneda_no_soportada")

    if tx.get("status") is None:
        errores.append("estado_no_reconocido")

    if tx.get("date") is None:
        errores.append("fecha_invalida")

    tx["valid"] = len(errores) == 0
    tx["errors"] = errores
    return tx


def validar_lote(transacciones, config):
    return [validar_transaccion(tx, config) for tx in transacciones]
