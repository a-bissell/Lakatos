"""Compile the paper proofs in isolation and audit their axiom dependencies."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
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
        for module in ('Switch', 'Theorem3', 'Theorem1', 'Theorem2'):
            name = module + '.lean'
            shutil.copyfile(PAPER/name, Path(tmp)/name)
            run('-DwarningAsError=true', '-o', module+'.olean', name)
        # Reload the compiled module in a separate process.
        names = ('Switch.T3.theorem3', 'Switch.T1.unrestricted', 'Switch.T1.theorem1',
                 'Switch.T1.regularMaxima', 'Switch.T1.maxCut',
                 'Switch.T2.excess', 'Switch.T2.sharp', 'Switch.T2.theorem2')
        (Path(tmp)/'Audit.lean').write_text('import Theorem2\n' + ''.join(
            f'#check {name}\n#print axioms {name}\n' for name in names), encoding='utf8')
        report = run('Audit.lean')
        for name in names:
            expected = f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
            if expected not in report.splitlines():
                raise SystemExit(f'Unexpected axiom dependencies for {name}')
    print('THEOREM 3 LEAN PASS')
    print('THEOREM 1 LEAN PASS')
    print('THEOREM 2 LEAN PASS')


if __name__ == '__main__':
    # Redirected Windows consoles may lack Lean's mathematical symbols.
    sys.stdout.reconfigure(errors='backslashreplace')
    main()
