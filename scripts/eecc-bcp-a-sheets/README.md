# Estados de cuenta BCP → CSV para Google Sheets

Convierte uno o más estados de cuenta del BCP en PDF en un CSV con el formato de la
pestaña de estado de cuenta mensual de la hoja de administración de alquileres.

```bash
python eecc_a_csv.py salida.csv estado-2024.pdf estado-06-2026.pdf estado-07-2026.pdf
```

- Requiere Python 3.10+ y `pdftotext` (paquete `poppler-utils` o `poppler`).
- Los PDFs deben estar **sin contraseña** y pasarse en orden cronológico.
- Un PDF puede contener varios meses (por ejemplo, un consolidado de dos años).

## Columnas de salida

`Fecha de procesamiento, Fecha de valor, Descripción, Cargo / Debe, Abono / Haber,
Saldo, Mes, Año, Inicio_Periodo, Final_Periodo`

- Cada período empieza con una fila `SALDO ANTERIOR` (saldo en la columna Saldo).
- Fechas en `dd/mm/aaaa`; importes con punto decimal y sin separador de miles.
- Los meses sin estado entre dos períodos llevan una fila informativa
  "<Mes> <año> no disponible" con el saldo final previo y el saldo anterior siguiente.

## Garantías

El script se detiene con un error, en lugar de escribir datos dudosos, si:

- un período no cuadra (saldo anterior − cargos + abonos ≠ saldo final, o las sumas no
  coinciden con los totales del PDF);
- no puede decidir si un importe es cargo o abono;
- una página repetida del mismo período tiene contenido distinto;
- el texto y las posiciones del PDF no tienen el mismo número de movimientos.

## Historia

Se usó el 30/09/2026 para cargar 27 períodos (572 movimientos, 601 filas) a la hoja.
La versión actual reproduce byte a byte el CSV que se cargó.
