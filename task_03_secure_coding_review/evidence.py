"""Generate transcripts from successful subprocess runs in a disposable profile."""
from pathlib import Path
import os
import platform
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / 'evidence' / 'task_03'


def run(args, env, expected=0):
    proc = subprocess.run([sys.executable, '-B', *args], cwd=ROOT, env=env,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode != expected:
        raise RuntimeError(proc.stdout)
    return proc.stdout


def main():
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, USERPROFILE=home, HOME=home)
        run(['-c', 'from pathlib import Path; import sys; sys.exit(Path.home()!=Path(sys.argv[1]))',home],env)
        commands = [('list',1), ('init',0), ('list',0), ('checkout EQ-001 LAB-01',0),
                    ('checkout EQ-001 LAB-02',2), ('list',0), ('availability',0), ('return EQ-001',0),
                    ('return EQ-001',2), ('list',0)]
        transcript = ['Loan Desk | Synthetic inventory | Temporary profile']
        for command, code in commands:
            output = run(['app.py',*command.split()],env,code)
            transcript.extend(['', '$ python app.py '+command, output.rstrip(), f'Exit {code}'])
        suite = run(['-m','unittest','discover','-v','-s','tests'],env)
        version = f'{platform.system()} | Python {platform.python_version()} | SQLite {sqlite3.sqlite_version}'
        if home in suite or home in str(transcript):
            raise RuntimeError('Unexpected profile path in transcript')
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'01-workflow.txt').write_text('\n'.join(transcript)+'\n',encoding='utf8',newline='\n')
    (OUT/'02-tests.txt').write_text(version+'\n'+suite,encoding='utf8',newline='\n')
    print(version)
    print(suite.splitlines()[-3:])
    print('Recorded',len(commands),'CLI outcomes')


if __name__ == '__main__':
    main()
