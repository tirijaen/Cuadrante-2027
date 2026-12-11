# CLAUDE.md — Guía de Contexto y Reglas para Claude

Este proyecto gestiona la planificación, auditoría matemática, exportación a Excel y visualización web (PWA) del **Cuadrante Laboral 2027 (Andújar, Jaén)**.

---

## 1. Estado Actual del Proyecto

El cuadrante oficial (`cuadrante_2027_v3.json`) está validado al **100% con 0 errores** mediante `audit_v3_final.py`:
- **Plantilla (9 trabajadores)**:
  - **7 fijos en rotación completa (M, T, N, Festivos)**: `Antonio J`, `Santi M`, `Alberto H`, `Fran Espin`, `Miguel B`, `Paco C`, `A. Leon` — **220 días/año**, **49 noches/año** cada uno ($\Delta = 0$), **48 festivos/fines de semana** (6 trabajadores) y **47** (`A. Leon`, $\Delta = 1$).
  - **Hilario**: **220 días/año** (**121 Mañanas + 99 Tardes**, excepción pactada en la Sesión 21), **0 noches**, **0 festivos**, **0 fines de semana**.
  - **Extra 1** (refuerzo Jun-Sep): **81 días/año** (33 M, 26 T, 22 N, 12 festivos, 5 fines de semana).
- **Último hito (Sesión 19)**: Reubicación del festivo local de Feria al **13 de septiembre** (`solve_v6_feria.py`), asignando Feria diurna (11-13 sep) a `Paco C` (M) y `Antonio J` (T), y Feria nocturna (10-13 sep) a `Extra 1`, manteniendo **0 errores** y **0 fines de semana partidos**.
- **Sesión 20**: Eliminados los bloques de 5 noches de septiembre (Fran Espín y Paco C) con 25 celdas cambiadas entre agosto y octubre (Opción A), sin romper ninguna regla. Ningún bloque de noches fuera de 2–4 en todo el año. Respaldo previo en `checkpoints/pre_sesion20_bloques5/`.
- **Sesión 21**: Permutas pactadas con Hilario (menos tardes de viernes y vísperas) + 1 permuta Miguel/Paco. **Excepciones aprobadas por el usuario**: Hilario queda en 121M/99T y Antonio J (autor del cuadrante, 91M/80T) queda fuera de la paridad de mañanas/tardes; `audit_v3_final.py` lo refleja. Respaldo previo en `checkpoints/pre_sesion21_hilario/`.
- **Entorno Windows**: Python 3.12 en `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` (los alias `python`/`python3` apuntan a la Microsoft Store y no funcionan). Usar `$env:PYTHONIOENCODING="utf-8"` para que la salida con acentos no falle.

---

## 2. Reglas Inmutables (Leyes Sagradas)

Antes de proponer o aplicar cualquier cambio al cuadrante, **lee `REGLAS_OFICIALES_CUADRANTE.md`** (y `.agents/rules/reglas_cuadrante.md`). Reglas críticas que nunca deben romperse:

1. **Jornada anual**: 220 días exactos para los 7 fijos y Hilario; 80–88 días para Extra 1 (solo Jun–Sep).
2. **Noches**: Exactamente **49 noches/año** para cada uno de los 7 fijos; 0 para Hilario. Máximo 7 noches/mes. Bloques habituales de 3 noches (2 o 4 excepcionales; prohibido 1 noche suelta salvo 31 dic, o $\ge 5$ salvo necesidad matemática extrema).
3. **Equidad de festivos y fines de semana**: $\max - \min \le 1$ entre los 7 fijos.
4. **Hilario**: Solo `M` y `T` de lunes a viernes laborables. Nunca `N`, nunca festivos ni fines de semana.
5. **Ergonomía y descansos**:
   - Mínimo **12 horas** entre turnos (nunca `T` seguido de `M`, ni `N` seguido de `M`/`T`).
   - **2 días libres obligatorios** tras finalizar cualquier ciclo de noches.
   - **0 fines de semana partidos**: un fin de semana (Viernes `N` a Domingo `T`) se trabaja completo o se libra completo. El Domingo `N` no cuenta como festivo.
   - Máximo **5 días seguidos** trabajados.
   - Máximo **21 días/mes** en meses sin vacaciones (objetivo 20; nunca 22).
6. **Asignaciones fijas y vacaciones**: Respetar íntegramente las quincenas de vacaciones y festivos asignados en `REGLAS_OFICIALES_CUADRANTE.md` (incluyendo Romería 23–26 abril, Feria 11–13 septiembre, Navidad/Año Nuevo, etc.).

---

## 3. Archivos Clave del Proyecto

- **Datos fuente**:
  - `cuadrante_2027_v3.json`: Matriz oficial del cuadrante (fuente principal).
  - `cuadrante_2027.json`: Copia sincronizada.
  - `Cuadrante 2026 para Agente.xlsx`: Histórico de referencia 2011–2026.
- **Documentación**:
  - `REGLAS_OFICIALES_CUADRANTE.md`: Especificación normativa completa.
  - `HISTORIAL_CONVERSACIONES.md`: Log de decisiones de las sesiones 1 a 19.
  - `HISTORIAL_FESTIVOS_Y_VACACIONES.md`: Histórico de festivos y rotación de vacaciones.
  - `MANUAL_DE_USUARIO.md`: Guía de la aplicación web.
- **Scripts Python** (dependencias en `requirements.txt`: `openpyxl`, `ortools`):
  - `audit_v3_final.py`: Auditoría integral de todas las reglas. **Ejecutar siempre antes y después de cualquier cambio.**
  - `solve_v6_feria.py`: Último optimizador CP-SAT (OR-Tools) usado para resolver/ajustar el cuadrante.
  - `export_v3_deliverables.py`: Regenera `Cuadrante_2027_Andujar.xlsx`, `Cuadrante_2027_Andujar_V3.xlsx`, `cuadrante_2027.json` y `js/cuadrante_data.js` a partir de `cuadrante_2027_v3.json`.
  - `generate_ics_subscriptions.py`: Genera `calendarios/<Trabajador>.ics` para la suscripción webcal desde el móvil (lo llama el exportador).
  - `sync_historical_festivos.py`: Sincroniza el histórico de festivos con `js/historical_data.js`.
  - `restaurar_checkpoint_relevo.py` / `.sh` y `restaurar_punto_oro.py` / `.sh`: Restauración rápida a los backups en `checkpoints/`.
- **Aplicación Web (PWA)**:
  - `index.html`, `infografia.html`, `css/styles.css`, `js/app.js`, `js/cuadrante_data.js`, `js/historical_data.js`, `js/validator.js`, `js/calendar_export.js`, `sw.js`, `manifest.json`.

---

## 4. Comandos y Flujo de Trabajo Obligatorio

```bash
# 1. Instalar dependencias (si es un entorno nuevo)
pip install -r requirements.txt

# 2. Auditar el cuadrante (debe devolver 0 errores y 0 fines de semana partidos)
python3 audit_v3_final.py

# 3. Regenerar Excel, JSON sincronizado y datos web tras editar cuadrante_2027_v3.json
python3 export_v3_deliverables.py

# 4. Previsualizar la PWA en local
python3 -m http.server 8080
```

### Reglas de edición para Claude:
- **No edites `js/cuadrante_data.js` ni los `.xlsx` a mano** si el cambio viene de los turnos: modifica `cuadrante_2027_v3.json` (o usa un script `solve_*.py`) y ejecuta `python3 export_v3_deliverables.py`.
- **Si modificas archivos de la PWA** (`index.html`, `js/*`, `css/*`), incrementa la versión de caché en `sw.js` para evitar caché obsoleta en el navegador.
- **No inventes métricas ni reglas**: verifica siempre con `python3 audit_v3_final.py` y reporta su salida exacta.

