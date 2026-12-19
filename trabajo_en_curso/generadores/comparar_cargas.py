"""Compara dos fotos del modelo de prueba_carga_convocatoria.ps1 (RNF09): dimensiones, años presentes, campos por
convocatoria (registros, puntuaciones, sumas de claves) y K01, K03 y K10 de cada año y competencia.

Uso: python comparar_cargas.py foto_a.json foto_b.json
"""
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
import re
def norm(o):
    if isinstance(o,list): return [norm(x) for x in o]
    if isinstance(o,dict): return {re.sub(r'^.*\[(.*)\]$',r'\1',k):norm(v) for k,v in o.items()}
    return o
def load(p): return norm(json.load(open(p,encoding='utf-8-sig')))
a,b=load(sys.argv[1]),load(sys.argv[2])
def idx(rows,k): 
    rows=rows if isinstance(rows,list) else [rows]
    return {tuple(r[x] for x in k):r for r in rows}
print('Dimensiones A:',a['dimensiones']); print('Dimensiones B:',b['dimensiones'])
A=idx(a['por_anio'],['Anio']); B=idx(b['por_anio'],['Anio'])
print('Años solo en A:',sorted(set(A)-set(B)),'solo en B:',sorted(set(B)-set(A)))
campos=[k for k in next(iter(A.values())) if k!='Anio']
dif={}
for y in sorted(set(A)&set(B)):
    for k in campos:
        if A[y][k]!=B[y][k]: dif.setdefault(k,[]).append((y[0],A[y][k],B[y][k]))
for k,v in dif.items(): print('DIF',k,len(v),v[:4])
for y in sorted(B): 
    r=B[y]; print(y[0],r['AnioKey'],r['Indice'],r['Ultima'],r['Registros'],r['Puntuaciones'],r['MinID'],r['MaxID'])
KA=idx(a['kpis'],['Anio','Materia']); KB=idx(b['kpis'],['Anio','Materia'])
dk=[(k,m,KA[k].get(m),KB[k].get(m)) for k in sorted(set(KA)&set(KB)) for m in ('K01','K03','K10') if KA[k].get(m)!=KB[k].get(m)]
print('KPIs comunes',len(set(KA)&set(KB)),'diferencias',len(dk),dk[:6])
