"""Convierte estados de cuenta BCP (PDF) en un CSV para la hoja de administración.

Uso:
    python eecc_a_csv.py salida.csv estado1.pdf [estado2.pdf ...]

Los PDFs se pasan en orden cronológico. Requiere `pdftotext` (poppler-utils).

Cómo funciona:
1. `pdftotext -layout` da el texto de cada movimiento (fechas, descripción, importe,
   marca "*" o "1"), el saldo anterior, los totales y el saldo final de cada período.
2. `pdftotext -bbox-layout` da la posición x de cada palabra. Con ella se reconstruye
   la fila en una rejilla de ancho fijo (el PDF usa Courier) y la columna donde
   termina el importe decide si es cargo o abono.
3. Cada período se concilia: suma de cargos y abonos == totales del PDF y
   saldo anterior - cargos + abonos == saldo final. Si no cuadra, se detiene.
4. Páginas repetidas del mismo período se comprueban idénticas y se omiten.
5. Los meses sin estado entre dos períodos se marcan con una fila informativa.
"""

import csv
import html
import re
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal

MESES = {"ENE": 1, "FEB": 2, "MAR": 3, "ABR": 4, "MAY": 5, "JUN": 6, "JUL": 7,
         "AGO": 8, "SET": 9, "SEP": 9, "OCT": 10, "NOV": 11, "DIC": 12}
NOMBRES = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
           "Septiembre", "Octubre", "Noviembre", "Diciembre"]
ABREV = ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"]
ULTIMO_DIA = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
ENCABEZADO = ["Fecha de procesamiento", "Fecha de valor", "Descripción", "Cargo / Debe",
              "Abono / Haber", "Saldo", "Mes", "Año", "Inicio_Periodo", "Final_Periodo"]

# Rejilla de la fuente monoespaciada del BCP (puntos PDF)
ANCHO_CARACTER = 7.2
X_PRIMERA_COLUMNA = 36.85
X_FECHA_VALOR = 80.05
# Columna (en caracteres) donde termina el importe según su tipo
FIN_CARGO = 54
FIN_ABONO = 73

FILA = re.compile(r"^\s+(\d{2})([A-Z]{3}) (\d{2})([A-Z]{3}) (.*?)\s*$")
IMPORTE = re.compile(r"(\d{1,3}(?:,\d{3})*\.\d{2})")
PERIODO = re.compile(r"DEL\s+(\d\d/\d\d/\d\d)\s+AL\s+(\d\d/\d\d/\d\d)")
PALABRA = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" '
                     r'yMax="[\d.]+">(.*?)</word>')


def pdftotext(pdf, *opciones):
    r = subprocess.run(["pdftotext", *opciones, pdf, "-"], capture_output=True, text=True,
                       check=True)
    return r.stdout


def decimal(texto):
    return Decimal(texto.replace(",", ""))


def leer_periodos(texto):
    """Períodos con saldo anterior, movimientos, totales y saldo final (texto -layout)."""
    lineas = texto.split("\n")
    periodos, actual = [], None
    for i, linea in enumerate(lineas):
        m = PERIODO.search(linea)
        if m:
            per = (m.group(1), m.group(2))
            if actual is None or actual["per"] != per:
                actual = {"per": per, "filas": []}
                periodos.append(actual)
            elif actual.get("cerrado"):
                # El mismo período otra vez después de cerrado: página repetida
                actual = {"per": per, "filas": [], "repetido": True}
                periodos.append(actual)
            continue
        if actual is None:
            continue
        if "SALDO ANTERIOR" in linea:
            actual["anterior"] = decimal(IMPORTE.findall(linea)[-1])
            continue
        if "TOTAL MOVIMIENTO" in linea:
            importes = IMPORTE.findall(linea)
            if importes:
                actual["totales"] = [decimal(x) for x in importes]
            continue
        if linea.strip() == "SALDO" and "TOTAL MOVIMIENTO" in "".join(lineas[i - 3:i]):
            for siguiente in lineas[i:i + 3]:
                importes = IMPORTE.findall(siguiente)
                if importes:
                    actual["final"] = decimal(importes[-1])
                    actual["cerrado"] = True
                    break
            continue
        m = FILA.match(linea)
        if m:
            importes = list(IMPORTE.finditer(linea))
            if len(importes) != 1:
                raise ValueError(f"fila con {len(importes)} importes: {linea!r}")
            imp = importes[0]
            desc, marca = linea[m.start(5):imp.start()].strip(), ""
            mm = re.match(r"^(.*?)\s{3,}(\*|1)$", desc)
            if mm:
                desc, marca = mm.group(1).strip(), mm.group(2)
            actual["filas"].append({"proceso": m.group(1) + m.group(2),
                                    "valor": m.group(3) + m.group(4), "desc": desc,
                                    "marca": marca, "importe": decimal(imp.group(1))})
    return periodos


def filas_en_rejilla(bbox):
    """Cada fila de movimiento reconstruida en la rejilla monoespaciada (texto -bbox)."""
    salida = []
    for pagina in re.split(r"<page ", bbox)[1:]:
        filas = defaultdict(list)
        for m in PALABRA.finditer(pagina):
            x, y, x2 = float(m.group(1)), float(m.group(2)), float(m.group(3))
            filas[round(y, 1)].append((x, x2, html.unescape(m.group(4))))
        for y in sorted(filas):
            palabras = sorted(filas[y])
            if not (len(palabras) >= 3 and abs(palabras[0][0] - X_PRIMERA_COLUMNA) < 0.2
                    and abs(palabras[1][0] - X_FECHA_VALOR) < 0.2
                    and re.fullmatch(r"\d\d[A-Z]{3}", palabras[0][2])):
                continue
            buf = []
            for x, x2, t in palabras:
                col = (x - X_PRIMERA_COLUMNA) / ANCHO_CARACTER
                if abs(col - round(col)) > 0.02 or abs((x2 - x) / ANCHO_CARACTER - len(t)) > 0.02:
                    raise ValueError(f"palabra fuera de la rejilla: {t!r}")
                col = round(col)
                if len(buf) > col:
                    raise ValueError(f"palabras superpuestas: {t!r}")
                buf += [" "] * (col - len(buf)) + list(t)
            salida.append("".join(buf))
    return salida


def leer_pdf(pdf):
    periodos = leer_periodos(pdftotext(pdf, "-layout"))
    rejilla = iter(filas_en_rejilla(pdftotext(pdf, "-bbox-layout")))
    for p in periodos:
        for f in p["filas"]:
            linea = next(rejilla)
            f["linea"], f["fin"] = linea, len(linea)
    if next(rejilla, None) is not None:
        raise ValueError(f"{pdf}: hay más filas en la rejilla que movimientos")
    return periodos


def sin_repetidos(periodos):
    unicos = []
    for p in periodos:
        if p.get("repetido"):
            previo = next(x for x in unicos if x["per"] == p["per"])
            if ([f["linea"] for f in previo["filas"]] != [f["linea"] for f in p["filas"]]
                    or previo["anterior"] != p["anterior"] or previo["final"] != p["final"]):
                raise ValueError(f"período {p['per']} repetido con contenido distinto")
            continue
        unicos.append(p)
    return unicos


def fecha_completa(ddmmaa):
    d, m, a = ddmmaa.split("/")
    return f"{d}/{m}/20{a}"


def fecha_movimiento(token, per):
    """'06SET' -> '06/09/2024', deduciendo el año del período (maneja dic-ene)."""
    _, mi, ai = per[0].split("/")
    _, mf, af = per[1].split("/")
    m, d = MESES[token[2:]], token[:2]
    if m == int(mf):
        a = int(af)
    elif m == int(mi):
        a = int(ai)
    else:
        a = int(ai) if m < int(mi) else int(ai) - 1
    return f"{d}/{m:02d}/20{a:02d}"


def importe(x):
    return f"{x:.2f}"


def mes_siguiente(mes, anio):
    return (1, anio + 1) if mes == 12 else (mes + 1, anio)


def filas_meses_faltantes(previo, siguiente):
    """Fila informativa por cada mes sin estado entre dos períodos consecutivos."""
    _, m, a = previo["per"][0].split("/")
    _, m2, a2 = siguiente["per"][0].split("/")
    mes, anio = mes_siguiente(int(m), 2000 + int(a))
    fin = (int(m2), 2000 + int(a2))
    filas = []
    ref = (f"saldo final {ABREV[int(m)]}-{2000 + int(a)}: {previo['final']:,.2f}; "
           f"saldo anterior {ABREV[fin[0]]}-{fin[1]}: {siguiente['anterior']:,.2f}")
    while (mes, anio) != fin:
        ultimo = ULTIMO_DIA[mes] + (mes == 2 and anio % 4 == 0)
        filas.append(["", "", f"{NOMBRES[mes]} {anio} no disponible: no se cuenta con el "
                      f"estado de cuenta BCP de este mes ({ref})", "", "", "", NOMBRES[mes],
                      str(anio), f"01/{mes:02d}/{anio}", f"{ultimo}/{mes:02d}/{anio}"])
        mes, anio = mes_siguiente(mes, anio)
    return filas


def construir(periodos):
    filas = []
    for i, p in enumerate(periodos):
        ini, fin = fecha_completa(p["per"][0]), fecha_completa(p["per"][1])
        mes, anio = int(p["per"][0][3:5]), 2000 + int(p["per"][0][6:8])
        filas.append([ini, "", "SALDO ANTERIOR", "", "", importe(p["anterior"]),
                      NOMBRES[mes], str(anio), ini, fin])
        cargos = abonos = Decimal(0)
        for f in p["filas"]:
            if f["fin"] == FIN_CARGO:
                cg, ab = importe(f["importe"]), ""
                cargos += f["importe"]
            elif f["fin"] == FIN_ABONO:
                cg, ab = "", importe(f["importe"])
                abonos += f["importe"]
            else:
                raise ValueError(f"no se sabe si es cargo o abono: {f['linea']!r}")
            filas.append([fecha_movimiento(f["proceso"], p["per"]),
                          fecha_movimiento(f["valor"], p["per"]), f["desc"], cg, ab, "",
                          NOMBRES[mes], str(anio), ini, fin])
        if [cargos, abonos] != p["totales"] or p["anterior"] - cargos + abonos != p["final"]:
            raise ValueError(f"el período {p['per']} no cuadra: cargos {cargos}, abonos {abonos}")
        if i + 1 < len(periodos):
            filas += filas_meses_faltantes(p, periodos[i + 1])
    return filas


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().split("\n\n")[1], file=sys.stderr)
        return 2
    salida, pdfs = argv[0], argv[1:]
    periodos = sin_repetidos([p for pdf in pdfs for p in leer_pdf(pdf)])
    filas = construir(periodos)
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(ENCABEZADO)
        w.writerows(filas)
    n = sum(1 for f in filas if f[3] or f[4])
    print(f"{len(periodos)} períodos, {n} movimientos, {len(filas)} filas -> {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
