"""Genera la disposición final de los tres paneles (capítulo de diseño de la memoria).

Lee la posición, el tipo, el título y los campos de cada visual de los ficheros visual.json del informe (PowerBI/,
formato PBIR) y los dibuja como un esquema de cajas a escala sobre el lienzo de 1280 x 720. No inventa nada: si
cambia el informe, se vuelve a ejecutar. Mismo estilo que gen_modelo_conceptual.py.
Uso: python3 trabajo_en_curso/generadores/gen_paneles_diseno.py
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
PAGINAS = RAIZ / "PowerBI/CMI_Educacion_Primaria.Report/definition/pages"
SALIDA = RAIZ / "Documentation/Docu_Final/Memoria/Latex_Memoria/imagenes/diseno"

E = 2
MARGEN = 12
ANCHO, ALTO = 1280, 720
# Lato: carpeta de Linux (paquete fonts-lato) o de Windows; se usa la primera que exista
FUENTES = next((c for c in ("/usr/share/fonts/truetype/lato/", "C:/Windows/Fonts/",
                            str(Path.home() / "AppData/Local/Microsoft/Windows/Fonts") + "/")
                if (Path(c) / "Lato-Regular.ttf").exists()), "/usr/share/fonts/truetype/lato/")
TINTA = (40, 40, 40)
GRIS = (110, 110, 110)
CABECERA = (232, 232, 232)
FONDO_VISUAL = (248, 248, 248)
ANCHO_TITULO_TABLA = 150  # columna del título a la izquierda de las tablas (gen_pbir.py)
AVISO = (191, 0, 0)  # color del «Aviso:» del informe (#BF0000, rojo del Departament d'Educació)

TIPOS = {
    "card": "Tarjeta",
    "slicer": "Segmentador",
    "lineChart": "Gráfico de líneas",
    "clusteredBarChart": "Barras agrupadas",
    "hundredPercentStackedBarChart": "Barras apiladas al 100 %",
    "tableEx": "Tabla",
    "pivotTable": "Matriz",
    "columnChart": "Columnas apiladas",
}
PAGINAS_SALIDA = {
    "Estrategico_Departamento": "panel_estrategico.png",
    "Tactico_Inspeccion": "panel_tactico.png",
    "Operativo_Direccion_Centro": "panel_operativo.png",
    "Calidad_Datos": "panel_calidad.png",
}


def fuente(tam, peso="Regular"):
    return ImageFont.truetype(f"{FUENTES}Lato-{peso}.ttf", int(tam * E))


def r(*v):
    return [(x + MARGEN) * E for x in v]


def literal(objetos, nombre, prop):
    """Valor literal de una propiedad de formato (por ejemplo, el texto del título) o None."""
    for o in objetos.get(nombre, []):
        valor = o.get("properties", {}).get(prop, {}).get("expr", {}).get("Literal", {}).get("Value")
        if valor is not None:
            return valor.strip("'")
    return None


def campos(visual):
    """Nombres visibles de los campos del visual: el alias si existe, si no la columna o la medida."""
    nombres = []
    for rol in visual.get("query", {}).get("queryState", {}).values():
        for p in rol.get("projections", []):
            campo = p.get("field", {})
            prop = (campo.get("Measure") or campo.get("Column") or {}).get("Property")
            nombre = p.get("displayName") or prop
            if nombre and nombre not in nombres:
                nombres.append(nombre)
    return nombres


def partir(texto, f, ancho):
    """Divide el texto en líneas que caben en el ancho (en píxeles de la imagen)."""
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if f.getlength(prueba) <= ancho * E or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def escribir(d, x, y, ancho, texto, tam, peso="Regular", color=TINTA, interlinea=1.25, max_lineas=None):
    f = fuente(tam, peso)
    lineas = partir(texto, f, ancho)
    if max_lineas and len(lineas) > max_lineas:
        lineas = lineas[:max_lineas]
        lineas[-1] = lineas[-1].rstrip(".,;") + "…"
    for i, linea in enumerate(lineas):
        d.text(r(x, y + i * tam * interlinea), linea, font=f, fill=color)
    return y + len(lineas) * tam * interlinea


def cuadro_texto(d, v, x, y, w, h):
    """Cuadro de texto (cabecera o aviso): se reproducen sus párrafos con el peso y el color del informe.
    El texto que no cabe en la altura del cuadro se corta con «…», como hace el informe. Si el cuadro tiene
    color de fondo (la franja roja de las cabeceras), se dibuja y el texto va en blanco."""
    fondo = None
    for o in v["visual"].get("visualContainerObjects", {}).get("background", []):
        valor = o.get("properties", {}).get("color", {}).get("solid", {}).get("color", {})
        fondo = valor.get("expr", {}).get("Literal", {}).get("Value", "").strip("'") or None
    borde = literal(v["visual"].get("visualContainerObjects", {}), "border", "show") == "true"
    if fondo:
        d.rectangle(r(x, y, x + w, y + h), fill=fondo, outline=TINTA if borde else None, width=E + 1)
    # Texto blanco solo sobre fondo oscuro (la franja roja); sobre fondos claros (caja del título de una tabla,
    # caja del aviso), oscuro
    oscuro = bool(fondo) and sum(int(fondo[i:i + 2], 16) for i in (1, 3, 5)) < 3 * 128
    titulo_tabla = v["name"].endswith("_titulo")
    yy = y + 4
    for par in v["visual"].get("objects", {}).get("general", [{}])[0].get("properties", {}).get("paragraphs", []):
        runs = par.get("textRuns", [])
        primero = runs[0] if runs else {}
        estilo = primero.get("textStyle", {})
        tam_pt = float(estilo.get("fontSize", "10pt").rstrip("pt"))
        # Las cabeceras con fondo siguen el tamaño real (1 pt = 4/3 px, interlineado 1,2), para ver si el texto
        # cabe en su altura como en Power BI
        real = bool(fondo) and not titulo_tabla  # cabecera y caja del aviso: tamaño real, para ver si cabe
        if real:
            tam = round(tam_pt * 4 / 3)
        elif fondo:  # caja del título de una tabla: mismos tamaños que los títulos de los demás visuales
            tam = 19 if tam_pt >= 11 else 16
        else:
            tam = 26 if tam_pt >= 14 else 17
        il = 1.2 if real else 1.25
        caben = int((y + h - yy) // (tam * il))
        if caben < 1:
            break
        if primero.get("value", "").startswith("Aviso:"):
            d.text(r(x + 4, yy), "Aviso:", font=fuente(tam, "Bold"), fill=AVISO)
            resto = " ".join(t["value"].strip() for t in runs[1:])
            ancho_aviso = fuente(tam, "Bold").getlength("Aviso: ") / E
            peso_resto = "Bold" if runs[-1].get("textStyle", {}).get("fontWeight") == "bold" else "Regular"
            yy = escribir(d, x + 4 + ancho_aviso, yy, w - 8 - ancho_aviso, resto, tam, peso_resto, interlinea=il,
                          max_lineas=caben)
        else:
            texto = "".join(t["value"] for t in runs)
            peso = ("Bold" if estilo.get("fontWeight") == "bold"
                    else "Italic" if estilo.get("fontStyle") == "italic" else "Regular")
            tinta = "white" if oscuro else (TINTA if peso == "Bold" else GRIS)
            margen = 6 if fondo else 0
            ancho = (ANCHO_TITULO_TABLA - 16) if titulo_tabla else (w - 8 - margen)
            yy = escribir(d, x + 4 + margen, yy, ancho, texto, tam, peso, tinta, interlinea=il, max_lineas=caben)
        yy += 2


def visual(d, v):
    pos = v["position"]
    x, y, w, h = pos["x"], pos["y"], pos["width"], pos["height"]
    tipo = v["visual"]["visualType"]
    if tipo == "textbox":
        cuadro_texto(d, v, x, y, w, h)
        return
    contenedor = v["visual"].get("visualContainerObjects", {})
    titulo = literal(contenedor, "title", "text") or ""
    subtitulo = literal(contenedor, "subTitle", "text")
    sin_borde = literal(contenedor, "border", "show") == "false"  # tabla dentro de la caja de su título
    d.rectangle(r(x + 2, y + 2, x + w - 2, y + h - 2), fill=FONDO_VISUAL, outline=None if sin_borde else TINTA,
                width=E + 1)
    if tipo == "slicer":
        tam_titulo = 19
        while tam_titulo > 13 and fuente(tam_titulo, "Bold").getlength(titulo) / E > w - 20:
            tam_titulo -= 1  # el título del segmentador se reduce hasta caber, como en Power BI con su letra
        escribir(d, x + 10, y + 6, w - 20, titulo, tam_titulo, "Bold", max_lineas=1)
        if literal(v["visual"].get("objects", {}), "data", "mode") == "Basic":
            # Lista con casillas: se dibuja una casilla vacía por cada valor que deja el filtro del segmentador
            valores = [val[0]["Literal"]["Value"].strip("'")
                       for f in v.get("filterConfig", {}).get("filters", [])
                       for c in f.get("filter", {}).get("Where", [])
                       for val in c["Condition"].get("In", {}).get("Values", [])]
            xx = x + 10
            for valor in valores or ["(valores)"]:
                tam = 16
                while tam > 10 and xx + 17 + fuente(tam).getlength(valor) / E > x + w - 8:
                    tam -= 1  # la etiqueta de la casilla se reduce hasta caber en el segmentador
                d.rectangle(r(xx, y + 29, xx + 11, y + 40), fill="white", outline=GRIS, width=E)
                d.text(r(xx + 17, y + 25), valor, font=fuente(tam), fill=TINTA)
                xx += 30 + fuente(tam).getlength(valor) / E
        else:
            d.rectangle(r(x + 10, y + 34, x + w - 10, y + h - 8), fill="white", outline=GRIS, width=E)
            d.polygon(r(x + w - 30, y + 38, x + w - 18, y + 38, x + w - 24, y + 45), fill=GRIS)
        return
    yy = escribir(d, x + 10, y + 7, w - 20, titulo, 19, "Bold", max_lineas=3)
    if subtitulo:
        caben = max(1, min(2, int((y + h - 6 - (yy + 1)) // (16 * 1.25))))
        yy = escribir(d, x + 10, yy + 1, w - 20, subtitulo, 16, "Italic", GRIS, max_lineas=caben)
    if tipo == "card":
        return
    d.line(r(x + 10, yy + 6, x + w - 10, yy + 6), fill=GRIS, width=E)
    yy += 16
    yy = escribir(d, x + 10, yy, w - 20, TIPOS.get(tipo, tipo), 18, "Italic", GRIS)
    escribir(d, x + 10, yy + 4, w - 20, "Campos: " + "; ".join(campos(v["visual"])), 17, color=GRIS,
             max_lineas=6)


SALIDA.mkdir(parents=True, exist_ok=True)
for carpeta, nombre in PAGINAS_SALIDA.items():
    img = Image.new("RGB", ((ANCHO + 2 * MARGEN) * E, (ALTO + 2 * MARGEN) * E), "white")
    d = ImageDraw.Draw(img)
    d.rectangle(r(0, 0, ANCHO, ALTO), outline=TINTA, width=2 * E)
    # Los cuadros de texto van debajo: en el informe la cabecera ocupa todo el ancho y los segmentadores se le superponen
    visuales = [json.loads(f.read_text(encoding="utf-8"))
                for f in sorted((PAGINAS / carpeta / "visuals").glob("*/visual.json"))]
    for v in sorted(visuales, key=lambda v: v["visual"]["visualType"] != "textbox"):
        visual(d, v)
    img.save(SALIDA / nombre, optimize=True)
    print(f"Diagrama creado: {SALIDA / nombre}")
