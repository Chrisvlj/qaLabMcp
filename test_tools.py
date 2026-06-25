#!/usr/bin/env python3
"""
Script de pruebas para las tools del servidor MCP.
Ejecuta las 3 pruebas obligatorias del laboratorio.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server import (
    validar_cliente, generar_caso_prueba, calcular_percentil_simple,
    clasificar_error_http, evaluar_sla, validar_respuesta_api, buscar_cliente
)

def prueba_A():
    """Prueba A: Validar cliente"""
    print("=" * 60)
    print("PRUEBA A: Validar cliente")
    print("Prompt: Validar cliente con CIP 12345, teléfono 6677-8899, correo prueba@demo.com")
    print("=" * 60)
    
    resultado = validar_cliente("12345", "6677-8899", "prueba@demo.com")
    
    print(f"\nResultado:")
    print(f"  Válido: {resultado.get('valido', False)}")
    if resultado.get('valido'):
        print(f"  CIP: {resultado.get('cip')}")
        print(f"  Teléfono: {resultado.get('telefono')}")
        print(f"  Email: {resultado.get('email')}")
    else:
        print(f"  Errores: {resultado.get('errores')}")
    
    assert resultado.get('valido') == True, "La validación debería ser exitosa"
    assert resultado.get('cip') == '12345', "CIP debería ser 12345"
    assert resultado.get('telefono') == '6677-8899', "Teléfono debería ser 6677-8899"
    assert resultado.get('email') == 'prueba@demo.com', "Email debería ser prueba@demo.com"
    
    print("\n[OK] PRUEBA A EXITOSA")
    return True

def prueba_B():
    """Prueba B: Generar caso de prueba"""
    print("\n" + "=" * 60)
    print("PRUEBA B: Generar caso de prueba")
    print("Prompt: Generar caso de prueba para POST /api/login con credenciales inválidas")
    print("=" * 60)
    
    resultado = generar_caso_prueba("/api/login", "POST", "credenciales inválidas")
    
    print(f"\nResultado:")
    print(f"  ID: {resultado.get('id')}")
    print(f"  Endpoint: {resultado.get('endpoint')}")
    print(f"  Método: {resultado.get('metodo')}")
    print(f"  Escenario: {resultado.get('escenario')}")
    print(f"  Pasos: {len(resultado.get('pasos', []))}")
    
    assert resultado.get('endpoint') == '/api/login', "Endpoint debería ser /api/login"
    assert resultado.get('metodo') == 'POST', "Método debería ser POST"
    assert resultado.get('escenario') == 'credenciales inválidas', "Escenario debería ser credenciales inválidas"
    assert len(resultado.get('pasos', [])) >= 3, "Debería tener al menos 3 pasos"
    
    print("\n[OK] PRUEBA B EXITOSA")
    return True

def prueba_C():
    """Prueba C: Calcular percentil"""
    print("\n" + "=" * 60)
    print("PRUEBA C: Calcular percentil 95")
    print("Prompt: Calcular percentil 95 de [120,130,150,300,90,100,500,220]")
    print("=" * 60)
    
    valores = [120, 130, 150, 300, 90, 100, 500, 220]
    resultado = calcular_percentil_simple(valores, 95)
    
    print(f"\nResultado:")
    print(f"  Percentil: {resultado.get('percentil')}")
    print(f"  Valor: {resultado.get('valor')}")
    print(f"  Valores de entrada: {resultado.get('valores_entrada')}")
    print(f"  Cantidad de valores: {resultado.get('cantidad_valores')}")
    
    assert resultado.get('percentil') == 95, "Percentil debería ser 95"
    assert resultado.get('valor') is not None, "Debería tener un valor"
    assert isinstance(resultado.get('valor'), (int, float)), "El valor debería ser numérico"
    
    print(f"\n[OK] PRUEBA C EXITOSA - Percentil 95 = {resultado.get('valor')}")
    return True

def reto_1():
    """Reto 1: Clasificar error HTTP"""
    print("\n" + "=" * 60)
    print("RETO 1: Clasificar error HTTP")
    print("Caso de prueba: status_code = 500 -> Error del servidor")
    print("=" * 60)
    
    resultado = clasificar_error_http(500)
    
    print(f"\nResultado:")
    print(f"  Status Code: {resultado.get('status_code')}")
    print(f"  Clasificacion: {resultado.get('clasificacion')}")
    
    assert resultado.get('status_code') == 500, "Status code debería ser 500"
    assert resultado.get('clasificacion') == 'Error del servidor', "Debería ser Error del servidor"
    
    print("\n[OK] RETO 1 EXITOSO")
    return True

def reto_2():
    """Reto 2: Evaluar SLA"""
    print("\n" + "=" * 60)
    print("RETO 2: Evaluar SLA")
    print("Caso de prueba: p95=480, limite=500 -> cumple=true")
    print("=" * 60)
    
    resultado = evaluar_sla(480, 500)
    
    print(f"\nResultado:")
    print(f"  P95: {resultado.get('p95_ms')} ms")
    print(f"  Limite: {resultado.get('limite_ms')} ms")
    print(f"  Cumple: {resultado.get('cumple')}")
    print(f"  Diferencia: {resultado.get('diferencia_ms')} ms")
    
    assert resultado.get('p95_ms') == 480, "P95 debería ser 480"
    assert resultado.get('limite_ms') == 500, "Límite debería ser 500"
    assert resultado.get('cumple') == True, "Debería cumplir el SLA"
    assert resultado.get('diferencia_ms') == 20, "Diferencia debería ser 20"
    
    print("\n[OK] RETO 2 EXITOSO")
    return True

def reto_3():
    """Reto 3: Validar respuesta API"""
    print("\n" + "=" * 60)
    print("RETO 3: Validar respuesta API")
    print("Caso de prueba: 200, 350, 500, true -> valido=true")
    print("=" * 60)
    
    resultado = validar_respuesta_api(200, 350, 500, True)
    
    print(f"\nResultado:")
    print(f"  Status Code: {resultado.get('status_code')}")
    print(f"  Tiempo: {resultado.get('tiempo_ms')} ms")
    print(f"  Limite: {resultado.get('limite_ms')} ms")
    print(f"  Tiene token: {resultado.get('tiene_token')}")
    print(f"  Es exito: {resultado.get('es_exito')}")
    print(f"  Tiempo OK: {resultado.get('tiempo_ok')}")
    print(f"  Token OK: {resultado.get('token_ok')}")
    print(f"  Valido: {resultado.get('valido')}")
    
    assert resultado.get('status_code') == 200, "Status code debería ser 200"
    assert resultado.get('tiempo_ms') == 350, "Tiempo debería ser 350"
    assert resultado.get('limite_ms') == 500, "Límite debería ser 500"
    assert resultado.get('tiene_token') == True, "Debería tener token"
    assert resultado.get('valido') == True, "Debería ser válido"
    
    print("\n[OK] RETO 3 EXITOSO")
    return True

def reto_4():
    """Reto 4: Buscar cliente"""
    print("\n" + "=" * 60)
    print("RETO 4: Buscar cliente")
    print("Caso de prueba: CIP existente -> datos del cliente")
    print("=" * 60)
    
    resultado = buscar_cliente("12345")
    
    print(f"\nResultado:")
    print(f"  Encontrado: {resultado.get('encontrado')}")
    if resultado.get('encontrado'):
        cliente = resultado.get('cliente', {})
        print(f"  CIP: {cliente.get('cip')}")
        print(f"  Nombre: {cliente.get('nombre')}")
        print(f"  Telefono: {cliente.get('telefono')}")
        print(f"  Email: {cliente.get('email')}")
    
    assert resultado.get('encontrado') == True, "Debería encontrar el cliente"
    assert resultado.get('cliente', {}).get('cip') == '12345', "CIP debería ser 12345"
    
    print("\n[OK] RETO 4 EXITOSO (CIP existente)")
    
    print("\n" + "=" * 60)
    print("RETO 4: Buscar cliente (CIP inexistente)")
    print("Caso de prueba: CIP inexistente -> mensaje de no encontrado")
    print("=" * 60)
    
    resultado2 = buscar_cliente("99999")
    
    print(f"\nResultado:")
    print(f"  Encontrado: {resultado2.get('encontrado')}")
    print(f"  Mensaje: {resultado2.get('mensaje')}")
    
    assert resultado2.get('encontrado') == False, "No debería encontrar el cliente"
    assert 'no encontrado' in resultado2.get('mensaje', '').lower(), "Mensaje debería indicar no encontrado"
    
    print("\n[OK] RETO 4 EXITOSO (CIP inexistente)")
    return True

def main():
    print("\n" + "=" * 60)
    print("LABORATORIO 12 - PRUEBAS DE TOOLS MCP")
    print("=" * 60)
    
    try:
        prueba_A()
        prueba_B()
        prueba_C()
        reto_1()
        reto_2()
        reto_3()
        reto_4()
        
        print("\n" + "=" * 60)
        print("TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE")
        print("=" * 60)
        return 0
    except AssertionError as e:
        print(f"\n[ERROR] ERROR EN PRUEBA: {e}")
        return 1
    except Exception as e:
        print(f"\n[ERROR] ERROR INESPERADO: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
