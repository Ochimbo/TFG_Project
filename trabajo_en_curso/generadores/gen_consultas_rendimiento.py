"""Genera las consultas DAX de cada elemento visual del informe para cada interacción de la prueba de rendimiento
(RNF01, Sección 10.3 de la memoria). Las ejecuta medir_rendimiento.ps1.

Lee de la definición PBIR de cada página los campos de cada elemento visual, sus filtros, la selección inicial de los
segmentadores y las interacciones desactivadas. Escenarios: abrir la página y cambiar cada segmentador al valor de
prueba de VALORES.

Uso: python gen_consultas_rendimiento.py [salida.json]
     (por defecto, consultas_rendimiento.json en la carpeta actual)
"""
import json, os, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = os.path.join(RAIZ, 'PowerBI', 'CMI_Educacion_Primaria.Report', 'definition', 'pages')
SALIDA = sys.argv[1] if len(sys.argv) > 1 else 'consultas_rendimiento.json'
# Valor de prueba de cada segmentador. El selector de evolución no se cambia: su filtro de visual deja un solo valor.
valores = {
    'DimAnio.Anio': 2019,
    'DimCompetencia.Materia': 'Matemáticas',
    'DimContextoCentro.AreaTerritorial': 'Penedès',
    'DimContextoCentro.Habitat': 'Hasta 10.000 hab.',
    'DimContextoCentro.Naturaleza': 'Pública',
    'DimPerfilAlumno.Genero': 'Niña',
    'DimCalidadDato.MotivoPrincipal': 'Censurada',
}


def lit(v):
    v = v['Literal']['Value']
    if v.endswith('L') and v[:-1].lstrip('-').isdigit():
        return v[:-1]
    if v.startswith("'") and v.endswith("'"):
        return '"' + v[1:-1].replace("''", "'").replace('"', '""') + '"'
    if v.endswith('D') or v.endswith('M'):
        return v[:-1]
    return v.upper() if v in ('true', 'false') else v


def col(e):
    c = e['Column']
    ent = c['Expression']['SourceRef'].get('Entity') or c['Expression']['SourceRef'].get('Source')
    return ent, c['Property']


def dax_col(ent, prop):
    return f"'{ent}'[{prop}]"


def filtro_dax(f):
    """Convierte un filtro Version 2 (In / Not In) en una tabla de filtro DAX. Devuelve (clave columna, dax)."""
    alias = {x['Name']: x['Entity'] for x in f['From']}
    out = []
    for w in f.get('Where', []):
        cond = w['Condition']
        neg = False
        if 'Not' in cond:
            neg, cond = True, cond['Not']['Expression']
        if 'In' not in cond:
            raise ValueError('filtro no soportado: ' + json.dumps(cond)[:200])
        expr = cond['In']['Expressions'][0]['Column']
        ent = alias.get(expr['Expression']['SourceRef'].get('Source'), expr['Expression']['SourceRef'].get('Entity'))
        c = dax_col(ent, expr['Property'])
        vals = ', '.join(lit(v[0]) for v in cond['In']['Values'])
        if neg:
            out.append((f'{ent}.{expr["Property"]}', f'FILTER(ALL({c}), NOT {c} IN {{{vals}}})'))
        else:
            out.append((f'{ent}.{expr["Property"]}', f'TREATAS({{{vals}}}, {c})'))
    return out


def campo(p):
    f = p['field']
    if 'Measure' in f:
        return 'm', f['Measure']['Property']
    if 'Column' in f:
        return 'c', dax_col(*col(f))
    if 'Aggregation' in f:
        a = f['Aggregation']
        return 'c', dax_col(*col(a['Expression']))
    raise ValueError(json.dumps(f)[:200])


consultas = []
for pagina in sorted(os.listdir(PAGES)):
    d = os.path.join(PAGES, pagina)
    if not os.path.isdir(d):
        continue
    page = json.load(open(os.path.join(d, 'page.json'), encoding='utf-8'))
    sin_filtro = {(i['source'], i['target']) for i in page.get('visualInteractions', []) if i['type'] == 'NoFilter'}
    filtros_pagina = []
    for f in page.get('filterConfig', {}).get('filters', []):
        if 'filter' in f:
            filtros_pagina += filtro_dax(f['filter'])
    visuales, segmentadores = {}, {}
    for v in sorted(os.listdir(os.path.join(d, 'visuals'))):
        j = json.load(open(os.path.join(d, 'visuals', v, 'visual.json'), encoding='utf-8'))
        vis = j.get('visual', {})
        tipo = vis.get('visualType')
        q = vis.get('query', {}).get('queryState', {})
        if not q:
            continue
        grupos, medidas = [], []
        for rol, st in q.items():
            for p in st.get('projections', []):
                k, x = campo(p)
                (medidas if k == 'm' else grupos).append(x)
        fv = []
        for f in j.get('filterConfig', {}).get('filters', []):
            if 'filter' in f:
                fv += filtro_dax(f['filter'])
        nombre = j.get('name', v)
        visuales[nombre] = dict(tipo=tipo, grupos=grupos, medidas=medidas, filtros=fv)
        if tipo == 'slicer':
            sel = []
            for g in vis.get('objects', {}).get('general', []):
                fl = g.get('properties', {}).get('filter', {}).get('filter')
                if fl:
                    sel += filtro_dax(fl)
            ent_prop = grupos[0].replace("'", '').replace('[', '.').rstrip(']')
            segmentadores[nombre] = dict(columna=grupos[0], clave=ent_prop, seleccion=sel)

    def consulta(nombre, estado):
        """estado: {segmentador: lista de (clave, dax)} con la selección de cada segmentador."""
        v = visuales[nombre]
        filtros = list(filtros_pagina) + list(v['filtros'])
        for s, sel in estado.items():
            if s == nombre or (s, nombre) in sin_filtro:
                continue
            filtros += sel
        args = list(dict.fromkeys(v['grupos'])) + [f for _, f in filtros]
        if v['medidas']:
            args += [f'"m{i}", [{m}]' for i, m in enumerate(dict.fromkeys(v['medidas']))]
        elif not v['grupos']:
            return None
        return 'EVALUATE SUMMARIZECOLUMNS(' + ', '.join(args) + ')'

    defecto = {s: x['seleccion'] for s, x in segmentadores.items()}
    escenarios = [('Cambio a la página', defecto, list(visuales))]
    for s, x in segmentadores.items():
        if x['clave'] not in valores:
            continue
        val = valores[x['clave']]
        val_dax = str(val) if isinstance(val, (int, float)) else '"' + val.replace('"', '""') + '"'
        estado = dict(defecto)
        estado[s] = [(x['clave'], f'TREATAS({{{val_dax}}}, {x["columna"]})')]
        afectados = [n for n in visuales if n != s and visuales[n]['tipo'] != 'slicer' and (s, n) not in sin_filtro]
        escenarios.append((f'Segmentador {x["clave"]} = {val}', estado, afectados))
    for esc, estado, afectados in escenarios:
        for n in afectados:
            dax = consulta(n, estado)
            if dax:
                consultas.append(dict(pagina=pagina, escenario=esc, visual=n, tipo=visuales[n]['tipo'], dax=dax))

json.dump(consultas, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(consultas), 'consultas')
for pg in sorted({c['pagina'] for c in consultas}):
    print(pg, sorted({c['escenario'] for c in consultas if c['pagina'] == pg}))
