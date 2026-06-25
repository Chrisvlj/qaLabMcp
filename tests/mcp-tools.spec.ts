import { test, expect } from '@playwright/test';
import { execSync } from 'child_process';
import { writeFileSync, unlinkSync } from 'fs';
import path from 'path';
import os from 'os';

const WRAPPER_PATH = path.join(__dirname, '..', 'test_wrapper.py');

function callPythonFunction(functionName: string, args: Record<string, unknown>): Record<string, unknown> {
  const tmpFile = path.join(os.tmpdir(), `mcp_test_${Date.now()}.json`);
  
  try {
    writeFileSync(tmpFile, JSON.stringify(args), 'utf-8');
    const command = `py "${WRAPPER_PATH}" ${functionName} "${tmpFile}"`;
    
    const result = execSync(command, {
      encoding: 'utf-8',
      cwd: process.cwd()
    });
    
    return JSON.parse(result.trim());
  } finally {
    try {
      unlinkSync(tmpFile);
    } catch {}
  }
}

test.describe('MCP Server - qaLabMcp', () => {
  test('TC-01: El servidor MCP está disponible', async () => {
    const serverPath = require('path').join(__dirname, '..', 'server.py');
    expect(require('fs').existsSync(serverPath)).toBe(true);
  });

  test('TC-02: Tool validar_cliente funciona correctamente', async () => {
    const result = callPythonFunction('validar_cliente', {
      cip: '12345',
      telefono: '6677-8899',
      email: 'prueba@demo.com'
    });

    expect(result).toBeDefined();
    expect(result.valido).toBe(true);
    expect(result.cip).toBe('12345');
    expect(result.telefono).toBe('6677-8899');
    expect(result.email).toBe('prueba@demo.com');
  });

  test('TC-03: Tool generar_caso_prueba funciona correctamente', async () => {
    const result = callPythonFunction('generar_caso_prueba', {
      endpoint: '/api/login',
      metodo: 'POST',
      escenario: 'credenciales inválidas'
    });

    expect(result).toBeDefined();
    expect(result.endpoint).toBe('/api/login');
    expect(result.metodo).toBe('POST');
    expect(result.escenario).toBe('credenciales inválidas');
    expect(result.pasos).toBeDefined();
    expect(result.pasos.length).toBeGreaterThanOrEqual(3);
  });

  test('TC-04: Tool calcular_percentil_simple funciona correctamente', async () => {
    const result = callPythonFunction('calcular_percentil_simple', {
      valores: [120, 130, 150, 300, 90, 100, 500, 220],
      percentil: 95
    });

    expect(result).toBeDefined();
    expect(result.percentil).toBe(95);
    expect(result.valor).toBe(430);
    expect(result.cantidad_valores).toBe(8);
  });

  test('TC-05: Tool clasificar_error_http funciona correctamente', async () => {
    const result = callPythonFunction('clasificar_error_http', {
      status_code: 500
    });

    expect(result).toBeDefined();
    expect(result.status_code).toBe(500);
    expect(result.clasificacion).toBe('Error del servidor');
  });

  test('TC-06: Tool evaluar_sla funciona correctamente', async () => {
    const result = callPythonFunction('evaluar_sla', {
      p95_ms: 480,
      limite_ms: 500
    });

    expect(result).toBeDefined();
    expect(result.p95_ms).toBe(480);
    expect(result.limite_ms).toBe(500);
    expect(result.cumple).toBe(true);
    expect(result.diferencia_ms).toBe(20);
  });

  test('TC-07: Tool validar_respuesta_api funciona correctamente', async () => {
    const result = callPythonFunction('validar_respuesta_api', {
      status_code: 200,
      tiempo_ms: 350,
      limite_ms: 500,
      tiene_token: true
    });

    expect(result).toBeDefined();
    expect(result.status_code).toBe(200);
    expect(result.tiempo_ms).toBe(350);
    expect(result.limite_ms).toBe(500);
    expect(result.tiene_token).toBe(true);
    expect(result.valido).toBe(true);
  });

  test('TC-08: Tool buscar_cliente funciona correctamente (CIP existente)', async () => {
    const result = callPythonFunction('buscar_cliente', {
      cip: '12345'
    });

    expect(result).toBeDefined();
    expect(result.encontrado).toBe(true);
    expect(result.cliente).toBeDefined();
    expect(result.cliente.cip).toBe('12345');
  });

  test('TC-09: Tool buscar_cliente funciona correctamente (CIP inexistente)', async () => {
    const result = callPythonFunction('buscar_cliente', {
      cip: '99999'
    });

    expect(result).toBeDefined();
    expect(result.encontrado).toBe(false);
    expect(result.mensaje).toContain('no encontrado');
  });
});
