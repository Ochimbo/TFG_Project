"""Genera el informe PBIR CMI_Educacion_Primaria.Report (contrato §8).

Solo reescribe lo que es suyo: `definition/`, `definition.pbir` y `StaticResources/`. Los ficheros que
añade Power BI Desktop al guardar (`.platform`, `.pbi/`) se conservan (DECISIONES.md, D-19).
"""
import json
import shutil
import sys
from pathlib import Path

TRABAJO = Path(__file__).resolve().parents[1]
REPORT = TRABAJO.parent / "PowerBI/CMI_Educacion_Primaria.Report"
THEME_SRC = TRABAJO / "referencias_pbir/ejemplos/pbipdemo/r01/StaticResources/SharedResources/BaseThemes/CY24SU10.json"
# Tema propio (RNF05): colores de la web del Departament d'Educació (rojo #BF0000, texto #333333, gris #666666,
# bordes #DDDDDD, fondo #F5F5F5) y, en los gráficos, una paleta apta para daltonismo con contraste de 3:1 o más.
CUSTOM_THEME_SRC = TRABAJO / "generadores/tema_educacio.json"
CUSTOM_THEME = "CMI_Educacio_Generalitat.json"
VERSION_IMPORT = {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"}
ROJO = "#BF0000"
# Aviso de la cabecera con aspecto de comentario de Markdown: fondo claro y barra granate a la izquierda
FONDO_AVISO = "#FDF2F2"
BARRA_AVISO = "#7A0000"
ANCHO_BARRA_AVISO = 5
TEXTO = "#333333"
TEXTO_SECUNDARIO = "#666666"
FUENTE = "Arial"
REFS_OUT = TRABAJO / "generadores/pbir_referencias.json"

BASE = "https://developer.microsoft.com/json-schemas/fabric/item/report"
SCH_PBIR = f"{BASE}/definitionProperties/2.0.0/schema.json"
SCH_VERSION = f"{BASE}/definition/versionMetadata/1.0.0/schema.json"
SCH_REPORT = f"{BASE}/definition/report/3.0.0/schema.json"
SCH_PAGES = f"{BASE}/definition/pagesMetadata/1.0.0/schema.json"
SCH_PAGE = f"{BASE}/definition/page/2.0.0/schema.json"
SCH_VISUAL = f"{BASE}/definition/visualContainer/2.4.0/schema.json"

M = "_Medidas"
REFS = set()


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def txt(value):
    return "'" + value.replace("'", "''") + "'"


def color(hex_value):
    return {"solid": {"color": lit(txt(hex_value))}}


def col(entity, prop):
    REFS.add((entity, prop, "Column"))
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas(prop, entity=M):
    REFS.add((entity, prop, "Measure"))
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def field_ids(field):
    kind = next(iter(field))
    return field[kind]["Expression"]["SourceRef"]["Entity"], field[kind]["Property"]


def proj(field, display=None, active=None):
    entity, prop = field_ids(field)
    p = {"field": field, "queryRef": f"{entity}.{prop}", "nativeQueryRef": display or prop}
    if display:
        p["displayName"] = display
    if active is not None:
        p["active"] = active
    return p


def container_objects(title, subtitle=None, alt=None):
    vco = {"title": [{"properties": {"show": lit("true"), "text": lit(txt(title))}}]}
    if subtitle:
        vco["subTitle"] = [{"properties": {"show": lit("true"), "text": lit(txt(subtitle))}}]
    vco["general"] = [{"properties": {"altText": lit(txt(alt or title))}}]
    return vco


def visual(name, pos, vis, filters=None):
    v = {"$schema": SCH_VISUAL, "name": name, "position": pos, "visual": vis}
    if filters:
        v["filterConfig"] = {"filters": filters}
    return v


class Layout:
    def __init__(self):
        self.n = 0

    def pos(self, x, y, w, h):
        self.n += 1
        x, y, w, h = (int(v) if float(v).is_integer() else round(v, 1) for v in (x, y, w, h))
        return {"x": x, "y": y, "z": self.n * 1000, "height": h, "width": w, "tabOrder": self.n * 1000}


def slicer(name, pos, field, display, sync_group, single=False, default_in=None, solo=None, casilla=False,
           solo_excluye=False):
    """Segmentador desplegable o, con casilla=True, lista con casillas de verificación y sin «Seleccionar todo».

    default_in: valores seleccionados al abrir el informe. Se guardan como selección del segmentador
    (objects.general.filter), igual que en los ejemplos oficiales de PBIR. No deben ir en filterConfig:
    un filtro de objeto visual sobre un segmentador restringe la lista de valores que ofrece (D-D08).
    solo: (campo, valores) para restringir a propósito los valores de la lista (filtro de objeto visual);
    con solo_excluye=True, la lista ofrece todos los valores menos esos.
    """
    objects = {
        "data": [{"properties": {"mode": lit("'Basic'" if casilla else "'Dropdown'")}}],
        "header": [{"properties": {"show": lit("false")}}],
    }
    if single:
        objects["selection"] = [{"properties": {"singleSelect": lit("true")}}]
    elif casilla:
        objects["selection"] = [{"properties": {"singleSelect": lit("false"),
                                                "selectAllCheckboxEnabled": lit("false")}}]
        # Lista en horizontal: una sola fila de casillas, sin la barra de desplazamiento vertical
        objects["general"] = [{"properties": {"orientation": lit("1D")}}]
    if default_in is not None:
        seleccion = categorical_filter(f"f_{name}_seleccion", field, default_in)["filter"]
        objects["general"] = [{"properties": {"filter": {"filter": seleccion}}}]
    vis = {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proj(field, display, active=True)]}}},
        "objects": objects,
        "visualContainerObjects": container_objects(display, alt=f"Segmentador de {display.lower()}"),
        "syncGroup": {"groupName": sync_group, "fieldChanges": True, "filterChanges": True},
        "drillFilterOtherVisuals": True,
    }
    filters = [categorical_filter(f"f_{name}_solo", solo[0], solo[1], negate=solo_excluye)] if solo else None
    return visual(name, pos, vis, filters)


def slicer_anio(name, pos):
    """Segmentador de año: un solo año, 2025 al abrir y sin 2020 en la lista (no hubo prueba)."""
    return slicer(name, pos, f_anio(), "Año", "Anio", single=True, default_in=ANIO_DEFECTO,
                  solo=(col("DimAnio", "TieneConvocatoria"), ["true"]))


def slicer_evolucion(name, pos):
    """Casilla para quitar 2020 de los gráficos de evolución (D-D08). La lista solo ofrece el valor
    «Solo años con prueba (sin 2020)» (filtro de objeto visual), así que el segmentador se ve como una sola casilla:
    sin marcar, 2020 sale como hueco; marcada, desaparece del eje. Los KPIs temporales saltan 2020 en ambos casos
    (IndiceConvocatoria)."""
    tipo = col("DimAnio", "TipoConvocatoria")
    return slicer(name, pos, tipo, "Gráficos de evolución", "TipoConvocatoria",
                  solo=(tipo, [txt("Solo años con prueba (sin 2020)")]), casilla=True)


def card(name, pos, measure, title, subtitle=None, alt=None, value_size=20):
    vis = {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proj(meas(measure), title)]}}},
        "objects": {
            "labels": [{"properties": {"fontSize": lit(f"{value_size}D"), "labelDisplayUnits": lit("1D")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": container_objects(title, subtitle, alt or f"Tarjeta: {title}"),
        "drillFilterOtherVisuals": True,
    }
    return visual(name, pos, vis)


def textbox(name, pos, paragraphs, alt, fondo=None, borde=None):
    vco = {
        "title": [{"properties": {"show": lit("false")}}],
        "general": [{"properties": {"altText": lit(txt(alt))}}],
    }
    if fondo:
        vco["background"] = [{"properties": {"show": lit("true"), "color": color(fondo), "transparency": lit("0D")}}]
    if borde:
        vco["border"] = [{"properties": {"show": lit("true"), "color": color(borde), "radius": lit("4D")}}]
    vis = {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]},
        "visualContainerObjects": vco,
        "drillFilterOtherVisuals": True,
    }
    return visual(name, pos, vis)


def run(text, size, bold=False, colour=TEXTO, italic=False):
    style = {"fontFamily": FUENTE, "fontSize": f"{size}pt", "color": colour}
    if bold:
        style["fontWeight"] = "bold"
    if italic:
        style["fontStyle"] = "italic"
    return {"value": text, "textStyle": style}


def header(name, pos, title, subtitle, size=16, nota=None):
    """Cabecera de cada panel: franja roja del Departament d'Educació con el texto en blanco (contraste 6,5:1).
    El subtítulo lleva el aviso de las limitaciones de los datos (RF15); nota, una tercera línea opcional."""
    parrafos = [
        {"textRuns": [run(title, size, bold=True, colour="#FFFFFF")]},
        {"textRuns": [run(subtitle, max(size - 6, 9), colour="#FFFFFF")]},
    ]
    if nota:
        parrafos.append({"textRuns": [run(nota, max(size - 6, 9), colour="#FFFFFF")]})
    alt = f"{title}. {subtitle}" + (f" {nota}" if nota else "")
    return textbox(name, pos, parrafos, alt=alt, fondo=ROJO)


X_AVISO = 640  # la caja del aviso ocupa la parte derecha de la cabecera (el título más largo acaba hacia el 560)


def caja_aviso(name, L, v, aviso, nota=None):
    """Aviso de las limitaciones de los datos (RF15) a la derecha del título, con el aspecto de un comentario de
    Markdown: caja de fondo claro con una barra vertical granate a la izquierda (otro cuadro de texto estrecho).
    El título «Avisos» en granate y negrita, el aviso en gris oscuro y la nota de los niveles, si la hay, en cursiva."""
    y, h = Y_CABECERA + 4, H_CABECERA - 8
    v.append(textbox(f"{name}_barra", L.pos(X_AVISO, y, ANCHO_BARRA_AVISO, h), [{"textRuns": [run(" ", 6)]}],
                     alt="Barra del aviso", fondo=BARRA_AVISO))
    parrafos = [{"textRuns": [run("Avisos", 9, bold=True, colour=BARRA_AVISO)]},  # título de la caja
                {"textRuns": [run(aviso, 9)]}]
    if nota:
        parrafos.append({"textRuns": [run(nota, 9, colour=TEXTO_SECUNDARIO, italic=True)]})
    x = X_AVISO + ANCHO_BARRA_AVISO
    v.append(textbox(name, L.pos(x, y, X0 + ANCHO - x - 4, h), parrafos,
                     alt="Avisos: " + aviso + (f" {nota}" if nota else ""), fondo=FONDO_AVISO))


LEYENDA = {"show": lit("true"), "position": lit("'Top'"), "showTitle": lit("false")}


def line_chart(name, pos, category, ys, title, series=None, subtitle=None, alt=None):
    # showAll: el eje muestra también las categorías sin datos, así 2020 aparece como hueco y la línea
    # se interrumpe entre 2019 y 2021 (D-14; propiedad ProjectionState.showAll del esquema PBIR).
    qs = {"Category": {"projections": [proj(category[0], category[1], active=True)], "showAll": True}}
    if series:
        qs["Series"] = {"projections": [proj(series[0], series[1])]}
    qs["Y"] = {"projections": [proj(meas(m), d) for m, d in ys]}
    vis = {
        "visualType": "lineChart",
        "query": {
            "queryState": qs,
            "sortDefinition": {"sort": [{"field": category[0], "direction": "Ascending"}]},
        },
        "objects": {
            # Sin títulos de eje ni de leyenda: el título del gráfico ya los explica y dejan más sitio al trazado
            "categoryAxis": [{"properties": {"axisType": lit("'Categorical'"), "showAxisTitle": lit("false")}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            "legend": [{"properties": LEYENDA}],
        },
        "visualContainerObjects": container_objects(title, subtitle, alt),
        "drillFilterOtherVisuals": True,
    }
    return visual(name, pos, vis)


def bar_chart(name, pos, category, y, title, series=None, tooltips=None, subtitle=None, alt=None, sort_by_measure=True):
    qs = {"Category": {"projections": [proj(category[0], category[1], active=True)]}}
    if series:
        qs["Series"] = {"projections": [proj(series[0], series[1])]}
    qs["Y"] = {"projections": [proj(meas(y[0]), y[1])]}
    if tooltips:
        qs["Tooltips"] = {"projections": [proj(meas(m), d) for m, d in tooltips]}
    query = {"queryState": qs}
    if sort_by_measure:
        query["sortDefinition"] = {"sort": [{"field": meas(y[0]), "direction": "Descending"}]}
    vis = {
        "visualType": "clusteredBarChart",
        "query": query,
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            # Más margen para las etiquetas de categoría (nombres de área o subcompetencia) y sin títulos de eje
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false"), "maxMarginFactor": lit("40L")}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
        },
        "visualContainerObjects": container_objects(title, subtitle, alt),
        "drillFilterOtherVisuals": True,
    }
    if series:
        vis["objects"]["legend"] = [{"properties": LEYENDA}]
    return visual(name, pos, vis)


def categorical_filter(name, field, values, negate=False):
    entity, prop = field_ids(field)
    cond = {"In": {
        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": prop}}],
        "Values": [[{"Literal": {"Value": v}}] for v in values],
    }}
    if negate:
        cond = {"Not": {"Expression": cond}}
    flt = {
        "name": name,
        "field": field,
        "type": "Categorical",
        "filter": {"Version": 2, "From": [{"Name": "f", "Entity": entity, "Type": 0}], "Where": [{"Condition": cond}]},
        "howCreated": "User",
    }
    if negate:
        flt["objects"] = {"general": [{"properties": {"isInvertedSelectionMode": lit("true")}}]}
    return flt


def page(name, display, visuals, interactions):
    return {
        "$schema": SCH_PAGE,
        "name": name,
        "displayName": display,
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "visualInteractions": [{"source": s, "target": t, "type": "NoFilter"} for s, t in interactions],
    }


ANIO = ("DimAnio", "Anio")
# Aviso fijo de los tres paneles (RF15): no equiparación, 2020 sin prueba y 2021 frente a 2019 (D-11).
AVISO = "Puntuaciones no equiparadas entre convocatorias; 2020 sin prueba (COVID-19) y 2021 se compara con 2019."
# Cortes de nivel definitivos (D-08): internos del TFG, no oficiales.
# Corto para que quepa en una línea de la caja de avisos (unos 615 px a 9 pt)
AVISO_NIVELES = ("Niveles de logro internos del TFG (cortes 55/70/85), no los oficiales. "
                 "Sin valor si hay menos de 30 puntuaciones.")
ANIO_DEFECTO = ["2025L"]
# Etiquetas visibles (D-15): la memoria y los informes oficiales hablan de «competencia» y «titularidad»;
# las columnas del modelo conservan su nombre técnico (DimCompetencia[Materia], DimContextoCentro[Naturaleza]).
ETQ_COMPETENCIA = "Competencia"
ETQ_TITULARIDAD = "Titularidad"


def f_anio():
    return col(*ANIO)


def f_materia():
    return col("DimCompetencia", "Materia")


def f_area():
    return col("DimContextoCentro", "AreaTerritorial")


# Cuadrícula común de los tres paneles (lienzo de 1280 x 720, margen de 16 px y separación de 8 px):
# cabecera a todo el ancho, una fila con todos los segmentadores (también la casilla de los gráficos de evolución), una fila
# de tarjetas y los gráficos, que empiezan y terminan a la misma altura en los tres paneles. Nada pasa del
# píxel 708 (RNF03).
X0, ANCHO, HUECO = 16, 1248, 8
Y_CABECERA, H_CABECERA = 8, 62  # título, aviso (RF15) y, en los paneles 1 y 3, la nota de los niveles
Y_SEGMENTADORES, H_SEGMENTADORES = 76, 58  # con menos altura, Power BI corta el desplegable y la casilla
Y_TARJETAS, H_TARJETAS = 142, 76
Y_GRAFICOS, Y_FIN = 226, 708
# Paneles táctico y operativo: un gráfico a la izquierda a toda la altura y dos a la derecha, uno sobre otro,
# para que la matriz, la distribución por nivel y las evoluciones tengan ancho suficiente.
X_DERECHA_TACTICO = 484    # barras K07 de 16 a 476; evolución y matriz de 484 a 1264
X_DERECHA_OPERATIVO = 504  # barras K02 de 16 a 496; distribución y evolución de 504 a 1264
TAMANO_VALOR, TAMANO_ESTADO = 18, 15  # el estado («▼ Desfavorable») es texto largo y necesita letra menor


def repartir(n):
    """Posiciones x y ancho de n elementos iguales en una fila de ANCHO píxeles."""
    w = (ANCHO - HUECO * (n - 1)) / n
    return [round(X0 + i * (w + HUECO), 1) for i in range(n)], round(w, 1)


def fila_tarjetas(L, v, cards):
    """Reparte las tarjetas en la fila de tarjetas. Cada una es (nombre, medida, título, subtítulo, texto alternativo):
    el título y el subtítulo son cortos para que quepan en una línea; el texto alternativo da el nombre completo."""
    xs, w = repartir(len(cards))
    for x, (name, m, title, sub, alt) in zip(xs, cards):
        size = TAMANO_ESTADO if m.startswith("Estado") else TAMANO_VALOR
        # Cada tarjeta muestra la medida de texto «<medida> (tarjeta)» (gen_medidas.py): un guion en lugar de
        # «(En blanco)» cuando la medida no tiene valor
        v.append(card(name, L.pos(x, Y_TARJETAS, w, H_TARJETAS), m + " (tarjeta)", title, sub,
                      alt=f"Tarjeta: {alt}", value_size=size))


ANCHO_CASILLA = 290  # ancho mínimo de la casilla de evolución: su texto entero cabe en una línea


def fila_segmentadores(L, v, segmentadores):
    """Reparte los segmentadores en su fila. Cada uno es una función (nombre, posición) -> visual. La casilla de
    evolución (slicer_evolucion) recibe al menos ANCHO_CASILLA; los desplegables se reparten el resto a partes iguales."""
    n = len(segmentadores)
    _, igual = repartir(n)
    casilla = max(igual, ANCHO_CASILLA)
    resto = (ANCHO - HUECO * (n - 1) - casilla) / (n - 1)
    x = X0
    for name, crear in segmentadores:
        w = casilla if crear is slicer_evolucion else resto
        v.append(crear(name, L.pos(round(x, 1), Y_SEGMENTADORES, round(w, 1), H_SEGMENTADORES)))
        x += w + HUECO


def segmentador(field, display, sync_group):
    return lambda name, pos: slicer(name, pos, field, display, sync_group)


ANCHO_TITULO_TABLA = 150  # columna izquierda del bloque de tabla, con el título en horizontal (ajustado en Desktop)
TAMANO_TITULO_TABLA, TAMANO_SUBTITULO_TABLA = 14, 10  # ajustados por la estudiante en Desktop el 30/11/2026
TAMANO_TABLA = 14         # letra de las tablas y matrices (por defecto, 9): se ven 3 o 4 filas y el resto se desplaza


def formato_tabla(vis, filas=False, anchos=None, tamano=TAMANO_TABLA):
    """Letra más grande en encabezados, valores y total. La fila de total queda fija al pie mientras las demás
    filas se desplazan (Power BI no permite que se desplace con ellas). anchos: {queryRef: píxeles}; en una
    matriz, el ancho de una medida se aplica a todas sus columnas (Pública, Privada y Total)."""
    tam = {"fontSize": lit(f"{tamano}D")}
    objetos = vis.setdefault("objects", {})
    for parte in ["columnHeaders", "values", "total"] + (["rowHeaders"] if filas else []):
        objetos[parte] = [{"properties": dict(tam)}]
    if anchos:
        objetos["columnWidth"] = [{"properties": {"value": lit(f"{a}D")}, "selector": {"metadata": ref}}
                                  for ref, a in anchos.items()]


def bloque_tabla(L, v, name, x, y, w, h, titulo, subtitulo, vis):
    """Tabla o matriz con su título a la izquierda, en horizontal, en lugar de encima: ocupa menos altura y la
    tabla aprovecha todo el ancho. Si las filas no caben en la altura, la tabla se desplaza hacia abajo.
    El cuadro de texto del título hace de caja (fondo blanco y borde) y la tabla va encima, sin borde.
    titulo y subtitulo son listas de líneas cortas: el cuadro ocupa todo el bloque, así que el texto no se
    parte solo en la columna izquierda y una línea larga quedaría tapada por la tabla."""
    parrafos = [{"textRuns": [run(linea, TAMANO_TITULO_TABLA, bold=True)]} for linea in titulo]
    parrafos += [{"textRuns": [run(linea, TAMANO_SUBTITULO_TABLA, colour=TEXTO_SECUNDARIO)]} for linea in subtitulo]
    v.append(textbox(f"{name}_titulo", L.pos(x, y, w, h), parrafos,
                     alt=f"{' '.join(titulo)}. {' '.join(subtitulo)}", fondo="#FFFFFF", borde="#DDDDDD"))
    vco = vis["visualContainerObjects"]
    vco["title"] = [{"properties": {"show": lit("false")}}]
    vco.pop("subTitle", None)
    vco["border"] = [{"properties": {"show": lit("false")}}]
    v.append(visual(name, L.pos(x + ANCHO_TITULO_TABLA, y + 4, w - ANCHO_TITULO_TABLA - 4, h - 8), vis))


def page1():
    L = Layout()
    pid = "Estrategico_Departamento"
    v = []
    v.append(header("p1_cabecera", L.pos(X0, Y_CABECERA, ANCHO, H_CABECERA),
                    "Cuadro de Mando Integral - Educación primaria de Cataluña",
                    "Visión estratégica (Departamento de Educación)", size=15))
    caja_aviso("p1_cabecera_aviso", L, v, AVISO, AVISO_NIVELES)
    fila_segmentadores(L, v, [
        ("p1_seg_anio", slicer_anio),
        ("p1_seg_materia", segmentador(f_materia(), ETQ_COMPETENCIA, "Materia")),
        ("p1_seg_evolucion", slicer_evolucion),
    ])
    # Semáforo (D-12): en el panel estratégico no hay territorio de referencia, así que solo K10 lleva
    # semáforo (Estado K10); K01 y K03 lo llevan en los paneles táctico y operativo, frente a Cataluña.
    cards = [
        ("p1_tarjeta_k01", "K01 Puntuación media competencia", "Media (K01)", "Competencias globales",
         "puntuación media de las competencias globales (K01)"),
        ("p1_tarjeta_k03", "K03 % alumnado nivel bajo", "Nivel bajo (K03)", "% de puntuaciones < 55",
         "porcentaje de puntuaciones globales por debajo de 55, nivel bajo (K03)"),
        ("p1_tarjeta_k06", "K06 Dispersión de resultados", "Dispersión (K06)", "Desviación típica",
         "dispersión de resultados, desviación típica (K06)"),
        ("p1_tarjeta_k10", "K10 Variación interanual", "Variación (K10)", "Frente a la anterior",
         "variación interanual frente a la convocatoria anterior (K10)"),
        ("p1_tarjeta_estado_k10", "Estado K10", "Estado de K10", "Umbral ±0,5 puntos",
         "estado de la variación interanual, umbral de 0,5 puntos"),
        ("p1_tarjeta_k12", "K12 % competencias que mejoran", "Mejoran (K12)", "% con +1 punto o más",
         "porcentaje de competencias que mejoran 1 punto o más (K12)"),
        ("p1_tarjeta_alumnos", "Alumnos evaluados", "Alumnos evaluados", "En la convocatoria",
         "alumnos evaluados en la convocatoria"),
    ]
    fila_tarjetas(L, v, cards)
    # La tabla (6 competencias y el total) ocupa todo el ancho bajo las tarjetas, con el título a la izquierda;
    # si no caben todas las filas se desplaza. La evolución ocupa el resto.
    h_tabla = 150
    y_linea = Y_GRAFICOS + h_tabla + HUECO
    tabla_vals = [
        proj(f_materia(), ETQ_COMPETENCIA),
        # Encabezados cortos para que las seis columnas quepan sin barra de desplazamiento
        proj(meas("K01 Puntuación media competencia"), "Media (K01)"),
        proj(meas("K10 Variación interanual"), "Variación (K10)"),
        proj(meas("Estado K10"), "Estado"),
        proj(meas("K11 Tendencia 5 convocatorias"), "Tendencia (K11)"),
        proj(meas("K03 % alumnado nivel bajo"), "Nivel bajo (K03)"),
    ]
    tabla = {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": tabla_vals}},
            "sortDefinition": {"sort": [{"field": f_materia(), "direction": "Ascending"}]},
        },
        "visualContainerObjects": container_objects(
            "Resumen por competencia", None,
            "Tabla por competencia con puntuación media, variación interanual y su semáforo, tendencia y porcentaje en nivel bajo"),
        "drillFilterOtherVisuals": True,
    }
    # Columnas repartidas a partes iguales en el ancho de la tabla (1.094 px menos la barra de desplazamiento);
    # la primera, algo más ancha, para que quepa «Lengua castellana»
    w_tabla = ANCHO - ANCHO_TITULO_TABLA - 4
    primera = 230
    resto = (w_tabla - 20 - primera) // (len(tabla_vals) - 1)
    formato_tabla(tabla, anchos=dict(zip([p["queryRef"] for p in tabla_vals],
                                         [primera] + [resto] * (len(tabla_vals) - 1))))
    bloque_tabla(L, v, "p1_tabla_materia", X0, Y_GRAFICOS, ANCHO, h_tabla,
                 ["Resumen por", "competencia"], ["Convocatoria", "seleccionada"], tabla)
    v.append(line_chart("p1_linea_k01_materia", L.pos(X0, y_linea, ANCHO, Y_FIN - y_linea),
                        (f_anio(), "Año"), [("K01 Puntuación media competencia", "Puntuación media (K01)")],
                        "Evolución de la puntuación media (K01) por competencia",
                        series=(f_materia(), ETQ_COMPETENCIA),
                        subtitle="Todas las convocatorias; no se filtra por el segmentador de año",
                        alt="Gráfico de líneas con la puntuación media global por año para cada competencia"))
    inter = [("p1_seg_anio", "p1_linea_k01_materia")]
    return pid, page(pid, "Estratégico - Departamento", v, inter), v


def page2():
    L = Layout()
    pid = "Tactico_Inspeccion"
    v = []
    v.append(header("p2_cabecera", L.pos(X0, Y_CABECERA, ANCHO, H_CABECERA),
                    "Visión táctica - Inspección educativa", "Comparación territorial y equidad", size=15))
    caja_aviso("p2_cabecera_aviso", L, v, AVISO)
    # Filtro de género (RF06, CU05; D-15). K04 lo sustituye por diseño; afecta al resto de visuales del panel.
    fila_segmentadores(L, v, [
        ("p2_seg_anio", slicer_anio),
        ("p2_seg_materia", segmentador(f_materia(), ETQ_COMPETENCIA, "Materia")),
        ("p2_seg_area", segmentador(f_area(), "Área territorial", "AreaTerritorial")),
        ("p2_seg_genero", segmentador(col("DimPerfilAlumno", "Genero"), "Género", "Genero")),
        ("p2_seg_evolucion", slicer_evolucion),
    ])
    cards = [
        ("p2_tarjeta_k04", "K04 Brecha de género (Niños - Niñas)", "Brecha de género (K04)", "Niños - niñas, en puntos",
         "brecha de género, niños menos niñas (K04)"),
        ("p2_tarjeta_k05", "K05 Brecha pública - privada", "Pública - privada (K05)", "Diferencia en puntos",
         "brecha entre centros públicos y privados (K05)"),
        ("p2_tarjeta_k08", "K08 Diferencia urbano - rural", "Urbano - rural (K08)", "> 100.000 frente a ≤ 10.000 hab.",
         "diferencia entre municipios de más de 100.000 y de hasta 10.000 habitantes (K08)"),
        ("p2_tarjeta_k09", "K09 Posición del área", "Posición del área (K09)", "Elija una sola área",
         "posición del área territorial, requiere una sola área (K09)"),
        ("p2_tarjeta_estado_k01", "Estado K01", "Estado de K01", "Área frente a Cataluña, ±1 punto",
         "estado de K01 del área frente a Cataluña, umbral de 1 punto"),
        ("p2_tarjeta_estado_k03", "Estado K03", "Estado de K03", "Área frente a Cataluña, ±2 p. p.",
         "estado de K03 del área frente a Cataluña, umbral de 2 puntos porcentuales"),
    ]
    fila_tarjetas(L, v, cards)
    xd = X_DERECHA_TACTICO
    wd = X0 + ANCHO - xd
    h_matriz = 204  # con el título a la izquierda; las 12 áreas se recorren desplazando la matriz
    y_matriz = Y_FIN - h_matriz
    v.append(bar_chart("p2_barras_k07_area", L.pos(X0, Y_GRAFICOS, xd - HUECO - X0, Y_FIN - Y_GRAFICOS),
                       (f_area(), "Área territorial"),
                       ("K07 Desviación respecto a Cataluña", "Desviación respecto a Cataluña (K07)"),
                       "Desviación de cada área respecto a Cataluña (K07)",
                       tooltips=[("K01 Puntuación media competencia", "Puntuación media (K01)"),
                                 ("K09 Posición del área", "Posición del área (K09)")],
                       subtitle="Puntos de diferencia sobre la media de Cataluña",
                       alt="Gráfico de barras con la desviación de la puntuación media de cada área respecto a Cataluña"))
    v.append(line_chart("p2_linea_k01_serie", L.pos(xd, Y_GRAFICOS, wd, y_matriz - HUECO - Y_GRAFICOS),
                        (f_anio(), "Año"), [("K01 Puntuación media competencia", "Puntuación media (K01)")],
                        "Evolución de K01 por serie territorial comparable",
                        series=(col("DimContextoCentro", "AreaSerieComparable"), "Serie territorial comparable"),
                        subtitle="Todas las convocatorias",
                        alt="Gráfico de líneas con la puntuación media por año para cada serie territorial comparable"))
    matriz = {
        "visualType": "pivotTable",
        "query": {"queryState": {
            "Rows": {"projections": [proj(f_area(), "Área territorial", active=True)]},
            "Columns": {"projections": [proj(col("DimContextoCentro", "Naturaleza"), ETQ_TITULARIDAD, active=True)]},
            "Values": {"projections": [proj(meas("K01 Puntuación media competencia"), "Puntuación media (K01)")]},
        }},
        "visualContainerObjects": container_objects(
            "Puntuación media (K01) por área y titularidad", None,
            "Matriz con la puntuación media por área territorial y titularidad del centro"),
        "drillFilterOtherVisuals": True,
    }
    # Toda la anchura disponible: la columna de áreas, la del nombre más largo; Pública, Privada y Total, a partes
    # iguales con el resto (menos la barra de desplazamiento)
    w_matriz = wd - ANCHO_TITULO_TABLA - 4
    areas = 300
    formato_tabla(matriz, filas=True, tamano=14, anchos={
        "DimContextoCentro.AreaTerritorial": areas,
        "_Medidas.K01 Puntuación media competencia": (w_matriz - 20 - areas) // 3,
    })
    bloque_tabla(L, v, "p2_matriz_area_naturaleza", xd, y_matriz, wd, h_matriz,
                 ["Puntuación", "media (K01)", "por área y", "titularidad"], ["Centros públicos", "y privados"], matriz)
    inter = [("p2_seg_anio", "p2_linea_k01_serie"), ("p2_seg_area", "p2_barras_k07_area")]
    return pid, page(pid, "Táctico - Inspección", v, inter), v


NIVELES = [("Bajo", "#B35806"), ("Medio-bajo", "#F1A340"), ("Medio-alto", "#998EC3"), ("Alto", "#542788")]


def page3():
    L = Layout()
    pid = "Operativo_Direccion_Centro"
    v = []
    v.append(header("p3_cabecera", L.pos(X0, Y_CABECERA, ANCHO, H_CABECERA),
                    "Visión operativa - Dirección de centro",
                    "Elija el contexto del centro (área, titularidad, hábitat) para compararlo con Cataluña", size=15))
    caja_aviso("p3_cabecera_aviso", L, v, AVISO, AVISO_NIVELES)
    fila_segmentadores(L, v, [
        ("p3_seg_area", segmentador(f_area(), "Área territorial", "AreaTerritorial")),
        ("p3_seg_naturaleza", segmentador(col("DimContextoCentro", "Naturaleza"), ETQ_TITULARIDAD, "Naturaleza")),
        ("p3_seg_habitat", segmentador(col("DimContextoCentro", "Habitat"), "Hábitat", "Habitat")),
        ("p3_seg_anio", slicer_anio),
        ("p3_seg_materia", segmentador(f_materia(), ETQ_COMPETENCIA, "Materia")),
        ("p3_seg_evolucion", slicer_evolucion),
    ])
    cards = [
        ("p3_tarjeta_k01", "K01 Puntuación media competencia", "Media del contexto (K01)", "Competencias globales",
         "puntuación media del contexto seleccionado (K01)"),
        ("p3_tarjeta_k07", "K07 Desviación respecto a Cataluña", "Diferencia con Cataluña (K07)", "En puntos",
         "desviación respecto a Cataluña (K07)"),
        ("p3_tarjeta_cataluna", "Puntuación media Cataluña", "Media de Cataluña", "Sin filtros de contexto",
         "puntuación media de Cataluña, sin filtros de contexto"),
        ("p3_tarjeta_estado_k01", "Estado K01", "Estado de K01", "±1 frente a Cataluña (sin contexto: K10)",
         "estado de K01 del contexto frente a Cataluña, umbral de 1 punto; sin contexto, variación interanual"),
        ("p3_tarjeta_estado_k03", "Estado K03", "Estado de K03", "Frente a Cataluña, ±2 p. p.",
         "estado de K03 del contexto frente a Cataluña, umbral de 2 puntos porcentuales"),
    ]
    fila_tarjetas(L, v, cards)
    xd = X_DERECHA_OPERATIVO
    wd = X0 + ANCHO - xd
    h_nivel = 230  # seis competencias en barras al 100 %
    y_linea = Y_GRAFICOS + h_nivel + HUECO
    v.append(bar_chart("p3_barras_k02_subcomp", L.pos(X0, Y_GRAFICOS, xd - HUECO - X0, Y_FIN - Y_GRAFICOS),
                       (col("DimCompetencia", "Subcompetencia"), "Subcompetencia"),
                       ("K02 Puntuación media subcompetencia", "Puntuación media (K02)"),
                       "Puntuación media por subcompetencia (K02)",
                       series=(f_materia(), ETQ_COMPETENCIA),
                       subtitle="Excluye datos no válidos",
                       alt="Gráfico de barras con la puntuación media de cada subcompetencia, coloreado por competencia"))
    nivel = col("DimNivelLogro", "Nivel")
    data_point = [{
        "properties": {"fill": color(hexv)},
        "selector": {"data": [{"scopeId": {"Comparison": {
            "ComparisonKind": 0,
            "Left": nivel,
            "Right": {"Literal": {"Value": txt(nv)}},
        }}}]},
    } for nv, hexv in NIVELES]
    # D-13: la medida «Puntuaciones por nivel de logro» aplica las exclusiones de K03 (censuradas y nivel no
    # comparable) y el mínimo de 30 puntuaciones por competencia (RF14); el visual solo quita de la leyenda el
    # nivel 0 «No aplica», que las puntuaciones globales nunca usan.
    filtros = [
        categorical_filter("f_p3_nivel_sin_no_aplica", col("DimNivelLogro", "Nivel"), [txt("No aplica (subcompetencia)")], negate=True),
    ]
    v.append(visual("p3_barras100_nivel", L.pos(xd, Y_GRAFICOS, wd, h_nivel), {
        "visualType": "hundredPercentStackedBarChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(f_materia(), ETQ_COMPETENCIA, active=True)]},
            "Series": {"projections": [proj(col("DimNivelLogro", "Nivel"), "Nivel de logro")]},
            "Y": {"projections": [proj(meas("Puntuaciones por nivel de logro"), "Puntuaciones por nivel de logro")]},
        }},
        "objects": {
            "legend": [{"properties": LEYENDA}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            "dataPoint": data_point,
        },
        "visualContainerObjects": container_objects(
            "Distribución por nivel de logro", "Puntuaciones globales; mismas exclusiones y mínimo de 30 que K03",
            "Barras apiladas al 100 % con la proporción de puntuaciones globales en cada nivel de logro por competencia"),
        "drillFilterOtherVisuals": True,
    }, filters=filtros))
    v.append(line_chart("p3_linea_k01_cataluna", L.pos(xd, y_linea, wd, Y_FIN - y_linea),
                        (f_anio(), "Año"),
                        [("K01 Puntuación media competencia", "Contexto seleccionado (K01)"),
                         ("Puntuación media Cataluña", "Cataluña")],
                        "Evolución: contexto seleccionado frente a Cataluña",
                        subtitle="Todas las convocatorias",
                        alt="Gráfico de líneas con la puntuación media del contexto seleccionado y la de Cataluña por año"))
    inter = [("p3_seg_anio", "p3_linea_k01_cataluna")]
    return pid, page(pid, "Operativo - Dirección de centro", v, inter), v


# Página de calidad de los datos (RF19, CU11): enseña qué se corrigió o marcó en los datos y cómo se comprobó que
# las cifras son correctas. Misma cuadrícula que los otros paneles; el gráfico ocupa todo el ancho de abajo.
AVISO_CALIDAD = "Las puntuaciones marcadas no se borran: solo se excluyen de los KPI a los que afectan."
NOTA_CALIDAD = "Datos: Avaluació de sisè (Generalitat de Catalunya), 2009–2025; 2020 sin prueba (COVID-19)."
FECHA_VALIDACION = "14 de diciembre de 2026"  # última ejecución de validacion/ (réplica, pruebas y contraste oficial)
H_FRANJA_CALIDAD = 170  # incidencias y comprobación, entre las tarjetas y el gráfico


def tarjeta_texto(name, pos, titulo, subtitulo, valor, alt):
    """Cuadro de texto con el aspecto de una tarjeta, para un dato fijo que no sale del modelo (el resultado de la
    validación con las medias oficiales, que se calcula fuera de Power BI)."""
    parrafos = [
        {"textRuns": [run(titulo, 11, bold=True)]},
        {"textRuns": [run(subtitulo, 9, colour=TEXTO_SECUNDARIO)]},
        {"textRuns": [run(valor, TAMANO_VALOR)], "horizontalTextAlignment": "center"},
    ]
    return textbox(name, pos, parrafos, alt=alt, fondo="#FFFFFF", borde="#DDDDDD")


def page4():
    L = Layout()
    pid = "Calidad_Datos"
    v = []
    v.append(header("p4_cabecera", L.pos(X0, Y_CABECERA, ANCHO, H_CABECERA),
                    "Calidad de los datos y metodología",
                    "Qué se ha corregido, qué se ha marcado y cómo se ha comprobado", size=15))
    caja_aviso("p4_cabecera_aviso", L, v, AVISO_CALIDAD, NOTA_CALIDAD)
    motivo = col("DimCalidadDato", "MotivoPrincipal")
    fila_segmentadores(L, v, [
        # Año propio (sin sincronizar con los paneles): aquí interesa ver todas las convocatorias a la vez
        ("p4_seg_anio", lambda name, pos: slicer(name, pos, f_anio(), "Año", "AnioCalidad",
                                                 solo=(col("DimAnio", "TieneConvocatoria"), ["true"]))),
        ("p4_seg_materia", segmentador(f_materia(), ETQ_COMPETENCIA, "Materia")),
        ("p4_seg_motivo", lambda name, pos: slicer(name, pos, motivo, "Motivo de la marca", "MotivoCalidad",
                                                   solo=(motivo, [txt("Válido")]), solo_excluye=True)),
    ])
    xs, w = repartir(5)
    cards = [
        ("p4_tarjeta_registros", "Alumnos evaluados", "Registros cargados", "Alumnos evaluados en la selección",
         "registros de Datos.csv cargados, uno por alumno evaluado"),
        ("p4_tarjeta_puntuaciones", "Puntuaciones", "Puntuaciones", "Globales y subcompetencias",
         "puntuaciones cargadas, globales y de subcompetencias"),
        ("p4_tarjeta_validas", "% puntuaciones válidas", "Puntuaciones válidas", "Sin ninguna marca de calidad",
         "porcentaje de puntuaciones sin ninguna marca de calidad"),
        ("p4_tarjeta_marcadas", "Puntuaciones marcadas", "Puntuaciones marcadas", "Excluidas de algún KPI",
         "puntuaciones con alguna marca de calidad, que se excluyen de los KPI afectados"),
    ]
    for x, (name, m, title, sub, alt) in zip(xs, cards):
        v.append(card(name, L.pos(x, Y_TARJETAS, w, H_TARJETAS), m + " (tarjeta)", title, sub,
                      alt=f"Tarjeta: {alt}", value_size=TAMANO_VALOR))
    v.append(tarjeta_texto("p4_tarjeta_oficiales", L.pos(xs[4], Y_TARJETAS, w, H_TARJETAS), "Medias oficiales",
                           "Reproducidas a menos de 0,5 puntos", "72 de 72",
                           "Tarjeta: 72 de 72 medias de Cataluña reproducidas a menos de 0,5 puntos de las oficiales"))
    # Franja intermedia: incidencias por convocatoria (tabla con el título a la izquierda) y cómo se comprueba
    w_inc = 760
    tabla_vals = [proj(f_anio(), "Año"), proj(col("DimAnio", "NotaConvocatoria"), "Incidencia")]
    tabla = {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": tabla_vals}},
            "sortDefinition": {"sort": [{"field": f_anio(), "direction": "Ascending"}]},
        },
        "visualContainerObjects": container_objects(
            "Incidencias por convocatoria", None,
            "Tabla con lo que se corrigió o marcó en los datos de cada convocatoria y la regla que lo trata"),
        "drillFilterOtherVisuals": True,
    }
    w_tabla = w_inc - ANCHO_TITULO_TABLA - 4
    formato_tabla(tabla, tamano=11, anchos={"DimAnio.Anio": 60, "DimAnio.NotaConvocatoria": w_tabla - 20 - 60})
    tabla["objects"]["values"][0]["properties"]["wordWrap"] = lit("true")
    tabla["objects"]["total"] = [{"properties": {"totals": lit("false")}}]
    filtro_notas = [categorical_filter("f_p4_solo_con_nota", col("DimAnio", "NotaConvocatoria"), [txt("")], negate=True)]
    bloque_tabla(L, v, "p4_tabla_incidencias", X0, Y_GRAFICOS, w_inc, H_FRANJA_CALIDAD,
                 ["Incidencias", "por", "convocatoria"], ["Qué se corrigió", "o marcó"], tabla)
    v[-1]["filterConfig"] = {"filters": filtro_notas}  # solo los años con alguna incidencia
    x_comp = X0 + w_inc + HUECO
    v.append(textbox("p4_comprobacion", L.pos(x_comp, Y_GRAFICOS, X0 + ANCHO - x_comp, H_FRANJA_CALIDAD), [
        {"textRuns": [run("Cómo se comprueba que las cifras son correctas", 12, bold=True)]},
        {"textRuns": [run("• Réplica independiente en Python: 72 de 72 medias de Cataluña a menos de 0,5 puntos "
                          "de las oficiales (diferencia máxima 0,30).", 10)]},
        {"textRuns": [run("• Pruebas automáticas del modelo y de las reglas de limpieza.", 10)]},
        {"textRuns": [run("• La carga se detiene si aparece un valor no previsto (R02, R09–R11).", 10)]},
        {"textRuns": [run("• Las columnas desordenadas de 2016 y 2017 se comprueban con pruebas de regresión.", 10)]},
        {"textRuns": [run(f"Última validación: {FECHA_VALIDACION}", 9, colour=TEXTO_SECUNDARIO, italic=True)]},
    ], alt="Cómo se comprueba que las cifras son correctas: réplica en Python con 72 de 72 medias oficiales "
           "reproducidas, pruebas automáticas, detención de la carga y pruebas de regresión", fondo="#FFFFFF",
        borde="#DDDDDD"))
    # Gráfico de columnas apiladas a todo el ancho: puntuaciones marcadas por convocatoria y motivo principal
    y_graf = Y_GRAFICOS + H_FRANJA_CALIDAD + HUECO
    v.append(visual("p4_columnas_marcadas", L.pos(X0, y_graf, ANCHO, Y_FIN - y_graf), {
        "visualType": "columnChart",
        "query": {
            "queryState": {
                "Category": {"projections": [proj(f_anio(), "Año", active=True)], "showAll": True},
                "Series": {"projections": [proj(motivo, "Motivo de la marca")]},
                "Y": {"projections": [proj(meas("Puntuaciones marcadas"), "Puntuaciones marcadas")]},
            },
            "sortDefinition": {"sort": [{"field": f_anio(), "direction": "Ascending"}]},
        },
        "objects": {
            "legend": [{"properties": LEYENDA}],
            "categoryAxis": [{"properties": {"axisType": lit("'Categorical'"), "showAxisTitle": lit("false")}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
        },
        "visualContainerObjects": container_objects(
            "Puntuaciones marcadas por convocatoria y motivo",
            "Se conservan en el modelo; cada KPI excluye solo las marcas que le afectan",
            "Gráfico de columnas apiladas con el número de puntuaciones marcadas en cada convocatoria, por motivo"),
        "drillFilterOtherVisuals": True,
    }))
    # El motivo filtra el gráfico, pero no las tarjetas: el porcentaje de válidas y los totales son de toda la selección
    inter = [("p4_seg_motivo", t) for t in ("p4_tarjeta_registros", "p4_tarjeta_puntuaciones", "p4_tarjeta_validas",
                                             "p4_tarjeta_marcadas")]
    return pid, page(pid, "Calidad de los datos", v, inter), v


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def main():
    # Solo se borra lo que este generador escribe; .platform y .pbi/ (de Power BI Desktop) se conservan (D-19).
    for ruta in (REPORT / "definition", REPORT / "StaticResources"):
        if ruta.exists():
            shutil.rmtree(ruta)
    if (REPORT / "definition.pbir").exists():
        (REPORT / "definition.pbir").unlink()
    d = REPORT / "definition"
    write(REPORT / "definition.pbir", {
        "$schema": SCH_PBIR,
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../CMI_Educacion_Primaria.SemanticModel"}},
    })
    write(d / "version.json", {"$schema": SCH_VERSION, "version": "2.0.0"})
    write(d / "report.json", {
        "$schema": SCH_REPORT,
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": VERSION_IMPORT, "type": "SharedResources"},
            "customTheme": {"name": CUSTOM_THEME, "reportVersionAtImport": VERSION_IMPORT, "type": "RegisteredResources"},
        },
        "resourcePackages": [
            {
                "name": "SharedResources",
                "type": "SharedResources",
                "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}],
            },
            {
                "name": "RegisteredResources",
                "type": "RegisteredResources",
                "items": [{"name": CUSTOM_THEME, "path": CUSTOM_THEME, "type": "CustomTheme"}],
            },
        ],
        "settings": {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": "AllowSummarized",
            "defaultDrillFilterOtherVisuals": True,
            "allowChangeFilterTypes": True,
            "useEnhancedTooltips": True,
            "useDefaultAggregateDisplayName": True,
        },
    })
    theme_dst = REPORT / "StaticResources/SharedResources/BaseThemes/CY24SU10.json"
    theme_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(THEME_SRC, theme_dst)
    custom_dst = REPORT / "StaticResources/RegisteredResources" / CUSTOM_THEME
    custom_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(CUSTOM_THEME_SRC, custom_dst)
    order = []
    for builder in (page1, page2, page3, page4):
        pid, pg, visuals = builder()
        order.append(pid)
        write(d / "pages" / pid / "page.json", pg)
        for vis in visuals:
            write(d / "pages" / pid / "visuals" / vis["name"] / "visual.json", vis)
    write(d / "pages" / "pages.json", {"$schema": SCH_PAGES, "pageOrder": order, "activePageName": order[0]})
    refs = [{"Entity": e, "Property": p, "tipo": t} for e, p, t in sorted(REFS, key=lambda r: (r[2], r[0], r[1]))]
    with open(REFS_OUT, "w", encoding="utf-8") as fh:
        json.dump(refs, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"pages={order} refs={len(refs)}")


if __name__ == "__main__":
    sys.exit(main())
