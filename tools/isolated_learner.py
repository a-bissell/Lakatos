"""Bootstrap for an allowlisted, disposable installation under -I -S -B.

Preload the standard library dependencies before closing file access. This
protects against accidental dependencies in reviewed code, not hostile Python.
"""
import dataclasses
import collections
import fractions
import itertools
import json
import os
import sys
import typing


def main():
    if not (sys.flags.no_user_site and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('isolation flags required')
    root = os.getcwd()
    if not sys.flags.isolated:
        # Explicit hash replay. The launcher supplies only the interpreter
        # seed and Windows system directory. Hide the seed from learner code.
        if (not os.environ.pop('PYTHONHASHSEED', '').isdigit() or sys.path[0] != root
                or set(os.environ) - {'SYSTEMROOT', 'LC_CTYPE'}):
            raise RuntimeError('invalid hash replay environment')
        print(hash('lakatos.discovery'), file=sys.stderr)
        sys.path.pop(0)
    sys.path.insert(0, root)
    sources = {os.path.join(root, 'lakatos', name)
               for name in ('__init__.py', 'fitter.py', 'selection.py')}
    sources.update(os.path.join(root, 'lakatos', 'discovery', name + '.py')
                   for name in ('__init__', 'language', 'grammar', 'search', 'normal',
                                'fingerprints', 'macros'))
    inquiry = sys.argv[1:2] == ['--inquiry']
    represent = sys.argv[1:2] == ['--represent']
    if represent:
        sources = {os.path.join(root, 'lakatos', '__init__.py')}
        sources.update(os.path.join(root, 'lakatos', 'discovery', name + '.py')
                       for name in ('__init__', 'representations', 'coordinate_model',
                                    'representation_search'))
    elif inquiry:
        import random  # preload dependencies before the audit hook
        sources.update(os.path.join(root, 'lakatos', name + '.py')
                       for name in ('protocols', 'refuter', 'repair'))
        sources.update(os.path.join(root, 'lakatos', 'discovery', name + '.py')
                       for name in ('measurements', 'agenda', 'inquiry'))
    loading = True

    def audit(event, args):
        if event == 'open':
            if loading and args[0] in sources and args[1] == 'r':
                return
            raise PermissionError('learner file access denied')
        if event in ('os.listdir', 'os.scandir') and loading and args[0] in (
                root, os.path.join(root, 'lakatos'), os.path.join(root, 'lakatos', 'discovery')):
            return
        if event.startswith(('socket.', 'subprocess.', 'ctypes.', 'os.')):
            raise PermissionError('learner system access denied')
        if event == 'import' and (not loading or not args[0].startswith('lakatos')):
            raise ImportError('learner dependency denied: ' + args[0])

    sys.addaudithook(audit)
    if represent:
        from lakatos.discovery.representation_search import REGISTRY as inventory, main as learn
    elif inquiry:
        from lakatos.discovery.inquiry import REGISTRY as inventory, main as learn
    else:
        from lakatos.discovery.search import PRIMITIVES as inventory, main as learn
    loading = False
    if sys.argv[2 if (inquiry or represent) else 1:] == ['--inventory']:
        print(json.dumps(inventory, sort_keys=True))
        return
    print(json.dumps(dict(event='isolation', modules=sorted(
        name for name in sys.modules if name.startswith('lakatos')))))
    learn()


if __name__ == '__main__':
    main()
