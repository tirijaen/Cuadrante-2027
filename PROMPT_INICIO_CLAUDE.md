# Cómo retomar este proyecto en Claude

Esta carpeta (`exportación/`) es **autónoma** y contiene todo el código, datos, documentación, checkpoints y configuración necesarios para continuar el proyecto con Claude.

---

## Opción 1: Claude Code (CLI o extensión de IDE) — Recomendado
1. Abre una terminal dentro de esta carpeta `exportación/` (o ábrela como workspace en tu IDE) y ejecuta `claude`.
2. Claude Code detectará y leerá automáticamente el archivo **`CLAUDE.md`** de la raíz.
3. Si estás en un entorno nuevo sin dependencias instaladas, ejecuta primero:
   ```bash
   pip install -r requirements.txt
   python3 audit_v3_final.py
   ```

## Opción 2: Claude.ai (Projects en la web/escritorio)
1. Crea un nuevo **Project** en Claude.ai.
2. En **Project Instructions**, copia y pega el contenido de **`CLAUDE.md`**.
3. Sube en **Project Knowledge** los archivos principales que vayas a consultar o editar:
   - `REGLAS_OFICIALES_CUADRANTE.md`
   - `HISTORIAL_CONVERSACIONES.md`
   - `HISTORIAL_FESTIVOS_Y_VACACIONES.md`
   - `cuadrante_2027_v3.json`
   - `audit_v3_final.py`, `solve_v6_feria.py`, `export_v3_deliverables.py`
   - Y los archivos de la PWA (`index.html`, `js/app.js`, `css/styles.css`, etc.) si vas a trabajar en la interfaz web.

---

## Prompt inicial recomendado (copiar y pegar en el primer chat)

```text
Hola Claude. Estoy retomando mi proyecto "Cuadrante Laboral 2027 (Andújar)".
Lee primero `CLAUDE.md` y `REGLAS_OFICIALES_CUADRANTE.md` para conocer todas las reglas inmutables, el estado actual (Sesión 19) y el flujo de trabajo.

Si tienes acceso a terminal, ejecuta `python3 audit_v3_final.py` para verificar que partimos de 0 errores.
Cuando estés listo, confírmame que tienes el contexto cargado y te indico la siguiente tarea.
```

