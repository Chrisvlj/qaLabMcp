# PRD — Laboratorio 12: Servidor MCP Local con OpenCode

**Versión:** 1.0
**Fecha:** 24 de junio de 2026
**Tipo de documento:** Product Requirements Document (PRD)
**Audiencia:** Instructores, estudiantes QA/Dev, revisores de laboratorio
**Duración sugerida:** 60 minutos
**Entrega:** Vence hoy a las 23:00

---

## 1. Resumen ejecutivo

Este laboratorio tiene como objetivo que el participante construya, registre y consuma un **servidor MCP (Model Context Protocol) local en Python**, expuesto vía `stdio`, y lo invoque desde **OpenCode** en modo Agent. El laboratorio reemplaza el cliente original (GitHub Copilot Chat) por **OpenCode** como cliente MCP, manteniendo intacta la arquitectura del protocolo: un servidor `server.py` que expone *tools* y un cliente que las descubre e invoca.

Se añade además una capa de **pruebas automatizadas con Playwright** para validar de forma reproducible que las tools responden correctamente cuando se invocan desde la interfaz de OpenCode, complementando (no sustituyendo) la evidencia manual exigida por la rúbrica.

---

## 2. Objetivo del laboratorio

Demostrar que **OpenCode (cliente)** puede descubrir e invocar *tools* expuestas por `server.py` (servidor) a través del protocolo **MCP por stdio**, y validar ese comportamiento tanto manualmente como con pruebas automatizadas E2E (Playwright).

---

## 3. Alcance

### Incluye
- Construcción de un servidor MCP local con `FastMCP` (Python).
- Registro del servidor en la configuración MCP de OpenCode.
- Ejecución de 3 tools base + 4 retos prácticos desde OpenCode en modo Agent.
- Suite de pruebas Playwright que automatiza la verificación de las tools desde la UI de OpenCode (o su interfaz web/CLI con salida observable).
- Evidencia documentada (capturas, prompts, resultados) en un repositorio GitHub.

### No incluye
- Despliegue del servidor MCP en un entorno remoto o productivo.
- Autenticación OAuth/remote MCP (queda fuera de alcance; este laboratorio es 100% local vía stdio).
- Pruebas de carga o performance del servidor MCP.

---

## 4. Cambios respecto a la versión original del laboratorio

| Aspecto | Versión original | Versión adaptada (este PRD) |
|---|---|---|
| Cliente MCP | GitHub Copilot Chat (modo Agent, VS Code) | **OpenCode** (modo Agent) |
| Archivo de configuración del cliente | `.vscode/mcp.json` | `opencode.json` (o `.opencode/mcp.json`, según versión de OpenCode) — ver sección 6.2 |
| Verificación de tools | Manual desde el panel de Copilot Chat | Manual desde OpenCode **+ automatizada con Playwright** |
| Evidencia | Capturas de pantalla únicamente | Capturas de pantalla + reporte HTML de Playwright (`playwright-report/`) |

> **Nota:** OpenCode soporta servidores MCP locales vía stdio de forma nativa, igual que VS Code + Copilot. La arquitectura cliente-servidor del protocolo MCP no cambia; solo cambia el cliente que descubre e invoca las tools.

---

## 5. Requisitos previos

- **Editor/cliente:** OpenCode instalado y con sesión/modelo configurado (en modo Agent).
- **Carpeta de proyecto:** `qaLabMcp` abierta como carpeta raíz (no solo el archivo).
- **Python:** instalado en el sistema (`python --version` debe responder).
- **Extensión Python** en el editor (si OpenCode corre embebido en VS Code) o intérprete Python accesible en el `PATH`.
- **SDK MCP:** instalar con:
  ```bash
  python -m pip install "mcp[cli]"
  ```
- **Node.js y npm** (para Playwright):
  ```bash
  node --version
  npm --version
  ```
- **Playwright:**
  ```bash
  npm init playwright@latest
  ```

---

## 6. Estructura final esperada del repositorio

```
qaLabMcp/
├── server.py
├── datos_prueba.json
├── opencode.json                  # registro del servidor MCP para OpenCode
├── tests/
│   └── mcp-tools.spec.ts          # pruebas Playwright
├── playwright.config.ts
├── evidencias/
│   ├── prueba-A-validar_cliente.png
│   ├── prueba-B-generar_caso_prueba.png
│   ├── prueba-C-calcular_percentil_simple.png
│   ├── reto-1-clasificar_error_http.png
│   ├── reto-2-evaluar_sla.png
│   ├── reto-3-validar_respuesta_api.png
│   └── reto-4-buscar_cliente.png
├── playwright-report/             # generado automáticamente
└── README.md
```

### 6.1 `server.py` — servidor base

Servidor `FastMCP` nombrado `"qaLabMcp"`, con 3 tools iniciales:

1. `validar_cliente(cip, telefono, email)` — valida y normaliza datos de un cliente.
2. `generar_caso_prueba(endpoint, metodo, escenario)` — genera un caso de prueba funcional.
3. `calcular_percentil_simple(valores, percentil)` — calcula un percentil simple.

Debe compilar sin errores:
```bash
python -m py_compile server.py
```

### 6.2 Registro del servidor en OpenCode

A diferencia de VS Code + Copilot (que usa `.vscode/mcp.json`), OpenCode registra servidores MCP en su propio archivo de configuración, típicamente `opencode.json` en la raíz del proyecto (o en la configuración global de OpenCode, según la versión instalada). Estructura equivalente a la usada en VS Code:

```jsonc
{
  "mcp": {
    "qaLabMcp": {
      "type": "local",
      "command": ["python", "server.py"],
      "enabled": true
    }
  }
}
```

> **Importante:** verificar en la documentación oficial de OpenCode (`opencode.ai/docs`) el nombre exacto de la clave de configuración y la ubicación del archivo para la versión instalada en el laboratorio, ya que estos detalles pueden variar entre releases. El equipo del laboratorio debe confirmar el formato exacto antes de la sesión.

**Regla de oro (idéntica a la versión original):** no ejecutar `python server.py` manualmente en una terminal aparte. OpenCode debe administrar el proceso `stdio` del servidor (arrancarlo, mantenerlo vivo y cerrarlo).

### 6.3 `datos_prueba.json`

Archivo JSON con clientes de prueba, usado por el Reto 4 (`buscar_cliente`).

---

## 7. Requerimientos funcionales

### RF-1 — Servidor MCP base
El servidor debe exponer exactamente 3 tools funcionales vía FastMCP, nombradas y firmadas como se indica en la sección 6.1, y debe compilar sin errores.

### RF-2 — Registro y arranque desde el cliente
El servidor debe iniciar exclusivamente desde el flujo nativo de OpenCode (comando de gestión de servidores MCP / "Start Server" equivalente), sin requerir una terminal manual.

### RF-3 — Descubrimiento e invocación desde OpenCode (modo Agent)
OpenCode debe listar las 3 tools del servidor y permitir invocarlas mediante prompts en lenguaje natural, devolviendo respuestas estructuradas.

**Casos de prueba obligatorios:**

| ID | Prompt | Tool esperada | Resultado esperado |
|---|---|---|---|
| A | Validar cliente con CIP 12345, teléfono 6677-8899, correo prueba@demo.com | `validar_cliente` | Datos validados y normalizados |
| B | Generar caso de prueba para `POST /api/login` con credenciales inválidas | `generar_caso_prueba` | Caso de prueba funcional estructurado |
| C | Calcular percentil 95 de `[120,130,150,300,90,100,500,220]` | `calcular_percentil_simple` | Valor numérico del percentil 95 |

### RF-4 — Retos prácticos (tools adicionales)

Cada tool se agrega **antes** de `if __name__ == "__main__":` y requiere reiniciar el servidor desde OpenCode tras guardarla.

| Reto | Nivel | Tool | Firma | Caso de prueba |
|---|---|---|---|---|
| 1 | Básico | `clasificar_error_http` | `(status_code)` → Éxito / Redirección / Error del cliente / Error del servidor | `500` → "Error del servidor" |
| 2 | Intermedio | `evaluar_sla` | `(p95_ms, limite_ms)` → cumple (bool) + diferencia en ms | `p95=480, limite=500` → cumple=true |
| 3 | Intermedio | `validar_respuesta_api` | `(status_code, tiempo_ms, limite_ms, tiene_token)` → válido solo si código 2xx, tiempo ≤ límite y `tiene_token=true` | `200, 350, 500, true` → válido=true |
| 4 | Avanzado | `buscar_cliente` | `(cip)` → lee `datos_prueba.json` y devuelve el cliente o mensaje de "no encontrado" | CIP existente → datos del cliente; CIP inexistente → mensaje claro |

### RF-5 — Pruebas automatizadas con Playwright

Se añade una suite de pruebas E2E con Playwright que automatiza la verificación de las tools desde la interfaz observable de OpenCode (o desde un wrapper de prueba si OpenCode no expone una UI web estable para automatizar — ver Anexo A).

**Casos cubiertos por la suite (`tests/mcp-tools.spec.ts`):**

1. El servidor `qaLabMcp` aparece listado y en estado "running" en el panel de servidores MCP.
2. Las 3 tools base son visibles/descubribles desde el cliente.
3. Ejecución de la prueba A (`validar_cliente`) y verificación de que la respuesta contiene los campos normalizados esperados.
4. Ejecución de la prueba B (`generar_caso_prueba`) y verificación de estructura del caso de prueba devuelto.
5. Ejecución de la prueba C (`calcular_percentil_simple`) y verificación del valor numérico del percentil 95.
6. Ejecución de los 4 retos prácticos con sus respectivos casos de prueba (status 500, SLA 480/500, validación API 200/350/500/true, búsqueda de cliente por CIP).
7. Captura automática de pantalla (`page.screenshot()`) en cada paso clave, guardada en `evidencias/`, como respaldo del proceso manual.

### RF-6 — Evidencia y documentación
Cada prueba y reto debe quedar documentado con: tool visible, prompt utilizado y resultado devuelto, en formato legible dentro del repositorio (capturas + reporte HTML de Playwright).

---

## 8. Requerimientos no funcionales

- **Reproducibilidad:** cualquier persona debe poder clonar el repo, instalar dependencias (`pip` y `npm`) y reproducir tanto el laboratorio manual como la suite Playwright sin pasos ocultos.
- **Aislamiento de procesos:** el proceso del servidor MCP debe ser gestionado únicamente por el cliente (OpenCode), nunca por una terminal manual paralela.
- **Tiempo de ejecución:** la suite Playwright completa debe ejecutarse en menos de 3 minutos en un entorno estándar de laboratorio.
- **Portabilidad:** la configuración debe funcionar en Windows (entorno base del laboratorio original) sin cambios de ruta hardcodeados.

---

## 9. Flujo de trabajo (60 minutos sugeridos)

| Fase | Tiempo | Actividad |
|---|---|---|
| 1. Setup | 10 min | Abrir carpeta `qaLabMcp`, instalar `mcp[cli]`, instalar Playwright |
| 2. Servidor base | 10 min | Crear `server.py` con las 3 tools, compilar con `py_compile` |
| 3. Registro y conexión | 10 min | Crear `opencode.json`, iniciar servidor desde OpenCode |
| 4. Pruebas manuales (A, B, C) | 10 min | Ejecutar los 3 prompts desde OpenCode Agent, capturar evidencia |
| 5. Retos prácticos | 15 min | Implementar y probar los 4 retos, incluyendo `datos_prueba.json` |
| 6. Pruebas Playwright | 5 min | Ejecutar `npx playwright test`, revisar reporte HTML |

---

## 10. Entregables

1. Repositorio GitHub con:
   - `server.py`
   - `opencode.json`
   - `datos_prueba.json`
   - `tests/mcp-tools.spec.ts` y `playwright.config.ts`
   - Carpeta `evidencias/` con capturas de cada prueba y reto
   - Reporte Playwright (`playwright-report/index.html`) o link al artifact de CI, si aplica
   - `README.md` con instrucciones de ejecución (manual + automatizada)
2. Evidencia de cada prueba y reto: captura de la tool visible en OpenCode, prompt usado y resultado devuelto.

---

## 11. Criterios de aceptación (alineados a la rúbrica, 100 pts)

| Criterio | Peso | Condición de "Excelente" |
|---|---|---|
| Servidor MCP base (3 tools con FastMCP) | 20% | Las 3 tools funcionan, `server.py` compila sin errores, `FastMCP` nombrado correctamente como `"qaLabMcp"` |
| Registro y conexión (`opencode.json` + arranque nativo) | 20% | Configuración correcta (stdio, comando, args) y el servidor inicia desde el flujo de OpenCode sin usar terminal manual |
| Ejecución desde OpenCode en modo Agent (pruebas A, B, C) | 20% | Las tools aparecen descubiertas y las 3 pruebas devuelven respuestas estructuradas correctas |
| Retos prácticos (4 tools adicionales) | 20% | Los 4 retos implementados y probados con los casos indicados, incluyendo lectura de `datos_prueba.json` |
| Evidencias y documentación | 20% | Evidencia completa (manual + Playwright) de cada prueba y reto, organizada y legible en el repo |

---

## 12. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| OpenCode no expone una UI estable para automatizar con Playwright (a diferencia de una webview de VS Code) | Alto | Ver Anexo A: estrategia alterna de automatización vía CLI/wrapper HTTP de prueba |
| Diferencias de configuración MCP entre versiones de OpenCode | Medio | Validar contra `opencode.ai/docs` antes de iniciar el laboratorio; documentar versión exacta usada |
| Conflicto de proceso stdio si se ejecuta `python server.py` manualmente | Medio | Reforzar la regla en instrucciones y en el README; Playwright no debe lanzar el server por su cuenta |
| Falta de evidencia por capturas manuales olvidadas | Medio | La suite Playwright genera capturas automáticas como respaldo (RF-5, punto 7) |

---

## Anexo A — Nota técnica sobre Playwright y OpenCode

Playwright automatiza navegadores y, por extensión, interfaces web. Si OpenCode se ejecuta como una extensión embebida en VS Code (con su propia webview) o expone un modo servidor web/local, la suite puede apuntar directamente a esa interfaz. Si en la versión instalada OpenCode opera principalmente como **CLI/TUI** sin superficie web estable, se recomienda:

- Construir un **wrapper de pruebas mínimo** (página HTML simple o servidor de prueba) que se comunique con el mismo servidor MCP (`server.py`) vía stdio/subprocess, replicando las invocaciones de tools que se harían desde OpenCode, y usar Playwright para validar esa capa.
- Mantener las pruebas manuales desde OpenCode como la fuente de verdad para la rúbrica (secciones 7 y 10), usando Playwright como capa de **regresión automatizada complementaria**, no como sustituto de la evidencia exigida.

Se recomienda confirmar la superficie de automatización disponible en la versión de OpenCode del laboratorio antes de fijar el diseño final de `tests/mcp-tools.spec.ts`.
