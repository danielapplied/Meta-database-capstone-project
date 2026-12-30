"""Generate an editable Tableau XML starter + packaged local CSVs.
The XML is structurally inspected, but Tableau Desktop is needed to validate rendering.
"""
import csv, zipfile, shutil
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'tableau'
DAT=HERE/'Data'
DAT.mkdir(exist_ok=True)
shutil.copyfile(ROOT/'data'/'tableau_sales.csv',DAT/'tableau_sales.csv')
with (DAT/'tableau_sales.csv').open(encoding='utf-8',newline='') as f:
    reader=csv.DictReader(f);raw_fields=reader.fieldnames;data=list(reader)
customer=defaultdict(Decimal)
for r in data: customer[r['CustomerName']]+=Decimal(r['Sales'])
top=sorted(customer.items(),key=lambda a:(-a[1],a[0]))[:10]
with (DAT/'top_customer_sales.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerow(['CustomerName','Sales']);w.writerows(top)

def el(parent,tag,attrs=None,txt=None):
    n=E.SubElement(parent,tag,{k:str(v) for k,v in (attrs or {}).items()});n.text=txt;return n
E.register_namespace('user','http://www.tableausoftware.com/xml/user')
root=E.Element('workbook',{'original-version':'18.1','version':'18.1','source-platform':'win',
    'xmlns:user':'http://www.tableausoftware.com/xml/user'})
el(root,'preferences')
sources=el(root,'datasources')
TYPES={k:'string' for k in raw_fields}
for k in ['Cost','Sales','Discount','DeliveryCost','GrossMarginProxy']:TYPES[k]='real'
for k in ['SourceRowNumber','Quantity','OrderYear']:TYPES[k]='integer'
for k in ['OrderDate','DeliveryDate']:TYPES[k]='date'
CAPTIONS={'GrossMarginProxy':'Gross margin proxy','OrderYear':'Order year','CustomerName':'Customer name','CuisineName':'Cuisine','CourseName':'Course'}
MEASURES={'Sales','Cost','Discount','DeliveryCost','GrossMarginProxy','Quantity'}
def datasource(name, caption, filename, fields):
    ds=el(sources,'datasource',{'caption':caption,'inline':'true','name':name,'version':'18.1'})
    conn=el(ds,'connection',{'class':'textscan','directory':'Data','filename':filename,'password':'','server':''})
    rel=el(conn,'relation',{'name':filename,'table':f'[{filename}]','type':'table'})
    cols=el(rel,'columns',{'character-set':'UTF-8','header':'yes','locale':'en_US','separator':',','one-line': 'yes'})
    for i,k in enumerate(fields):
        el(cols,'column',{'datatype':TYPES[k],'name':k,'ordinal':i})
    md=el(conn,'metadata-records')
    for i,k in enumerate(fields):
        rec=el(md,'metadata-record',{'class':'column'})
        el(rec,'remote-name',txt=k)
        el(rec,'remote-type',txt={'string':'129','real':'5','integer':'20','date':'133'}[TYPES[k]])
        el(rec,'local-name',txt=f'[{k}]')
        el(rec,'parent-name',txt=f'[{filename}]')
        el(rec,'remote-alias',txt=k)
        el(rec,'ordinal',txt=str(i))
        el(rec,'local-type',txt=TYPES[k])
        el(rec,'aggregation',txt='Sum' if k in MEASURES else 'Count')
        el(rec,'contains-null',txt='false')
    for k in fields:
        el(ds,'column',{'caption':CAPTIONS.get(k,k),'datatype':TYPES[k],'name':f'[{k}]',
            'role':'measure' if k in MEASURES else 'dimension','type':'quantitative' if k in MEASURES else ('ordinal' if k=='OrderYear' else 'nominal')})
    return ds
names={'raw':'textscan.lemon_sales','top':'textscan.lemon_top_customers'}
captions={'raw':'Little Lemon sales detail','top':'Top 10 customer sales'}
datasource(names['raw'],captions['raw'],'tableau_sales.csv',raw_fields)
datasource(names['top'],captions['top'],'top_customer_sales.csv',['CustomerName','Sales'])
sheets=el(root,'worksheets')
specs=[
 ('Customer Sales','top','CustomerName','Sales','Bar',True),
 ('Cuisine Sales','raw','CuisineName','Sales','Bar',True),
 ('Sales Trend','raw','OrderYear','Sales','Line',False),
 ('Profit Proxy by Cuisine','raw','CuisineName','GrossMarginProxy','Bar',True),
 ('Course Sales','raw','CourseName','Sales','Bar',True)]
def instance(field):
    return f'[sum:{field}:qk]' if field in MEASURES else f'[none:{field}:nk]'
for title,source,dim,measure,mark,horizontal in specs:
    dsname=names[source]
    sheet=el(sheets,'worksheet',{'name':title})
    table=el(sheet,'table');view=el(table,'view')
    dss=el(view,'datasources');el(dss,'datasource',{'caption':captions[source],'name':dsname})
    deps=el(view,'datasource-dependencies',{'datasource':dsname})
    for k in (dim,measure):
        el(deps,'column',{'caption':CAPTIONS.get(k,k),'datatype':TYPES[k],'name':f'[{k}]',
            'role':'measure' if k in MEASURES else 'dimension','type':'quantitative' if k in MEASURES else ('ordinal' if k=='OrderYear' else 'nominal')})
        el(deps,'column-instance',{'column':f'[{k}]','derivation':'Sum' if k in MEASURES else 'None',
              'name':instance(k),'pivot':'key','type':'quantitative' if k in MEASURES else 'nominal'})
    el(view,'aggregation',{'value':'true'})
    el(table,'style')
    panes=el(table,'panes');pane=el(panes,'pane',{'selection-relaxation-option':'selection-relaxation-allow'})
    el(pane,'view');el(pane,'mark',{'class':mark})
    el(table,'rows',txt=f'[{dsname}].{instance(dim if horizontal else measure)}')
    el(table,'cols',txt=f'[{dsname}].{instance(measure if horizontal else dim)}')
dashboards=el(root,'dashboards')
d=el(dashboards,'dashboard',{'name':'Little Lemon Sales Dashboard','enable-sort-zone-taborder':'true'})
el(d,'style');el(d,'size',{'maxwidth':'1200','maxheight':'850','minwidth':'1200','minheight':'850'})
zones=el(d,'zones')
for i,name in enumerate([x[0] for x in specs[:4]],1):
    el(zones,'zone',{'id':i,'name':name,'type-v2':'worksheet','x':str(0 if i%2 else 50000),
       'y':str(0 if i<=2 else 50000),'w':'50000','h':'50000','show-title':'true'})
windows=el(root,'windows',{'saved-dpi-scale-factor':'1.0','source-height':'900'})
for title,*_ in specs:
    w=el(windows,'window',{'class':'worksheet','name':title});el(w,'viewpoint')
el(windows,'window',{'class':'dashboard','name':'Little Lemon Sales Dashboard','maximized':'true'})
E.indent(root,space='  ')
twb=HERE/'Little_Lemon_Sales_Starter.twb'
E.ElementTree(root).write(twb,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(HERE/'Little_Lemon_Sales_Starter.twbx','w',compression=zipfile.ZIP_DEFLATED) as z:
    z.write(twb,twb.name)
    for f in DAT.glob('*.csv'):z.write(f,'Data/'+f.name)
    assert z.testzip() is None
print('Created XML starter with 5 worksheets, 1 dashboard and 2 packaged CSV sources.')
