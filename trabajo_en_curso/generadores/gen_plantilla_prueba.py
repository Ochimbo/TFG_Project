"""Genera la plantilla Excel para registrar los resultados de la prueba con usuarios (RNF02).

Las tareas, el SUS y las opciones son las de los cuadernillos de Documentation/Docu_Final/Prueba_usuarios/.
Uso: python trabajo_en_curso/generadores/gen_plantilla_prueba.py Documentation/Docu_Final/Prueba_usuarios/Plantilla_resultados_prueba_usuarios.xlsx
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

SALIDA = sys.argv[1]
N_PART = 7
PARTS = [f"P{i:02d}" for i in range(1, N_PART + 1)]
TAREAS = [
    (1, "Estratégico", "Puntuación media de matemáticas en Cataluña en 2025 y % de alumnado con nivel bajo.", "70,4 puntos (K01) y 22,7 % (K03)."),
    (2, "Estratégico", "Competencia que más ha bajado en 2025 respecto a la convocatoria anterior.", "Ciencias: −8,2 puntos (K10)."),
    (3, "Estratégico", "Convocatoria con la media más alta de matemáticas desde 2009. ¿Qué ocurre en 2020?", "2014 (81,0 puntos). 2020 sin prueba: hueco."),
    (4, "Táctico", "Área territorial más por debajo de Cataluña en matemáticas 2025 y por cuántos puntos.", "Barcelonès: −3,6 puntos (K07)."),
    (5, "Táctico", "En matemáticas 2025, ¿puntúan más los niños o las niñas? ¿Cuál es la diferencia?", "Los niños: +4,6 puntos (K04)."),
    (6, "Táctico", "Posición de Girona entre las áreas en lengua castellana 2025.", "9.ª de 12 (K09)."),
    (7, "Operativo", "Subcompetencia de matemáticas con la puntuación más baja en 2025, sin contexto.", "Relaciones y cambio: 66,1 puntos (K02)."),
    (8, "Operativo", "Con el contexto del Penedès, ¿matemáticas 2025 por encima o por debajo de Cataluña?", "Por debajo: −1,1 puntos (K07), desfavorable."),
    (9, "Todos", "Cambiar el año a 2023 en el operativo y volver al estratégico. ¿Qué año muestra?", "2023: el año se mantiene entre paneles."),
]
SUS = [
    "Creo que me gustaría usar este cuadro de mando con frecuencia.",
    "El cuadro de mando me ha parecido innecesariamente complejo.",
    "El cuadro de mando me ha parecido fácil de usar.",
    "Creo que necesitaría la ayuda de una persona con conocimientos técnicos para poder usar este cuadro de mando.",
    "Las distintas funciones del cuadro de mando están bien integradas.",
    "El cuadro de mando me ha parecido demasiado inconsistente.",
    "Imagino que la mayoría de las personas aprendería a usar este cuadro de mando muy rápidamente.",
    "El cuadro de mando me ha parecido muy engorroso de usar.",
    "Me he sentido muy seguro o segura al usar el cuadro de mando.",
    "He necesitado aprender muchas cosas antes de poder manejar el cuadro de mando.",
]
VALORACION = ["La peor imaginable", "Pésima", "Mala", "Aceptable", "Buena", "Excelente", "La mejor imaginable"]
PERFILES = ["Estratégico", "Táctico", "Operativo", "Otro"]
FRECUENCIA_USO = ["Nunca", "Alguna vez", "Habitualmente"]
FRECUENCIA_DATOS = ["Casi nunca", "Cada mes", "Cada semana", "A diario"]
RESULTADOS = ["Sí", "Con ayuda", "No"]

F = "Arial"
ROJO = "BF0000"
fuente = Font(name=F, size=10)
negrita = Font(name=F, size=10, bold=True)
cabecera_font = Font(name=F, size=10, bold=True, color="FFFFFF")
cabecera_fill = PatternFill("solid", fgColor=ROJO)
entrada_fill = PatternFill("solid", fgColor="FFF2CC")  # amarillo suave: celdas que se rellenan
calculo_fill = PatternFill("solid", fgColor="F2F2F2")  # gris: calculado
fino = Side(style="thin", color="BFBFBF")
borde = Border(left=fino, right=fino, top=fino, bottom=fino)
ajuste = Alignment(wrap_text=True, vertical="top")
centro = Alignment(horizontal="center", vertical="center", wrap_text=True)

wb = Workbook()


def titulo(ws, texto, sub=None):
    ws["A1"] = texto
    ws["A1"].font = Font(name=F, size=14, bold=True, color=ROJO)
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(name=F, size=10, italic=True, color="595959")


def cabecera(ws, fila, textos, col=1):
    for i, t in enumerate(textos):
        c = ws.cell(row=fila, column=col + i, value=t)
        c.font, c.fill, c.alignment, c.border = cabecera_font, cabecera_fill, centro, borde


def celda(ws, fila, col, valor=None, tipo="entrada", fmt=None, al=None):
    c = ws.cell(row=fila, column=col, value=valor)
    c.font, c.border = fuente, borde
    c.alignment = al or (ajuste if tipo == "texto" else centro)
    if tipo == "entrada":
        c.fill = entrada_fill
    elif tipo == "calculo":
        c.fill = calculo_fill
    if fmt:
        c.number_format = fmt
    return c


def lista(ws, opciones, rango):
    dv = DataValidation(type="list", formula1='"' + ",".join(opciones) + '"', allow_blank=True)
    dv.error, dv.errorTitle = "Elija un valor de la lista.", "Valor no válido"
    ws.add_data_validation(dv)
    dv.add(rango)


def entero(ws, a, b, rango):
    dv = DataValidation(type="whole", operator="between", formula1=str(a), formula2=str(b), allow_blank=True)
    dv.error, dv.errorTitle = f"Escriba un número entero entre {a} y {b}.", "Valor no válido"
    ws.add_data_validation(dv)
    dv.add(rango)


# ---------------------------------------------------------------- Instrucciones
ws = wb.active
ws.title = "Instrucciones"
titulo(ws, "Prueba con usuarios del CMI: registro de resultados",
       "Plantilla para pasar a limpio los cuadernillos en papel. Criterio del RNF02: al menos 5 participantes y SUS medio de 68 o más.")
filas = [
    ("Cómo se usa", ""),
    ("1.", "Rellene solo las celdas amarillas. Las grises se calculan solas."),
    ("2.", "Participantes: una fila por persona (P01 a P07), con el cuestionario inicial y la duración de la sesión."),
    ("3.", "Tareas: una fila por participante y tarea, con la hoja de registro de la moderadora (resultado, tiempo y observaciones) y el SEQ de la hoja 3 del cuadernillo."),
    ("4.", "SUS: las diez respuestas de la hoja 4 (de 1 a 5) y la valoración global. Si falta una respuesta, déjela vacía: se cuenta como 3, igual que en la hoja de puntuación."),
    ("5.", "Comentarios: las cuatro preguntas abiertas de la hoja 5."),
    ("6.", "Resumen: resultados por participante y por tarea, y el estado del RNF02, listos para la Sección 10.4.2 de la memoria."),
    ("", ""),
    ("Códigos", ""),
    ("Resultado", "Sí = respuesta esperada sin ayuda · Con ayuda = después de una pista · No = no llega o abandona."),
    ("Tiempo", "En segundos, desde que se termina de leer la tarea hasta la respuesta."),
    ("SEQ", "1 = muy difícil … 7 = muy fácil."),
    ("SUS", "1 = totalmente en desacuerdo … 5 = totalmente de acuerdo. Puntuación de 0 a 100."),
    ("", ""),
    ("Datos personales", "No escriba nombres ni datos que identifiquen a nadie: solo el código P01, P02… y el perfil."),
]
for i, (a, b) in enumerate(filas, start=4):
    ws.cell(row=i, column=1, value=a).font = negrita if b == "" or a in ("Resultado", "Tiempo", "SEQ", "SUS", "Datos personales") else fuente
    ws.cell(row=i, column=2, value=b).font = fuente
    ws.cell(row=i, column=2).alignment = ajuste
r = 4 + len(filas) + 1
ws.cell(row=r, column=1, value="Ejemplo de una fila de la hoja Tareas (no se cuenta en los resultados)").font = negrita
cabecera(ws, r + 1, ["Participante", "Tarea", "Panel", "Resultado", "Tiempo (s)", "SEQ (1-7)", "Observaciones"])
ejemplo = ["P01", 4, "Táctico", "Con ayuda", 95, 4, "Buscó el área en las tarjetas antes que en el gráfico de barras."]
for j, v in enumerate(ejemplo, start=1):
    c = celda(ws, r + 2, j, v, tipo="texto" if j == 7 else "ninguno")
    c.font = Font(name=F, size=10, italic=True, color="595959")
ws.column_dimensions["A"].width = 18
ws.column_dimensions["B"].width = 100
for col in "CDEFG":
    ws.column_dimensions[col].width = 14
ws.column_dimensions["G"].width = 40

# ---------------------------------------------------------------- Participantes
wp = wb.create_sheet("Participantes")
titulo(wp, "Participantes y cuestionario inicial", "Hoja 2 del cuadernillo del participante y hoja de registro de la moderadora.")
cols = ["Participante", "Perfil", "Perfil (si es Otro)", "¿Ha usado Power BI u otra herramienta de cuadros de mando?",
        "¿Ha consultado los informes de las competencias básicas?", "¿Con qué frecuencia trabaja con datos o indicadores?",
        "Fecha de la sesión", "Duración de la sesión (min)"]
cabecera(wp, 4, cols)
for i, p in enumerate(PARTS):
    f = 5 + i
    celda(wp, f, 1, p, tipo="calculo")
    for c in range(2, 9):
        celda(wp, f, c, tipo="entrada", fmt="dd/mm/yyyy" if c == 7 else None)
ult = 4 + N_PART
lista(wp, PERFILES, f"B5:B{ult}")
lista(wp, FRECUENCIA_USO, f"D5:E{ult}")
lista(wp, FRECUENCIA_DATOS, f"F5:F{ult}")
entero(wp, 1, 240, f"H5:H{ult}")
for c, w in zip("ABCDEFGH", [13, 14, 18, 26, 26, 24, 14, 14]):
    wp.column_dimensions[c].width = w
wp.row_dimensions[4].height = 45
wp.freeze_panes = "B5"

# ---------------------------------------------------------------- Tareas
wt = wb.create_sheet("Tareas")
titulo(wt, "Resultado de cada tarea", "Hoja de registro de la moderadora y hoja 3 del cuadernillo (SEQ). Una fila por participante y tarea.")
cabecera(wt, 4, ["Participante", "Tarea", "Panel", "Resultado", "Tiempo (s)", "SEQ (1-7)", "Observaciones", "Tarea (enunciado)", "Respuesta esperada"])
f = 5
for p in PARTS:
    for n, panel, enun, resp in TAREAS:
        celda(wt, f, 1, p, tipo="calculo")
        celda(wt, f, 2, n, tipo="calculo")
        celda(wt, f, 3, panel, tipo="calculo")
        celda(wt, f, 4, tipo="entrada")
        celda(wt, f, 5, tipo="entrada", fmt="0")
        celda(wt, f, 6, tipo="entrada")
        celda(wt, f, 7, tipo="entrada", al=ajuste)
        celda(wt, f, 8, enun, tipo="texto").font = Font(name=F, size=9, color="595959")
        celda(wt, f, 9, resp, tipo="texto").font = Font(name=F, size=9, color="595959")
        if n == 9:
            for c in range(1, 10):
                wt.cell(row=f, column=c).border = Border(left=fino, right=fino, top=fino, bottom=Side(style="medium", color="7F7F7F"))
        f += 1
T_ULT = f - 1
lista(wt, RESULTADOS, f"D5:D{T_ULT}")
entero(wt, 0, 600, f"E5:E{T_ULT}")
entero(wt, 1, 7, f"F5:F{T_ULT}")
for c, w in zip("ABCDEFGHI", [13, 8, 12, 12, 11, 10, 45, 55, 38]):
    wt.column_dimensions[c].width = w
wt.freeze_panes = "D5"

# ---------------------------------------------------------------- SUS
wsus = wb.create_sheet("SUS")
titulo(wsus, "Cuestionario SUS y valoración global",
       "Hoja 4 del cuadernillo. Impares: r − 1; pares: 5 − r; respuesta vacía = 3. SUS = suma × 2,5 (0 a 100).")
cab = ["Participante"] + [f"P{k}" for k in range(1, 11)] + ["Valoración global"] + [f"C{k}" for k in range(1, 11)] + ["Suma (0-40)", "SUS (0-100)"]
cabecera(wsus, 4, cab)
for k in range(10):
    wsus.cell(row=4, column=2 + k).comment = None
for i, p in enumerate(PARTS):
    f = 5 + i
    celda(wsus, f, 1, p, tipo="calculo")
    for k in range(10):
        celda(wsus, f, 2 + k, tipo="entrada")
    celda(wsus, f, 12, tipo="entrada")
    hay = f"COUNT($B{f}:$K{f})=0"
    for k in range(10):
        resp = f"{get_column_letter(2 + k)}{f}"
        val = f'IF({resp}="",3,{resp})'
        formula = f"={val}-1" if k % 2 == 0 else f"=5-{val}"
        celda(wsus, f, 13 + k, f'=IF({hay},"",{formula[1:]})', tipo="calculo")
    celda(wsus, f, 23, f'=IF({hay},"",SUM(M{f}:V{f}))', tipo="calculo")
    celda(wsus, f, 24, f'=IF({hay},"",W{f}*2.5)', tipo="calculo", fmt="0.0")
S_ULT = 4 + N_PART
entero(wsus, 1, 5, f"B5:K{S_ULT}")
lista(wsus, VALORACION, f"L5:L{S_ULT}")
fr = S_ULT + 2
wsus.cell(row=fr, column=1, value="Afirmaciones").font = negrita
for k, txt in enumerate(SUS):
    wsus.cell(row=fr + 1 + k, column=1, value=f"P{k + 1}").font = negrita
    c = wsus.cell(row=fr + 1 + k, column=2, value=txt + ("  (impar: r − 1)" if k % 2 == 0 else "  (par: 5 − r)"))
    c.font = fuente
wsus.column_dimensions["A"].width = 13
for k in range(10):
    wsus.column_dimensions[get_column_letter(2 + k)].width = 6
wsus.column_dimensions["L"].width = 20
for k in range(10):
    wsus.column_dimensions[get_column_letter(13 + k)].width = 5
wsus.column_dimensions["W"].width = 11
wsus.column_dimensions["X"].width = 11
wsus.freeze_panes = "B5"

# ---------------------------------------------------------------- Comentarios
wc = wb.create_sheet("Comentarios")
titulo(wc, "Comentarios", "Hoja 5 del cuadernillo, copiada tal cual. Antes de subir el fichero al repositorio, revise que ningún comentario permita identificar a nadie (nombre, centro concreto, cargo único).")
preg = ["¿Qué es lo que más le ha gustado o le ha resultado más útil?", "¿Qué le ha resultado más difícil o confuso?",
        "¿Echa en falta alguna información o alguna función para su trabajo?", "¿Cambiaría algo para que fuera más fácil de usar?",
        "Observaciones generales de la moderadora"]
cabecera(wc, 4, ["Participante"] + preg)
for i, p in enumerate(PARTS):
    f = 5 + i
    celda(wc, f, 1, p, tipo="calculo")
    for c in range(2, 7):
        celda(wc, f, c, tipo="entrada", al=ajuste)
    wc.row_dimensions[f].height = 60
wc.column_dimensions["A"].width = 13
for c in "BCDEF":
    wc.column_dimensions[c].width = 38
wc.row_dimensions[4].height = 45
wc.freeze_panes = "B5"

# ---------------------------------------------------------------- Resumen
wr = wb.create_sheet("Resumen")
titulo(wr, "Resumen de los resultados", "Se calcula solo. Estos son los datos que van a la Sección 10.4.2 de la memoria.")
cabecera(wr, 4, ["Participante", "Perfil", "Tareas sin ayuda (de 9)", "Con ayuda", "No completadas", "Tiempo total (min)",
                 "SEQ medio (1-7)", "SUS (0-100)", "Valoración global", "Duración de la sesión (min)"])
TA = f"Tareas!$A$5:$A${T_ULT}"
for i, p in enumerate(PARTS):
    f = 5 + i
    pf = 5 + i  # misma fila en Participantes y SUS
    celda(wr, f, 1, p, tipo="calculo")
    celda(wr, f, 2, f'=IF(Participantes!B{pf}="","",Participantes!B{pf})', tipo="calculo")
    hay = f'COUNTIFS({TA},A{f},Tareas!$D$5:$D${T_ULT},"<>")=0'
    for col, res in ((3, "Sí"), (4, "Con ayuda"), (5, "No")):
        celda(wr, f, col, f'=IF({hay},"",COUNTIFS({TA},A{f},Tareas!$D$5:$D${T_ULT},"{res}"))', tipo="calculo")
    celda(wr, f, 6, f'=IF(COUNTIFS({TA},A{f},Tareas!$E$5:$E${T_ULT},"<>")=0,"",SUMIFS(Tareas!$E$5:$E${T_ULT},{TA},A{f})/60)',
          tipo="calculo", fmt="0.0")
    celda(wr, f, 7, f'=IF(COUNTIFS({TA},A{f},Tareas!$F$5:$F${T_ULT},"<>")=0,"",AVERAGEIFS(Tareas!$F$5:$F${T_ULT},{TA},A{f}))',
          tipo="calculo", fmt="0.0")
    celda(wr, f, 8, f"=SUS!X{pf}", tipo="calculo", fmt="0.0")
    celda(wr, f, 9, f'=IF(SUS!L{pf}="","",SUS!L{pf})', tipo="calculo")
    celda(wr, f, 10, f'=IF(Participantes!H{pf}="","",Participantes!H{pf})', tipo="calculo", fmt="0")
R_ULT = 4 + N_PART
fm = R_ULT + 1
celda(wr, fm, 1, "Media", tipo="calculo").font = negrita
for col in range(3, 9):
    L = get_column_letter(col)
    c = celda(wr, fm, col, f'=IF(COUNT({L}5:{L}{R_ULT})=0,"",AVERAGE({L}5:{L}{R_ULT}))', tipo="calculo", fmt="0.0")
    c.font = negrita

# Estado del RNF02
fe = fm + 2
wr.cell(row=fe, column=1, value="RNF02").font = negrita
filas_rnf = [
    ("Participantes con SUS", f"=COUNT(H5:H{R_ULT})", "0"),
    ("SUS medio", f'=IF(COUNT(H5:H{R_ULT})=0,"",AVERAGE(H5:H{R_ULT}))', "0.0"),
    ("Criterio", "Al menos 5 participantes y SUS medio de 68 o más", None),
    ("Estado", f'=IF(COUNT(H5:H{R_ULT})<5,"Pendiente: faltan participantes",IF(AVERAGE(H5:H{R_ULT})>=68,"Cumple","No cumple"))', None),
]
for k, (etq, val, fmt) in enumerate(filas_rnf):
    wr.cell(row=fe + 1 + k, column=1, value=etq).font = fuente
    c = celda(wr, fe + 1 + k, 2, val, tipo="calculo", fmt=fmt, al=Alignment(horizontal="left", vertical="center"))
    wr.merge_cells(start_row=fe + 1 + k, start_column=2, end_row=fe + 1 + k, end_column=5)
estado = f"B{fe + 4}"
wr.conditional_formatting.add(estado, CellIsRule(operator="equal", formula=['"Cumple"'], fill=PatternFill("solid", fgColor="C6EFCE"), font=Font(name=F, bold=True, color="006100")))
wr.conditional_formatting.add(estado, CellIsRule(operator="equal", formula=['"No cumple"'], fill=PatternFill("solid", fgColor="FFC7CE"), font=Font(name=F, bold=True, color="9C0006")))

# Horas dedicadas a la prueba (para la tabla de horas de la memoria)
fh = fe + 7
wr.cell(row=fh, column=1, value="Horas dedicadas a la prueba").font = negrita
celda(wr, fh + 1, 1, "Sesiones con participantes (h)", tipo="ninguno", al=Alignment(horizontal="left"))
celda(wr, fh + 1, 2, f"=SUM(J5:J{R_ULT})/60", tipo="calculo", fmt="0.0")
celda(wr, fh + 2, 1, "Preparación, desplazamientos y análisis (h)", tipo="ninguno", al=Alignment(horizontal="left"))
celda(wr, fh + 2, 2, tipo="entrada", fmt="0.0")
celda(wr, fh + 3, 1, "Total (h)", tipo="ninguno", al=Alignment(horizontal="left")).font = negrita
celda(wr, fh + 3, 2, f"=B{fh + 1}+B{fh + 2}", tipo="calculo", fmt="0.0").font = negrita

# Por tarea
ft = fh + 6
wr.cell(row=ft - 1, column=1, value="Resultados por tarea").font = negrita
cabecera(wr, ft, ["Tarea", "Panel", "Respuestas", "% sin ayuda", "% con ayuda", "% no completada", "Tiempo medio (s)", "SEQ medio (1-7)"])
TB = f"Tareas!$B$5:$B${T_ULT}"
for k, (n, panel, _, _) in enumerate(TAREAS):
    f = ft + 1 + k
    celda(wr, f, 1, n, tipo="calculo")
    celda(wr, f, 2, panel, tipo="calculo")
    celda(wr, f, 3, f'=COUNTIFS({TB},A{f},Tareas!$D$5:$D${T_ULT},"<>")', tipo="calculo", fmt="0")
    for col, res in ((4, "Sí"), (5, "Con ayuda"), (6, "No")):
        celda(wr, f, col, f'=IF(C{f}=0,"",COUNTIFS({TB},A{f},Tareas!$D$5:$D${T_ULT},"{res}")/C{f})', tipo="calculo", fmt="0%")
    celda(wr, f, 7, f'=IF(COUNTIFS({TB},A{f},Tareas!$E$5:$E${T_ULT},"<>")=0,"",AVERAGEIFS(Tareas!$E$5:$E${T_ULT},{TB},A{f}))', tipo="calculo", fmt="0")
    celda(wr, f, 8, f'=IF(COUNTIFS({TB},A{f},Tareas!$F$5:$F${T_ULT},"<>")=0,"",AVERAGEIFS(Tareas!$F$5:$F${T_ULT},{TB},A{f}))', tipo="calculo", fmt="0.0")
for c, w in zip("ABCDEFGHIJ", [34, 14, 13, 12, 14, 14, 15, 13, 20, 14]):
    wr.column_dimensions[c].width = w
wr.row_dimensions[4].height = 45
wr.row_dimensions[ft].height = 30

for hoja in wb.worksheets:
    hoja.sheet_view.showGridLines = False
wb.move_sheet("Resumen", offset=-4)  # Resumen justo después de Instrucciones
wb.calculation.fullCalcOnLoad = True  # Excel calcula las fórmulas al abrir el fichero
wb.save(SALIDA)
print("ok", SALIDA)
