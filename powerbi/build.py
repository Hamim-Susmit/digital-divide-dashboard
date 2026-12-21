"""Build a portable Power BI project with public CSV queries and four report views."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

root = Path(__file__).resolve().parent
base = 'https://developer.microsoft.com/json-schemas/fabric/'
raw = 'https://raw.githubusercontent.com/Hamim-Susmit/digital-divide-dashboard/main/site/atlas/data/'
files = {}
report = 'Broadband.Report/'
model = 'Broadband.SemanticModel/'
definition = report+'definition/'


def add(path, schema, **obj):
    if schema:
        obj = {'$schema':base+schema+'/schema.json',**obj}
    files[path] = obj


add('Broadband.pbip','pbip/pbipProperties/1.0.0',version='1.0',
    artifacts=[{'report':{'path':'Broadband.Report'}}],settings={'enableAutoRecovery':True})
add(report+'definition.pbir','item/report/definitionProperties/2.0.0',version='4.0',
    datasetReference={'byPath':{'path':'../Broadband.SemanticModel'}})
add(model+'definition.pbism','item/semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
add(definition+'version.json','item/report/definition/versionMetadata/1.0.0',version='2.0.0')
add(definition+'report.json','item/report/definition/report/2.0.0',themeCollection={})


def table(name, file, text, numeric, measures):
    cols = [dict(name=k,dataType='string' if k in text else 'double',sourceColumn=k,
                 summarizeBy='none') for k in text+numeric]
    types = ', '.join('{"%s", %s}'%(k,'type text' if k in text else 'type number') for k in text+numeric)
    query = ['let', '    Source = Csv.Document(Web.Contents("'+raw+file+'"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
             '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
             '    Typed = Table.TransformColumnTypes(Headers, {'+types+'}, "en-US"),',
             '    Keep = Table.SelectColumns(Typed, {'+', '.join('"'+k+'"' for k in text+numeric)+'})',
             'in','    Keep']
    return dict(name=name,columns=cols,measures=[dict(name=k,expression=e,formatString=fmt) for k,e,fmt in measures],
                partitions=[dict(name=name,mode='import',source={'type':'m','expression':query})])


county = table('County','counties.csv',['fips','state','county','group','cluster','reliable_screen'],
               ['income','poverty','college','rural_share','priority','equity','reach','low_base','low_bb'],
               [('Counties','DISTINCTCOUNT(County[fips])','#,0'),
                ('Under 20K adoption','DIVIDE(SUM(County[low_bb]),SUM(County[low_base]))','0.00%'),
                ('Balanced score','SELECTEDVALUE(County[priority])','0.0')])
# Use the latest period in each filter context. Never sum overlapping estimates.
def latest(field):
    return 'VAR PeriodEnd = MAX(Survey[year]) RETURN CALCULATE(SUM(Survey['+field+']),Survey[year] = PeriodEnd)'


survey = table('Survey','panel.csv',['fips','year'],['households','subscribers','gap','moe','cell_only','no_internet'],
               [('Households',latest('households'),'#,0'),('Subscribers',latest('subscribers'),'#,0'),
                ('Without broadband',latest('gap'),'#,0'),('Adoption','DIVIDE([Subscribers],[Households])','0.00%'),
                ('Cell only',latest('cell_only'),'#,0'),('No internet',latest('no_internet'),'#,0')])
add(model+'model.bim',None,name='Broadband',compatibilityLevel=1567,
    model={'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':[county,survey],
           'relationships':[dict(name='77e23091-e1ff-481c-bdf4-2315bd24ca19',fromTable='Survey',fromColumn='fips',
                                 toTable='County',toColumn='fips',crossFilteringBehavior='oneDirection')]})
ids=[]
measures={m['name']:t['name'] for t in (county,survey) for m in t['measures']}


def field(k):
    entity=measures.get(k,'Survey' if k=='year' else 'County')
    kind='Measure' if k in measures else 'Column'
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':entity}},'Property':k}},
            'queryRef':entity+'.'+k,'nativeQueryRef':k}


def page(title, views):
    pid=f'{len(ids)+1:020x}'
    ids.append(pid)
    prefix=definition+'pages/'+pid+'/'
    add(prefix+'page.json','item/report/definition/page/2.0.0',name=pid,displayName=title,
        displayOption='FitToPage',width=1280,height=720)
    for i,(kind,x,y,w,h,roles) in enumerate(views):
        vid=f'{len(ids)*100+i:020x}'
        state={k:{'projections':[field(c) for c in cols]} for k,cols in roles.items()}
        add(prefix+'visuals/'+vid+'/visual.json','item/report/definition/visualContainer/2.1.0',
            name=vid,position=dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i),
            visual={'visualType':kind,'query':{'queryState':state}})


def slicer(key,x):
    return ('slicer',x,12,292,126,{'Values':[key]})


def grid(columns,y=160):
    return ('tableEx',16,y,1248,704-y,{'Values':columns})


page('Subscription trends',[
    slicer('state',16),slicer('group',330),slicer('county',646),slicer('year',960),
    ('clusteredColumnChart',16,155,570,530,{'Category':['year'],'Y':['Adoption']}),
    ('tableEx',610,155,650,530,{'Values':['year','Households','Subscribers','Without broadband','Adoption']})])
page('Rural and urban counties',[slicer('state',16),slicer('group',330),
    grid(['state','group','Counties','Households','Adoption','Under 20K adoption','Without broadband'])])
page('Outreach screening',[slicer('state',16),slicer('reliable_screen',330),slicer('cluster',646),slicer('group',960),
    grid(['state','county','fips','cluster','Balanced score','Without broadband','Adoption'])])
page('Device and access indicators',[slicer('state',16),slicer('group',330),slicer('year',646),
    grid(['state','county','fips','Households','Cell only','No internet','Without broadband'])])
add(definition+'pages/pages.json','item/report/definition/pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
with ZipFile(root/'Broadband.zip','w') as z:
    for path,obj in files.items():
        z.writestr(ZipInfo(path),json.dumps(obj,indent=2),compress_type=ZIP_DEFLATED)
