import zipfile, pathlib, json, xml.etree.ElementTree as E, io, re, hashlib
root=pathlib.Path(__file__).resolve().parents[1]; z=zipfile.ZipFile(root/'private-source/Project_60_LPA_COMPLETE.zip'); assert z.testzip() is None
q=lambda s:"'"+str(s).replace("'","''")+"'"
rows=[]; docs=[]
for n in z.namelist():
 if n.endswith(('.md','.txt','.csv')):
  body=z.read(n).decode('utf-8'); docs.append((n,body)); rows.append('insert into public.documents(id,title,body) values ('+','.join(map(q,[n,pathlib.Path(n).stem.replace('_',' '),body]))+') on conflict(id) do update set title=excluded.title,body=excluded.body;')
w=zipfile.ZipFile(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('Tracker_V18.xlsx'))))); ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ss=[]
if 'xl/sharedStrings.xml' in w.namelist(): ss=[''.join(t.itertext()) for t in E.fromstring(w.read('xl/sharedStrings.xml'))]
sheets=E.fromstring(w.read('xl/workbook.xml')).find('m:sheets',ns); count=0
for i,s in enumerate(sheets,1):
 name=s.attrib['name']; data=[]
 for r in E.fromstring(w.read(f'xl/worksheets/sheet{i}.xml')).findall('.//m:row',ns):
  cells={}
  for c in r:
   col=re.match('[A-Z]+',c.attrib['r']).group(); v=c.find('m:v',ns); t=c.attrib.get('t'); val=v.text if v is not None else ''
   if t=='s': val=ss[int(val)]
   if t=='inlineStr': val=''.join(c.find('m:is',ns).itertext())
   cells[col]=val
  data.append(cells)
 if not data: continue
 headers=data[0]
 if name.endswith('Checklist') or name in ('DSA','SQL Practice','Cross Guide Audit','Graduation','Projects'):
  for j,r in enumerate(data[1:],2):
   if not r.get('A') or not r.get('B'): continue
   obj={headers.get(k,k):v for k,v in r.items() if v and headers.get(k) and k in 'ABCDEFGH' and headers[k] not in ('Status','Evidence','Evidence / notes','Evidence notes','Last reviewed','Next review')}; title=next((obj[k] for k in ('Microtopic','Topic / evidence requirement','Topic / evidence','Mastery item','Mastery evidence','Task','Problem','Topic / exit task','Closure work','Criterion','Scope') if k in obj),r.get('B'))
   rows.append('insert into public.tasks(id,category,title,details) values ('+','.join(map(q,[f'{name}:{j}',name,title,json.dumps(obj,ensure_ascii=False)]))+ '::jsonb) on conflict(id) do update set title=excluded.title,details=excluded.details;'); count+=1
(root/'supabase/seed.sql').write_text('begin;\n'+'\n'.join(rows)+'\ncommit;\n'); print(len(docs),'documents;',count,'task rows')
