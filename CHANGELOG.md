# Changelog

## Publicación — 2026-12-14

- Documentos de diseño (arquitectura, especificación funcional, especificación técnica
  y guía de construcción) convertidos de Word a Markdown en `docs/`.
- `scripts/eecc-bcp-a-sheets/eecc_a_csv.py`: une los tres scripts de un solo uso de la
  carga DebDept (parse, recon, build) en uno con rutas por parámetro, sin datos reales
  y con los meses faltantes detectados automáticamente. Verificado: reproduce byte a
  byte el CSV cargado el 30/09/2026.
- README, CLAUDE.md, licencia MIT y .gitignore que bloquea datos financieros.
