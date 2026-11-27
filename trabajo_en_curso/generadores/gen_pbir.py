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


def slicer(name, pos, field, display, sync_group, single=False, default_in=None, solo=None):
    """Segmentador desplegable.

    default_in: valores seleccionados al abrir el informe. Se guardan como selección del segmentador
    (objects.general.filter), igual que en los ejemplos oficiales de PBIR. No deben ir en filterConfig:
    un filtro de objeto visual sobre un segmentador restringe la lista de valores que ofrece (D-D08).
    solo: (campo, valores) para restringir a propósito los valores de la lista (filtro de objeto visual).
    """
    objects = {
        "data": [{"properties": {"mode": lit("'Dropdown'")}}],
        "header": [{"properties": {"show": lit("false")}}],
    }
    if single:
        objects["selection"] = [{"properties": {"singleSelect": lit("true")}}]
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
    filters = [categorical_filter(f"f_{name}_solo", solo[0], solo[1])] if solo else None
    return visual(name, pos, vis, filters)


def slicer_anio(name, pos):
    """Segmentador de año: un solo año, 2025 al abrir y sin 2020 en la lista (no hubo prueba)."""
    return slicer(name, pos, f_anio(), "Año", "Anio", single=True, default_in=ANIO_DEFECTO,
                  solo=(col("DimAnio", "TieneConvocatoria"), ["true"]))


def slicer_evolucion(name, pos):
    """Segmentador para quitar 2020 de los gráficos de evolución (D-D08). Sin selección, 2020 sale como hueco;
    con «Con prueba» desaparece del eje. Los KPIs temporales saltan 2020 en ambos casos (IndiceConvocatoria)."""
    return slicer(name, pos, col("DimAnio", "TipoConvocatoria"), "Años en la evolución", "TipoConvocatoria")


def card(name, pos, measure, title, subtitle=None, alt=None):
    vis = {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proj(meas(measure))]}}},
        "objects": {
            "labels": [{"properties": {"fontSize": lit("22D"), "labelDisplayUnits": lit("1D")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": container_objects(title, subtitle, alt or f"Tarjeta: {title}"),
        "drillFilterOtherVisuals": True,
    }
    return visual(name, pos, vis)


def textbox(name, pos, paragraphs, alt, fondo=None):
    vco = {
        "title": [{"properties": {"show": lit("false")}}],
        "general": [{"properties": {"altText": lit(txt(alt))}}],
    }
    if fondo:
        vco["background"] = [{"properties": {"show": lit("true"), "color": color(fondo), "transparency": lit("0D")}}]
    vis = {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]},
        "visualContainerObjects": vco,
        "drillFilterOtherVisuals": True,
    }
    return visual(name, pos, vis)


def run(text, size, bold=False, colour=TEXTO):
    style = {"fontFamily": FUENTE, "fontSize": f"{size}pt", "color": colour}
    if bold:
        style["fontWeight"] = "bold"
    return {"value": text, "textStyle": style}


def header(name, pos, title, subtitle, size=16):
    """Cabecera de cada panel: franja roja del Departament d'Educació con el texto en blanco (contraste 6,5:1)."""
    return textbox(name, pos, [
        {"textRuns": [run(title, size, bold=True, colour="#FFFFFF")]},
        {"textRuns": [run(subtitle, max(size - 6, 9), colour="#FFFFFF")]},
    ], alt=f"{title}. {subtitle}", fondo=ROJO)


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
            "categoryAxis": [{"properties": {"axisType": lit("'Categorical'")}}],
            "legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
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
        "objects": {"labels": [{"properties": {"show": lit("true")}}]},
        "visualContainerObjects": container_objects(title, subtitle, alt),
        "drillFilterOtherVisuals": True,
    }
    if series:
        vis["objects"]["legend"] = [{"properties": {"show": lit("true"), "position": lit("'Top'")}}]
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
AVISO = "Puntuaciones no equiparadas entre convocatorias; 2020 sin prueba (COVID-19) y 2021 se compara con 2019"
# Cortes de nivel definitivos (D-08): internos del TFG, no oficiales.
AVISO_NIVELES = ("Niveles de logro internos del TFG (cortes 55/70/85), no los niveles oficiales. "
                 "Se oculta un valor si se basa en menos de 30 puntuaciones.")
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


def fila_tarjetas(L, v, cards, y, h, ancho_total=1248, x0=16, hueco=8):
    """Reparte n tarjetas en una fila de ancho_total píxeles."""
    n = len(cards)
    w = (ancho_total - hueco * (n - 1)) / n
    for i, (name, m, title, sub) in enumerate(cards):
        v.append(card(name, L.pos(round(x0 + i * (w + hueco), 1), y, round(w, 1), h), m, title, sub))


def page1():
    L = Layout()
    pid = "Estrategico_Departamento"
    v = []
    v.append(header("p1_cabecera", L.pos(16, 8, 860, 60),
                    "Cuadro de Mando Integral - Educación primaria de Cataluña",
                    "Visión estratégica (Departamento de Educación): resultados de la convocatoria seleccionada y evolución"))
    v.append(slicer_anio("p1_seg_anio", L.pos(884, 8, 186, 60)))
    v.append(slicer("p1_seg_materia", L.pos(1078, 8, 186, 60), f_materia(), ETQ_COMPETENCIA, "Materia"))
    # Semáforo (D-12): en el panel estratégico no hay territorio de referencia, así que solo K10 lleva
    # semáforo (Estado K10); K01 y K03 lo llevan en los paneles táctico y operativo, frente a Cataluña.
    cards = [
        ("p1_tarjeta_k01", "K01 Puntuación media competencia", "Puntuación media (K01)", "Competencias globales"),
        ("p1_tarjeta_k03", "K03 % alumnado nivel bajo", "% alumnado en nivel bajo (K03)", "Puntuación global < 55"),
        ("p1_tarjeta_k06", "K06 Dispersión de resultados", "Dispersión de resultados (K06)", "Desviación típica"),
        ("p1_tarjeta_k10", "K10 Variación interanual", "Variación interanual (K10)", "Frente a la convocatoria anterior"),
        ("p1_tarjeta_estado_k10", "Estado K10", "Estado de la variación (K10)", "Umbral: ±0,5 puntos"),
        ("p1_tarjeta_k12", "K12 % competencias que mejoran", "% competencias que mejoran (K12)", "Mejora de 1 punto o más"),
        ("p1_tarjeta_alumnos", "Alumnos evaluados", "Alumnos evaluados", "Registros de evaluación"),
    ]
    fila_tarjetas(L, v, cards, 76, 100)
    v.append(slicer_evolucion("p1_seg_evolucion", L.pos(16, 188, 240, 56)))
    v.append(line_chart("p1_linea_k01_materia", L.pos(16, 250, 724, 400),
                        (f_anio(), "Año"), [("K01 Puntuación media competencia", "Puntuación media (K01)")],
                        "Evolución de la puntuación media (K01) por competencia",
                        series=(f_materia(), ETQ_COMPETENCIA),
                        subtitle="Todas las convocatorias; no se filtra por el segmentador de año",
                        alt="Gráfico de líneas con la puntuación media global por año para cada competencia"))
    tabla_vals = [
        proj(f_materia(), ETQ_COMPETENCIA),
        proj(meas("K01 Puntuación media competencia"), "K01 Puntuación media"),
        proj(meas("K10 Variación interanual"), "K10 Variación interanual"),
        proj(meas("Estado K10"), "Estado K10"),
        proj(meas("K11 Tendencia 5 convocatorias"), "K11 Tendencia (5 conv.)"),
        proj(meas("K03 % alumnado nivel bajo"), "K03 % nivel bajo"),
    ]
    v.append(visual("p1_tabla_materia", L.pos(748, 188, 516, 462), {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": tabla_vals}},
            "sortDefinition": {"sort": [{"field": f_materia(), "direction": "Ascending"}]},
        },
        "visualContainerObjects": container_objects(
            "Resumen por competencia", "Convocatoria seleccionada",
            "Tabla por competencia con puntuación media, variación interanual y su semáforo, tendencia y porcentaje en nivel bajo"),
        "drillFilterOtherVisuals": True,
    }))
    v.append(textbox("p1_aviso", L.pos(16, 658, 1248, 50), [
        {"textRuns": [run("Aviso: ", 10, bold=True, colour=ROJO), run(AVISO, 10, bold=True)]},
        {"textRuns": [run(AVISO_NIVELES, 9, colour=TEXTO_SECUNDARIO)]},
    ], alt=AVISO))
    inter = [("p1_seg_anio", "p1_linea_k01_materia")]
    return pid, page(pid, "Estratégico - Departamento", v, inter), v


def page2():
    L = Layout()
    pid = "Tactico_Inspeccion"
    v = []
    v.append(header("p2_cabecera", L.pos(16, 8, 616, 64),
                    "Visión táctica - Inspección educativa",
                    "Comparación territorial y equidad. " + AVISO, size=13))
    v.append(slicer_anio("p2_seg_anio", L.pos(640, 8, 150, 64)))
    v.append(slicer("p2_seg_materia", L.pos(798, 8, 150, 64), f_materia(), ETQ_COMPETENCIA, "Materia"))
    v.append(slicer("p2_seg_area", L.pos(956, 8, 150, 64), f_area(), "Área territorial", "AreaTerritorial"))
    # Filtro de género (RF06, CU05; D-15). K04 lo sustituye por diseño; afecta al resto de visuales del panel.
    v.append(slicer("p2_seg_genero", L.pos(1114, 8, 150, 64), col("DimPerfilAlumno", "Genero"), "Género", "Genero"))
    cards = [
        ("p2_tarjeta_k04", "K04 Brecha de género (Niños - Niñas)", "Brecha de género: niños - niñas (K04)", "Puntos de diferencia"),
        ("p2_tarjeta_k05", "K05 Brecha pública - privada", "Brecha pública - privada (K05)", "Puntos de diferencia"),
        ("p2_tarjeta_k08", "K08 Diferencia urbano - rural", "Diferencia urbano - rural (K08)", "Más de 100.000 hab. frente a hasta 10.000"),
        ("p2_tarjeta_k09", "K09 Posición del área", "Posición del área (K09)", "Requiere una sola área en contexto"),
        ("p2_tarjeta_estado_k01", "Estado K01", "Estado de K01 (área frente a Cataluña)", "Umbral: ±1 punto"),
        ("p2_tarjeta_estado_k03", "Estado K03", "Estado de K03 (área frente a Cataluña)", "Umbral: ±2 puntos porcentuales"),
    ]
    fila_tarjetas(L, v, cards, 80, 100)
    v.append(bar_chart("p2_barras_k07_area", L.pos(16, 188, 410, 520),
                       (f_area(), "Área territorial"),
                       ("K07 Desviación respecto a Cataluña", "Desviación respecto a Cataluña (K07)"),
                       "Desviación de cada área respecto a Cataluña (K07)",
                       tooltips=[("K01 Puntuación media competencia", "Puntuación media (K01)"),
                                 ("K09 Posición del área", "Posición del área (K09)")],
                       subtitle="Puntos de diferencia sobre la media de Cataluña",
                       alt="Gráfico de barras con la desviación de la puntuación media de cada área respecto a Cataluña"))
    v.append(visual("p2_matriz_area_naturaleza", L.pos(434, 188, 410, 520), {
        "visualType": "pivotTable",
        "query": {"queryState": {
            "Rows": {"projections": [proj(f_area(), "Área territorial", active=True)]},
            "Columns": {"projections": [proj(col("DimContextoCentro", "Naturaleza"), ETQ_TITULARIDAD, active=True)]},
            "Values": {"projections": [proj(meas("K01 Puntuación media competencia"), "Puntuación media (K01)")]},
        }},
        "visualContainerObjects": container_objects(
            "Puntuación media (K01) por área y titularidad", "Centros públicos y privados",
            "Matriz con la puntuación media por área territorial y titularidad del centro"),
        "drillFilterOtherVisuals": True,
    }))
    v.append(slicer_evolucion("p2_seg_evolucion", L.pos(852, 188, 240, 56)))
    v.append(line_chart("p2_linea_k01_serie", L.pos(852, 250, 412, 458),
                        (f_anio(), "Año"), [("K01 Puntuación media competencia", "Puntuación media (K01)")],
                        "Evolución de K01 por serie territorial comparable",
                        series=(col("DimContextoCentro", "AreaSerieComparable"), "Serie territorial comparable"),
                        subtitle="Todas las convocatorias",
                        alt="Gráfico de líneas con la puntuación media por año para cada serie territorial comparable"))
    inter = [("p2_seg_anio", "p2_linea_k01_serie"), ("p2_seg_area", "p2_barras_k07_area")]
    return pid, page(pid, "Táctico - Inspección", v, inter), v


NIVELES = [("Bajo", "#B35806"), ("Medio-bajo", "#F1A340"), ("Medio-alto", "#998EC3"), ("Alto", "#542788")]


def page3():
    L = Layout()
    pid = "Operativo_Direccion_Centro"
    v = []
    v.append(header("p3_cabecera", L.pos(16, 8, 1248, 50),
                    "Visión operativa - Dirección de centro",
                    "Seleccione el contexto del centro (área, titularidad, hábitat) para compararlo con Cataluña. " + AVISO,
                    size=13))
    w = 243.2
    xs = [16 + i * (w + 8) for i in range(5)]
    v.append(slicer("p3_seg_area", L.pos(round(xs[0], 1), 64, w, 56), f_area(), "Área territorial", "AreaTerritorial"))
    v.append(slicer("p3_seg_naturaleza", L.pos(round(xs[1], 1), 64, w, 56), col("DimContextoCentro", "Naturaleza"), ETQ_TITULARIDAD, "Naturaleza"))
    v.append(slicer("p3_seg_habitat", L.pos(round(xs[2], 1), 64, w, 56), col("DimContextoCentro", "Habitat"), "Hábitat", "Habitat"))
    v.append(slicer_anio("p3_seg_anio", L.pos(round(xs[3], 1), 64, w, 56)))
    v.append(slicer("p3_seg_materia", L.pos(round(xs[4], 1), 64, w, 56), f_materia(), ETQ_COMPETENCIA, "Materia"))
    cards = [
        ("p3_tarjeta_k01", "K01 Puntuación media competencia", "Puntuación media del contexto (K01)", "Competencias globales"),
        ("p3_tarjeta_k07", "K07 Desviación respecto a Cataluña", "Desviación respecto a Cataluña (K07)", "Puntos de diferencia"),
        ("p3_tarjeta_cataluna", "Puntuación media Cataluña", "Puntuación media de Cataluña", "Referencia sin filtros de contexto"),
        ("p3_tarjeta_estado_k01", "Estado K01", "Estado de K01 (contexto frente a Cataluña)", "Umbral: ±1 punto; sin contexto, variación interanual (±0,5)"),
        ("p3_tarjeta_estado_k03", "Estado K03", "Estado de K03 (contexto frente a Cataluña)", "Umbral: ±2 puntos porcentuales"),
    ]
    fila_tarjetas(L, v, cards, 126, 94)
    v.append(bar_chart("p3_barras_k02_subcomp", L.pos(16, 228, 410, 480),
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
    v.append(visual("p3_barras100_nivel", L.pos(434, 228, 410, 480), {
        "visualType": "hundredPercentStackedBarChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(f_materia(), ETQ_COMPETENCIA, active=True)]},
            "Series": {"projections": [proj(col("DimNivelLogro", "Nivel"), "Nivel de logro")]},
            "Y": {"projections": [proj(meas("Puntuaciones por nivel de logro"), "Puntuaciones por nivel de logro")]},
        }},
        "objects": {
            "legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
            "dataPoint": data_point,
        },
        "visualContainerObjects": container_objects(
            "Distribución por nivel de logro", "Puntuaciones globales; mismas exclusiones y mínimo de 30 que K03",
            "Barras apiladas al 100 % con la proporción de puntuaciones globales en cada nivel de logro por competencia"),
        "drillFilterOtherVisuals": True,
    }, filters=filtros))
    v.append(slicer_evolucion("p3_seg_evolucion", L.pos(852, 228, 240, 56)))
    v.append(line_chart("p3_linea_k01_cataluna", L.pos(852, 290, 412, 418),
                        (f_anio(), "Año"),
                        [("K01 Puntuación media competencia", "Contexto seleccionado (K01)"),
                         ("Puntuación media Cataluña", "Cataluña")],
                        "Evolución: contexto seleccionado frente a Cataluña",
                        subtitle="Todas las convocatorias",
                        alt="Gráfico de líneas con la puntuación media del contexto seleccionado y la de Cataluña por año"))
    inter = [("p3_seg_anio", "p3_linea_k01_cataluna")]
    return pid, page(pid, "Operativo - Dirección de centro", v, inter), v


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
    for builder in (page1, page2, page3):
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
