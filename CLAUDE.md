# Sistema de Gestión de Propiedades (Joel)

Contexto para retomar este proyecto con Claude Code. Léelo al inicio de cada sesión.

## Reglas de trabajo con Joel

- Responder siempre en español, con explicaciones breves y un ejemplo concreto por opción.
- Pedir permiso antes de cualquier cambio o edición.
- Verificar el estado real antes de afirmar algo; no afirmar que algo funciona sin ejecutarlo.
- Repositorio PÚBLICO: nunca versionar datos reales (estados de cuenta, CSV, nombres de
  inquilinos, números de cuenta, direcciones). El .gitignore bloquea csv/pdf/pkl/xlsx.
- Los datos financieros que ya están en Google Drive/Sheets nunca se modifican ni
  eliminan desde Claude; esos cambios los hace Joel a mano.

## Estado (14/12/2026)

- `docs/`: diseño completo (mayo 2026), convertido de Word a Markdown al publicar.
  El sistema NO se ha construido: no hay backend, frontend ni base de datos.
- `docs/04-guia-construccion-claude-code.md` está escrita para alguien sin experiencia
  y fija versiones de mayo 2026 (Python 3.10, FastAPI 0.111, Ubuntu). Si se construye,
  revisar versiones y adaptar a la máquina real de Joel (Linux con uv).
- `scripts/eecc-bcp-a-sheets/eecc_a_csv.py`: usado el 30/09/2026 para cargar la
  pestaña DebDept de la hoja "Tabla de Administración de Alquiler de Propiedades"
  (cuenta BCP de los departamentos). Unificado al publicar a partir de tres scripts
  de un solo uso; se verificó que reproduce byte a byte el CSV cargado.
- La escritura en Sheets se hizo con updateCells y valores tipados (fechas como
  número de serie, importes como números), no con update_values, para que la hoja
  sume y filtre bien.

## Relación con otros proyectos

- `finanzas-personales` ya tiene un lector de PDF BCP con conciliación, deduplicación
  y pruebas. Si se construye el SGP, reutilizarlo en vez del script de `scripts/`.
