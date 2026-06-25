import { test, expect } from '@playwright/test';
import path from 'path';
import fs from 'fs';

const EVIDENCIAS_DIR = path.join(__dirname, '..', 'evidencias');

// Renderiza cada .txt de evidencia (captura cruda de la terminal) dentro de
// una ventana de terminal simulada y captura el screenshot PNG. Los .txt son
// la fuente de verdad (contienen la salida real de opencode invocando las
// tools MCP); los PNG son la representacion visual de esa terminal.
const TERMINAL_HTML = (title: string, body: string) => `<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>${title}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Consolas', 'Courier New', monospace; background: #1a1a1a; padding: 20px; }
  .window { background: #0c0c0c; border-radius: 8px; overflow: hidden; box-shadow: 0 8px 24px rgba(0,0,0,0.4); }
  .titlebar { background: #2b2b2b; padding: 8px 14px; display: flex; align-items: center; gap: 8px; border-bottom: 1px solid #1a1a1a; }
  .titlebar .dot { width: 12px; height: 12px; border-radius: 50%; }
  .dot-r { background: #ff5f56; }
  .dot-y { background: #ffbd2e; }
  .dot-g { background: #27c93f; }
  .titlebar .title { color: #9a9a9a; font-size: 12px; margin-left: 10px; }
  .terminal { background: #0c0c0c; color: #cccccc; padding: 18px 22px; font-size: 13px; line-height: 1.55; white-space: pre-wrap; word-break: break-word; }
</style>
</head>
<body>
<div class="window">
  <div class="titlebar">
    <div class="dot dot-r"></div>
    <div class="dot dot-y"></div>
    <div class="dot dot-g"></div>
    <div class="title">${title}</div>
  </div>
  <div class="terminal">${body}</div>
</div>
</body>
</html>`;

const TXTS = [
  'prueba-A-validar_cliente.txt',
  'prueba-B-generar_caso_prueba.txt',
  'prueba-C-calcular_percentil_simple.txt',
  'reto-1-clasificar_error_http.txt',
  'reto-2-evaluar_sla.txt',
  'reto-3-validar_respuesta_api.txt',
  'reto-4-buscar_cliente.txt',
];

for (const txt of TXTS) {
  test(`Captura terminal: ${txt}`, async ({ page }) => {
    const txtPath = path.join(EVIDENCIAS_DIR, txt);
    const raw = fs.readFileSync(txtPath, 'utf-8');
    const title = txt.replace(/\.txt$/, '');
    const html = TERMINAL_HTML(title, raw);

    const htmlPath = path.join(EVIDENCIAS_DIR, `_tmp_${title}.html`);
    fs.writeFileSync(htmlPath, html, 'utf-8');

    const fileUrl = `file:///${htmlPath.replace(/\\/g, '/')}`;
    await page.goto(fileUrl);
    await page.setViewportSize({ width: 1200, height: 1400 });
    await page.waitForLoadState('domcontentloaded');

    const pngPath = path.join(EVIDENCIAS_DIR, txt.replace(/\.txt$/, '.png'));
    await page.screenshot({ path: pngPath, fullPage: true });

    fs.unlinkSync(htmlPath);

    expect(fs.existsSync(pngPath)).toBe(true);
  });
}
