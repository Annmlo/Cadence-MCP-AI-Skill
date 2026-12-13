"""Read Cadence sample or supplied designs on disposable copies; generate offline HTML."""
import argparse, collections, json, os, re, shutil, subprocess, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

def run(root, folder, program, *args):
    env = os.environ.copy()
    env.update(CDSROOT=str(root), PATH=os.pathsep.join([str(root/'tools/bin'),str(root/'bin'),env['PATH']]))
    p = subprocess.run([root/'tools/bin'/program,*args],cwd=folder,env=env,
                       stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
    if p.returncode:
        raise RuntimeError(program+' failed. Check the installation, license and file format.')

def decode(data):
    for enc in ('utf-8-sig','gb18030','cp1252'):
        try: return data.decode(enc)
        except UnicodeDecodeError: pass
    raise ValueError('Unknown output encoding')

def table(path, fields):
    lines=decode(path.read_bytes()).splitlines()
    if not lines or not lines[0].startswith('A!'): raise ValueError('Invalid Extracta output')
    for line in lines:
        if line.startswith('S!'):
            row=line.split('!')[1:-1]
            if len(row)!=fields: raise ValueError('Unexpected field count')
            yield row

def read_board(root,tmp,src,out):
    shutil.copyfile(src,tmp/'board.brd')
    (tmp/'views.txt').write_text('GEOMETRY\nCLASS="ETCH"\nNET_NAME\nCLASS\nSUBCLASS\nGRAPHIC_DATA_NAME\n'+
        ''.join('GRAPHIC_DATA_%d\n'%i for i in range(1,10))+
        'END\nCOMPOSITE_PAD\nNET_NAME\nCLASS\nREFDES\nPIN_NUMBER\nPIN_X\nPIN_Y\nVIA_X\nVIA_Y\nPAD_STACK_NAME\nSTART_LAYER_NAME\nEND_LAYER_NAME\nEND\n',encoding='ascii')
    run(root,tmp,'extracta.exe','-w','board.brd','views.txt','routes.txt','pads.txt')
    routes=tmp/'routes.txt'
    if not routes.exists(): raise ValueError('Extracta did not produce a report')
    out['unit']=next(l.split('!')[8] for l in decode(routes.read_bytes()).splitlines() if l.startswith('J!'))
    for net,cl,layer,kind,*g in table(routes,13):
        if not net or cl!='ETCH': continue
        if kind!='LINE' or float(g[4])<=0:
            out['omitted']+=1
            continue
        out['lines'].append([net,layer,*map(float,g[:5])])
    for net,kind,ref,num,x,y,vx,vy,pad,start,end in table(tmp/'pads.txt',11):
        if not net: continue
        if kind=='PIN' and x and y: out['pins'].append([net,ref+'.'+num,float(x),float(y),start,end])
        if kind=='VIA CLASS' and vx and vy: out['vias'].append([net,pad,float(vx),float(vy),start,end])

def read_schematic(root,tmp,src,out):
    shutil.copyfile(src,tmp/'source.dsn')
    script=root/'share/cdssetup/canvas/resources/orcad_import/genFlatNetNames.tcl'
    args=[(tmp/f).as_posix() for f in ('sheet.txt','flat.txt','source.dsn','design.xml','design.xsd','export.log')]
    run(root,tmp,'tclsh.exe',script,*args)
    flat=collections.defaultdict(set)
    for item in decode((tmp/'flat.txt').read_bytes()).split('#EOR#'):
        row=dict(re.findall(r'\[(\w+)\]\r?\n([^\r\n]*)',item))
        for t in ('WireId','PortInstId'):
            if row.get(t) and row.get('FlatNetName'):
                flat[t,row[t]].add(row['FlatNetName'])
    xml=ET.parse(tmp/'design.xml')
    for i,page in enumerate(xml.iter('Page'),1):
        name=str(i)+' · '+page.find('Defn').get('name','')
        out['pages'].append(name)
        for wire in page.findall('.//WireScalar/Defn'):
            for net in sorted(flat['WireId',wire.get('dbId')]):
                out['wires'].append([net,name,*[int(wire.get(k)) for k in ('startX','startY','endX','endY')]])
        for part in page.iter('PartInst'):
            ref=part.find('Reference/Defn')
            if ref is None: continue
            for pin in part.findall('.//PortInstScalar/Defn'):
                for net in sorted(flat['PortInstId',pin.get('dbId')]):
                    out['ports'].append([net,name,ref.get('name','?')+'.'+pin.get('name','?')])
    used={(kind,node.get('dbId')) for kind,tag in [('WireId','WireScalar'),('PortInstId','PortInstScalar')] for node in xml.findall('.//'+tag+'/Defn')}
    out['ambiguous']=sum(len(flat[key])>1 for key in used)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=os.environ.get('CDSROOT'))
    parser.add_argument('--brd',type=Path)
    parser.add_argument('--dsn',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    a=parser.parse_args()
    if not a.root or not (a.brd or a.dsn) or a.out.suffix.lower()!='.html': parser.error('Supply --root, --brd and/or --dsn and --out new.html')
    if a.out.exists(): parser.error('Choose a new output filename')
    data=dict(lines=[],pins=[],vias=[],wires=[],ports=[],pages=[],unit='',omitted=0,ambiguous=0)
    with tempfile.TemporaryDirectory(prefix='cad_read_') as folder:
        if a.brd: read_board(a.root.resolve(),Path(folder),a.brd,data)
        if a.dsn: read_schematic(a.root.resolve(),Path(folder),a.dsn,data)
    html=Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
    rendered=html.replace('/*DATA*/',json.dumps(data,allow_nan=False).replace('<',r'\u003c'))
    with a.out.open('x',encoding='utf8') as f:
        f.write(rendered)
    print({k:len(v) if isinstance(v,list) else v for k,v in data.items()})

if __name__=='__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, ET.ParseError, subprocess.TimeoutExpired, StopIteration, AttributeError, TypeError, IndexError) as exc:
        raise SystemExit('No complete report. Check prerequisites, input and output paths, format and license. '+type(exc).__name__)
