from mcp.server.fastmcp import FastMCP
import json
import os

mcp = FastMCP("qaLabMcp")

@mcp.tool()
def validar_cliente(cip: str, telefono: str, email: str) -> dict:
    """
    Valida y normaliza datos de un cliente.
    
    Args:
        cip: Código de identificación del cliente
        telefono: Número de teléfono
        email: Correo electrónico
    
    Returns:
        dict con datos validados y normalizados
    """
    errores = []
    
    if not cip or not cip.strip():
        errores.append("CIP no puede estar vacío")
    
    telefono_limpio = telefono.replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
    if not telefono_limpio.isdigit() or len(telefono_limpio) < 8:
        errores.append("Teléfono inválido (debe tener al menos 8 dígitos)")
    
    if "@" not in email or "." not in email:
        errores.append("Email inválido")
    
    if errores:
        return {"valido": False, "errores": errores}
    
    return {
        "valido": True,
        "cip": cip.strip().upper(),
        "telefono": f"{telefono_limpio[:4]}-{telefono_limpio[4:8]}",
        "email": email.lower().strip()
    }

@mcp.tool()
def generar_caso_prueba(endpoint: str, metodo: str, escenario: str) -> dict:
    """
    Genera un caso de prueba funcional.
    
    Args:
        endpoint: Endpoint a probar (ej: /api/login)
        metodo: Método HTTP (GET, POST, PUT, DELETE)
        escenario: Descripción del escenario a probar
    
    Returns:
        dict con el caso de prueba estructurado
    """
    metodo = metodo.upper()
    
    caso = {
        "id": f"CP-{metodo}-{endpoint.replace('/', '-').strip('-')}",
        "endpoint": endpoint,
        "metodo": metodo,
        "escenario": escenario,
        "pasos": [
            f"1. Preparar datos de prueba para {endpoint}",
            f"2. Enviar petición {metodo} a {endpoint}",
            "3. Validar respuesta según escenario"
        ],
        "resultado_esperado": "Respuesta HTTP coherente con el escenario"
    }
    
    return caso

@mcp.tool()
def calcular_percentil_simple(valores: list, percentil: int) -> dict:
    """
    Calcula un percentil simple de una lista de valores.
    
    Args:
        valores: Lista de valores numéricos
        percentil: Percentil a calcular (0-100)
    
    Returns:
        dict con el valor del percentil
    """
    if not valores:
        return {"error": "La lista de valores está vacía"}

    if percentil < 0 or percentil > 100:
        return {"error": "El percentil debe estar entre 0 y 100"}

    try:
        valores_numericos = [float(v) for v in valores]
    except (TypeError, ValueError):
        return {"error": "Todos los valores deben ser numericos"}

    valores_ordenados = sorted(valores_numericos)
    n = len(valores_ordenados)
    
    posicion = (percentil / 100) * (n - 1)
    posicion_entera = int(posicion)
    posicion_decimal = posicion - posicion_entera
    
    if posicion_entera >= n - 1:
        valor = valores_ordenados[-1]
    else:
        valor = valores_ordenados[posicion_entera] + posicion_decimal * (
            valores_ordenados[posicion_entera + 1] - valores_ordenados[posicion_entera]
        )
    
    return {
        "percentil": percentil,
        "valor": round(valor, 2),
        "valores_entrada": valores,
        "cantidad_valores": n
    }

@mcp.tool()
def clasificar_error_http(status_code: int) -> dict:
    """
    Clasifica un código de estado HTTP.
    
    Args:
        status_code: Código de estado HTTP
    
    Returns:
        dict con la clasificación del error
    """
    if 200 <= status_code < 300:
        clasificacion = "Éxito"
    elif 300 <= status_code < 400:
        clasificacion = "Redirección"
    elif 400 <= status_code < 500:
        clasificacion = "Error del cliente"
    elif 500 <= status_code < 600:
        clasificacion = "Error del servidor"
    else:
        clasificacion = "Código desconocido"
    
    return {
        "status_code": status_code,
        "clasificacion": clasificacion
    }

@mcp.tool()
def evaluar_sla(p95_ms: int, limite_ms: int) -> dict:
    """
    Evalúa si un percentil 95 cumple con el SLA establecido.
    
    Args:
        p95_ms: Valor del percentil 95 en milisegundos
        limite_ms: Límite del SLA en milisegundos
    
    Returns:
        dict con resultado de la evaluación
    """
    cumple = p95_ms <= limite_ms
    diferencia_ms = limite_ms - p95_ms
    
    return {
        "p95_ms": p95_ms,
        "limite_ms": limite_ms,
        "cumple": cumple,
        "diferencia_ms": diferencia_ms
    }

@mcp.tool()
def validar_respuesta_api(status_code: int, tiempo_ms: int, limite_ms: int, tiene_token: bool) -> dict:
    """
    Valida si una respuesta de API cumple con los criterios establecidos.
    
    Args:
        status_code: Código de estado HTTP
        tiempo_ms: Tiempo de respuesta en milisegundos
        limite_ms: Límite máximo de tiempo permitido
        tiene_token: Si la respuesta contiene token de autenticación
    
    Returns:
        dict con resultado de la validación
    """
    es_exito = 200 <= status_code < 300
    tiempo_ok = tiempo_ms <= limite_ms
    token_ok = tiene_token
    
    valido = es_exito and tiempo_ok and token_ok
    
    return {
        "status_code": status_code,
        "tiempo_ms": tiempo_ms,
        "limite_ms": limite_ms,
        "tiene_token": tiene_token,
        "es_exito": es_exito,
        "tiempo_ok": tiempo_ok,
        "token_ok": token_ok,
        "valido": valido
    }

@mcp.tool()
def buscar_cliente(cip: str) -> dict:
    """
    Busca un cliente por su CIP en datos_prueba.json.
    
    Args:
        cip: Código de identificación del cliente a buscar
    
    Returns:
        dict con los datos del cliente o mensaje de no encontrado
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    archivo_datos = os.path.join(script_dir, "datos_prueba.json")
    
    try:
        with open(archivo_datos, 'r', encoding='utf-8') as f:
            datos = json.load(f)
    except FileNotFoundError:
        return {"error": "Archivo datos_prueba.json no encontrado"}
    except json.JSONDecodeError:
        return {"error": "Error al leer datos_prueba.json"}
    
    clientes = datos.get("clientes", [])
    
    for cliente in clientes:
        if cliente.get("cip") == cip:
            return {
                "encontrado": True,
                "cliente": cliente
            }
    
    return {
        "encontrado": False,
        "mensaje": f"Cliente con CIP {cip} no encontrado"
    }

if __name__ == "__main__":
    mcp.run(transport="stdio")
