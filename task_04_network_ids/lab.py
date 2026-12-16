import json
from pathlib import Path
import shutil
import subprocess
import sys
import threading
from fixtures import generate, cases
from reader import Reader

here = Path(__file__).resolve().parent
base = here.parent/'build'


def demo():
    folder = base/'demo'
    reader = Reader(folder,'Synthetic demo • sample JSON')
    shutil.copy(here/'dashboard.html',folder/'web/index.html')
    result = reader.poll(generate(base/'fixtures'))
    reader.db.close()
    return result


def engine(interface=None):
    exe = shutil.which('suricata')
    if not exe:
        print('SKIP: Suricata unavailable')
        return 2
    folder = base/('live' if interface else 'engine')
    folder.mkdir(parents=True,exist_ok=True)
    cmd = [exe,'-c',str(here/'lab.yaml'),'-S',str(here/'lab.rules'),'-l',str(folder)]
    subprocess.run([exe,'-V'],check=True)
    subprocess.run(cmd+['-T'],check=True,cwd=folder)
    if interface:
        return subprocess.call(cmd+['-i',interface],cwd=folder)
    generate(base/'fixtures')
    for name,(_,_,expected) in cases.items():
        output = folder/name
        output.mkdir(exist_ok=True)
        eve = output/'eve.json'
        eve.write_text('')
        subprocess.run(cmd[:-1]+[str(output),'-r',str(base/'fixtures'/(name+'.pcap'))],check=True,cwd=output)
        events = [json.loads(line) for line in eve.read_text().splitlines()]
        actual = [e['alert']['signature_id'] for e in events if e['event_type']=='alert']
        print(name,'expected',expected,'observed',actual)
        if actual != expected:
            return 1
    return 0


if __name__=='__main__':
    args=sys.argv[1:]
    if args==['engine']:
        sys.exit(engine())
    elif len(args)==3 and args[:2]==['live','--authorized-isolated'] and args[2] not in ('','any','all'):
        sys.exit(engine(args[2]))
    elif args==['follow']:
        reader=Reader(base/'live','Authorized lab • EVE reader')
        shutil.copy(here/'dashboard.html',base/'live/web/index.html')
        try:
            reader.follow(base/'live/eve.json',threading.Event())
        except KeyboardInterrupt:
            pass
    elif args==['demo']:
        print(json.dumps(demo(),indent=2))
    else:
        sys.exit('Use demo, engine, follow or live --authorized-isolated INTERFACE')
