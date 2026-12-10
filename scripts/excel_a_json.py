"""Convierte la hoja COORDENADAS a datos públicos mínimos. No modifica el Excel."""
import argparse, json, re, statistics, math, unicodedata
from pathlib import Path
from collections import Counter
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
def norm(x):
    return ''.join(c for c in unicodedata.normalize('NFD',str(x or '').strip().upper()) if unicodedata.category(c)!='Mn')
def clean(x): return ' '.join(str(x or '').split())
def parse(x):
    pattern=r'''(\d{1,3})\s*°\s*(\d{1,2})\s*['′]\s*(\d+(?:[.,]\d+)?)\s*["″]\s*([NSEWO])'''
    s=clean(x).upper(); matches=list(re.finditer(pattern,s)); vals=[]; axes=[]
    if len(matches)==2 and not re.sub(pattern,'',s).strip(' ,.;'):
        for m in matches:
            d,mi,se,h=m.groups(); d,mi,se=int(d),int(mi),float(se.replace(',','.')); axis='lat' if h in 'NS' else 'lng'
            if mi>=60 or se>=60 or d> (90 if axis=='lat' else 180): raise ValueError('GMS fuera de rango')
            vals.append((d+mi/60+se/3600)*(-1 if h in 'SWO' else 1)); axes.append(axis)
        if axes!=['lat','lng']: raise ValueError('Orden invertido o hemisferios ambiguos')
    else:
        parts=re.fullmatch(r'\s*([+-]?\d+(?:\.\d+)?)\s*[,; ]\s*([+-]?\d+(?:\.\d+)?)\s*',s)
        if not parts: raise ValueError('Coordenada vacía o formato no reconocido')
        vals=list(map(float,parts.groups()))
    a,b=vals
    if -82<=a<=-66 and -5<=b<=14: raise ValueError('Posible latitud/longitud invertidas')
    if not (-5<=a<=14 and -82<=b<=-66): raise ValueError('Fuera de extensión aproximada de Colombia')
    return round(a,8),round(b,8)
def main():
    p=argparse.ArgumentParser(); p.add_argument('excel'); p.add_argument('--detalles-revisados',action='store_true',help='Incluir texto libre solo tras revisión humana de privacidad'); args=p.parse_args()
    sheet=load_workbook(args.excel,data_only=True)['COORDENADAS']; rows=iter(sheet.values); headers=next(rows); cols={norm(v):i for i,v in enumerate(headers) if v}; required=['NUMERO','VEREDA','COORDENADAS']; missing=[k for k in required if k not in cols]
    if missing: raise SystemExit('Faltan columnas: '+str(missing))
    def get(row,key): return row[cols[key]] if key in cols else None
    data=[]; errors=[]; omitted=[]; group='Inicial'; seen=set()
    for n,row in enumerate(rows,2):
        if any(norm(v)=='REEMPLAZOS' for v in row): group='Reemplazo'; continue
        code=clean(get(row,'NUMERO'))
        if not code:
            if any(v is not None for v in row): errors.append({'fila':n,'problema':'Sin código'})
            continue
        if code in seen: errors.append({'fila':n,'codigo':code,'problema':'Código duplicado'}); continue
        seen.add(code)
        try: lat,lng=parse(get(row,'COORDENADAS'))
        except ValueError as e: errors.append({'fila':n,'codigo':code,'problema':str(e)}); continue
        details=clean(get(row,'INDICACIONES COMO LLEGAR')) if args.detalles_revisados else ''
        # Eliminar correo y secuencias de identificación/teléfono; revisar también nombres a mano.
        details=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','',details).strip()
        details=re.sub(r'\b(?:\d[ .-]?){7,15}\b','[dato omitido]',details)
        if code=='6' and args.detalles_revisados: details=re.sub(r'(?i)y se pregunta por la casa de los Ramirez','',details).strip(); omitted.append(code)
        if code=='17' and args.detalles_revisados: omitted.append(code)
        obs=clean(row[6]) if args.detalles_revisados and len(row)>6 and not headers[6] else ''
        data.append(dict(codigo=code,vereda=clean(get(row,'VEREDA')).upper(),municipio=clean(get(row,'MUNICIPIO')) or 'Por verificar',lat=lat,lng=lng,grupo=group,indicaciones=details,observaciones=obs,alertas=[]))
    counts=Counter((r['lat'],r['lng']) for r in data)
    if data:
        a=statistics.median(r['lat'] for r in data); b=statistics.median(r['lng'] for r in data)
        for r in data:
            if counts[r['lat'],r['lng']]>1: r['alertas'].append('Coordenada compartida')
            dist=111.2*math.hypot(r['lat']-a,(r['lng']-b)*math.cos(math.radians(a)))
            if dist>20: r['alertas'].append('Ubicación atípica: verificar antes de viajar')
    report=dict(registros=len(data),ubicaciones_unicas=len(counts),errores=errors,alertas=[{'codigo':r['codigo'],'alertas':r['alertas']} for r in data if r['alertas']],datum='WGS84 supuesto, no confirmado',criterio_atipicos='Más de 20 km de la mediana espacial',privacidad='Sin nombres, documentos ni teléfonos; texto libre requiere revisión',texto_revisado=omitted)
    (ROOT/'data').mkdir(exist_ok=True)
    for name,obj in [('predios',data),('validacion',report)]: (ROOT/'data'/f'{name}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
