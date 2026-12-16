"""Run from the project root with Python 3.11+."""
from pathlib import Path
import subprocess
import sys
import shutil
import os

os.chdir(Path(__file__).resolve().parent)
python=sys.executable
lab='task_04_network_ids/lab.py'
def call(*args):
    return subprocess.call([python,*args])

def serve(folder,port):
    return call('-m','http.server',port,'--bind','127.0.0.1','--directory',folder)

def main(action):
    if action in ('task3','task3-test','task3-demo','task3-evidence'):
        task='task_03_secure_coding_review'
        if action=='task3-test':
            return subprocess.call([python,'-m','unittest','discover','-v','-s','tests'],cwd=task)
        if action=='task3-evidence':
            return call(task+'/evidence.py')
        return call(task+'/app.py', *(['demo'] if action=='task3-demo' else sys.argv[2:]))
    if action.startswith('task1-'):
        folder='task_01_network_sniffer'
        job=action[6:]
        if job=='isolated':
            return call(folder+'/isolated.py')
        if job=='test':
            return subprocess.call([python,'-m','unittest','discover','-v','-s','tests'],cwd=folder)
        if job in ('ui','evidence'):
            return call(folder+'/capture.py', job)
        if job=='setup':
            return call('-c','import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)')
        return call(folder+'/app.py', job, *sys.argv[2:])
    if action=='setup':
        if sys.prefix==sys.base_prefix:
            sys.exit('Activate a virtual environment first')
        return call('-m','pip','install','-r','requirements.txt')
    if action=='lesson':
        return serve('task_02_phishing_awareness','8000')
    if action=='monitor':
        return serve('build/live/web','8002')
    if action=='engine':
        return call(lab,'engine')
    if action=='test':
        return call('-m','unittest','-v','test_lab')
    if action in ('report','links'):
        return call('publish.py',action)
    if action in ('demo','evidence','verify','release'):
        if call(lab,'demo'):
            return 1
        if action=='demo':
            return serve('build/demo/web','8001')
        if action=='evidence':
            return call('browser.py','--capture')
        results={'loans':main('task3-test'),'packets':main('task1-test'),'packet-ui':main('task1-ui'),
                 'unit':main('test'),'browser':call('browser.py'),'links':main('links'),
                 'engine':main('engine') if shutil.which('suricata') else 2,'live':2}
        for name,code in results.items():
            print(name,'SKIP' if code==2 and name in ('live','engine') else 'FAIL' if code else 'PASS')
        print('This command excludes live capture. See docs/test-results.md for the separate Kali run.')
        return 1 if any(results[k] for k in ('loans','packets','packet-ui','unit','browser','links')) or (shutil.which('suricata') and results['engine']) else 2
    sys.exit('Choose setup, lesson, demo, monitor, test, evidence, engine, report, links or verify')

if __name__=='__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv)>1 else 'help'))
