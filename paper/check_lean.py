"""Compile both sources in isolation and audit the end-to-end theorem."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


PAPER = Path(__file__).resolve().parent
VERSION = '4.37.1'


def main():
    elan = shutil.which('elan') or Path.home()/'.elan'/'bin'/('elan.exe' if os.name == 'nt' else 'elan')
    lean = ([str(elan), 'run', f'leanprover/lean4:v{VERSION}', 'lean']
            if Path(elan).is_file() else ['lean'])
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args):
            output = subprocess.check_output(
                [*lean, *args], cwd=tmp, env=dict(os.environ, LEAN_PATH=tmp),
                encoding='utf8')
            print(output, end='')
            return output

        if f'version {VERSION},' not in run('--version'):
            raise SystemExit(f'Lean {VERSION} required')
        for module in ('Switch', 'Theorem3'):
            name = module + '.lean'
            shutil.copyfile(PAPER/name, Path(tmp)/name)
            run('-DwarningAsError=true', '-o', module+'.olean', name)
        # Reload the compiled module in a separate process.
        (Path(tmp)/'Audit.lean').write_text(
            'import Theorem3\n#check Switch.T3.theorem3\n#print axioms Switch.T3.theorem3\n',
            encoding='utf8')
        report = run('Audit.lean')
        expected = "'Switch.T3.theorem3' depends on axioms: [propext, Classical.choice, Quot.sound]"
        if expected not in report.splitlines():
            raise SystemExit('Unexpected axiom dependencies')
    print('THEOREM 3 LEAN PASS')


if __name__ == '__main__':
    main()
