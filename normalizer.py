from datetime import datetime


def detectar_fuente(raw):
    claves = set(raw.keys())
    if {"tx_id", "value", "curr", "state", "ts"}.issubset(claves):
        return "pos_tienda"
    if {"transaction_id", "amount_cents", "currency_code", "status", "created_at"}.issubset(claves):
        return "pasarela_online"
    if {"id", "amount", "currency", "status", "date"}.issubset(claves):
        return "banco_transferencia"
    return "desconocida"


def normalizar_moneda(valor, mapa_monedas):
    if valor is None:
        return None
    clave = str(valor).strip().lower()
    return mapa_monedas.get(clave)


def normalizar_estado(valor, mapa_estados):
    if valor is None:
        return None
    clave = str(valor).strip().lower()
    return mapa_estados.get(clave)


def normalizar_fecha(valor, formatos):
    if not valor:
        return None
    for formato in formatos:
        try:
            return datetime.strptime(str(valor), formato).date().isoformat()
        except ValueError:
            continue
    return None


def normalizar_transaccion(raw, config):
    fuente = detectar_fuente(raw)
    mapa_monedas = config["currency_map"]
    mapa_estados = config["status_map"]
    formatos_fecha = config["date_formats"]

    if fuente == "pos_tienda":
        tx_id = raw.get("tx_id")
        try:
            monto = float(raw.get("value"))
        except (TypeError, ValueError):
            monto = None
        moneda = normalizar_moneda(raw.get("curr"), mapa_monedas)
        estado = normalizar_estado(raw.get("state"), mapa_estados)
        fecha = normalizar_fecha(raw.get("ts"), formatos_fecha)

    elif fuente == "pasarela_online":
        tx_id = raw.get("transaction_id")
        centavos = raw.get("amount_cents")
        try:
            monto = float(centavos) / 100 if centavos is not None else None
        except (TypeError, ValueError):
            monto = None
        moneda = normalizar_moneda(raw.get("currency_code"), mapa_monedas)
        estado = normalizar_estado(raw.get("status"), mapa_estados)
        fecha = normalizar_fecha(raw.get("created_at"), formatos_fecha)

    elif fuente == "banco_transferencia":
        tx_id = raw.get("id")
        try:
            monto = float(raw.get("amount"))
        except (TypeError, ValueError):
            monto = None
        moneda = normalizar_moneda(raw.get("currency"), mapa_monedas)
        estado = normalizar_estado(raw.get("status"), mapa_estados)
        fecha = normalizar_fecha(raw.get("date"), formatos_fecha)

    else:
        tx_id = raw.get("id") or raw.get("tx_id") or raw.get("transaction_id")
        monto, moneda, estado, fecha = None, None, None, None

    return {
        "id": tx_id,
        "source": fuente,
        "amount": monto,
        "currency": moneda,
        "status": estado,
        "date": fecha,
        "raw": raw,
    }


def normalizar_lote(registros_crudos, config):
    return [normalizar_transaccion(r, config) for r in registros_crudos]
