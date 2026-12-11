# OFTALMO·TEST — Autoevaluación de Oftalmología

Web de autoevaluación con preguntas redactadas **solo** a partir de los apuntes de la carpeta «OFTALMOLOGÍA / APUNTES 1ª VUELTA». Funciona sola en GitHub Pages: sin cuentas, sin servidor y sin depender de Claude. El progreso se guarda en tu navegador (`localStorage`, clave `oftalmo-autoeval-v1`) y se puede exportar o importar desde la propia web.

## Contenido

- **28 temas**: 25 con preguntas y 3 pendientes de apuntes (**T18, T27 y T28**). Los pendientes aparecen como tarjetas con borde discontinuo y no entran en el simulacro.
- **575 preguntas**: 375 de test, 125 de respuesta corta y 75 de desarrollo (15 + 5 + 3 por tema).
- Test por tema, repaso de fallos y simulacro de examen con temporizador opcional.
- Cada corrección cita el tema y el apartado del que sale la pregunta.

| Bloque | Temas |
|---|---|
| Bases del aparato visual | 1 |
| Órbita, párpados y vía lagrimal | 2–4 |
| Refracción y motilidad ocular | 5–7 |
| Segmento anterior | 8–11 |
| Glaucoma | 12–13 |
| Neurooftalmología | 14–15 |
| Retina y vítreo | 16–20 (18 pendiente) |
| Ojo y enfermedad sistémica | 21–23 |
| Urgencias y diagnóstico diferencial | 24–26 |
| Temas 27 y 28 | 27–28 (pendientes) |

## Archivos

- `index.html`: la aplicación (HTML, CSS y JS en un solo archivo).
- `preguntas.json`: el banco de preguntas. **Es el único archivo que hay que tocar para añadir temas.**
- `progreso/importar.html`: página auxiliar para importar o exportar el progreso.
- `tests/`: validador del banco y pruebas automáticas del navegador.

## Abrirla en local

Con doble clic no funciona (usa `fetch` para leer `preguntas.json`). Desde la carpeta del repositorio:

```bash
python3 -m http.server 8000
```

y abre <http://localhost:8000>.

## Publicarla en GitHub Pages

1. En GitHub: **Settings → Pages**.
2. En *Build and deployment* elige **Deploy from a branch**, rama `main`, carpeta `/ (root)`, y guarda.
3. A los pocos minutos estará en `https://cristinarodriguezvalero24-pixel.github.io/Oftalmolog-a/` (el progreso del despliegue se ve en la pestaña *Actions*). Si no ves cambios, recarga con Ctrl+F5.

## Cómo añadir los temas pendientes (T18, T27, T28)

Los tres temas ya existen en `preguntas.json` con `"pendiente": true` y una lista de preguntas vacía, por ejemplo:

```json
{ "n": 18, "titulo": "Tema 18 · pendiente de apuntes", "archivo": "", "bloque": "Retina y vítreo",
  "pendiente": true, "preguntas": [] }
```

Para completarlos:

1. Sube el PDF del tema a la carpeta «APUNTES 1ª VUELTA» de Drive.
2. Pídele a Claude: *«Añade las preguntas del T18 a la web de Oftalmología»* (con este repositorio seleccionado).
3. Claude lee el PDF y, dentro del objeto del tema en `preguntas.json`:
   - pone el título real en `titulo`, el nombre del PDF en `archivo` y, si hace falta, cambia el `bloque`;
   - **borra** la línea `"pendiente": true`;
   - rellena `preguntas` con 15 de test, 5 cortas y 3 de desarrollo, con IDs `t18-1`, `t18-2`… correlativos.
4. Ejecuta `node tests/validar_preguntas.mjs` (debe acabar con 0 errores) y las pruebas de `tests/`, y sube el cambio a `main`.

No hace falta tocar `index.html`: la tarjeta del tema se activa sola, el tema entra en el simulacro y los contadores («temas practicados», número de PDF, lista de pendientes) se recalculan a partir de `preguntas.json`. El progreso que ya tengas guardado **no se pierde**, porque las preguntas existentes conservan sus IDs.

Si prefieres hacerlo a mano, sigue el formato del resto de temas del archivo. El validador avisa de los errores típicos: IDs repetidos o no correlativos, un tema con preguntas que sigue marcado como pendiente, respuestas cortas que no aceptan su propia respuesta modelo o textos demasiado largos.

## Comprobaciones

```bash
node tests/validar_preguntas.mjs            # 28 temas (3 pendientes), 575 preguntas, 0 errores
python3 tests/test_navegacion_y_test_por_tema.py
python3 tests/test_simulacro.py
python3 tests/test_simulacro_tiempo.py
```

Las pruebas de Python necesitan Playwright (`pip install playwright` y `playwright install chromium`, o la variable `CHROME_PATH` apuntando a un Chrome instalado) y usan los puertos 8765–8767.
