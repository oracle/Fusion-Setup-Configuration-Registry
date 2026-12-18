"""Bind the unchanged Learning writer privately for instructor workbooks.

pywin32 exposes INHERITED_ACE in win32security on some Windows installations.
Resolve it there only for this private storage provider; retain every existing
SID, owner, DACL, reparse-point and atomic-publication check.
"""
import builtins
import importlib.util
from pathlib import Path
import sys

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / 'core').is_dir())
COMMON = ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'


class _WindowsConstants:
    def __init__(self, constants, security):
        self.constants, self.security = constants, security

    def __getattr__(self, name):
        if name == 'INHERITED_ACE' and not hasattr(self.constants, name):
            return self.security.INHERITED_ACE
        return getattr(self.constants, name)


def _provider(filename, importer):
    name = '_instructor_' + Path(filename).stem
    path = COMMON / filename
    if name in sys.modules:
        module = sys.modules[name]
        if Path(module.__file__).resolve() != path.resolve():
            raise ImportError('Instructor workbook provider has an unexpected origin')
        return module
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    module.__dict__['__builtins__'] = {**vars(builtins), '__import__': importer}
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def _storage_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level == 0 and name == 'win32con':
        import win32con
        import win32security
        return _WindowsConstants(win32con, win32security)
    return builtins.__import__(name, globals, locals, fromlist, level)


def _workbook_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level == 0 and name == 'learning_workbook_storage':
        return _provider('learning_workbook_storage.py', _storage_import)
    return builtins.__import__(name, globals, locals, fromlist, level)


def workbook_provider():
    return _provider('learning_workbook.py', _workbook_import)
