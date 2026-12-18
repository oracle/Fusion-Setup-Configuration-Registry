"""Select unchanged Core providers in Learning's private import namespace.

Run Book and Data Loader contain same-named rule modules. Bind the Data Loader
imports by exact source path for Learning; do not replace public modules or
relax task, Run Book, preview or approval validation. Private loader/workbook
imports select Learning's parser transport while keeping Core parsing rules.
"""
import builtins
import importlib.util
from pathlib import Path
import sys
import threading

REPO = Path(__file__).resolve().parents[5]
VALIDATOR = REPO / 'core/data-loader/task-validator/scripts'
_PROVIDERS = {
    'task_context': VALIDATOR / 'task_context.py',
    'task_rule_execution': VALIDATOR / 'task_rule_execution.py',
    'task_hook': REPO / 'core/data-loader/task-hook/scripts/task_hook.py',
    'session': REPO / 'core/data-loader/scripts/load_session.py',
    'loader': REPO / 'core/data-loader/scripts/upload_and_initiate.py',
    'workbook': REPO / 'core/data-loader/scripts/xlsx_sample_workbook.py',
    'orchestrator': REPO / 'core/data-loader/scripts/orchestration_session.py',
}
_LOCK = threading.RLock()


def _load(provider):
    path = _PROVIDERS[provider]
    name = '_learning_core_' + provider
    with _LOCK:
        current = sys.modules.get(name)
        if current is not None:
            if Path(current.__file__).resolve() != path.resolve():
                raise ImportError('Learning Core provider has an unexpected origin')
            return current
        # Imports are selected in this provider's own builtins. Existing Core
        # and Run Book modules and their globals remain unchanged.
        def provider_import(name, globals=None, locals=None, fromlist=(), level=0):
            if level == 0 and name in ('task_context', 'task_rule_execution'):
                return _load(name)
            if level == 0 and provider in ('session', 'loader', 'workbook', 'orchestrator'):
                if name == 'data_loader_metadata':
                    import learning_metadata
                    return learning_metadata
                if name == 'processing_limits':
                    import learning_processing
                    return learning_processing
                if name == 'upload_and_initiate':
                    return _load('loader')
                if name == 'xlsx_sample_workbook':
                    return _load('workbook')
                if name == 'load_session':
                    return _load('session')
                if name == 'orchestration_session':
                    return _load('orchestrator')
            return builtins.__import__(name, globals, locals, fromlist, level)
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        module.__dict__['__builtins__'] = {**vars(builtins), '__import__': provider_import}
        sys.modules[name] = module
        try:
            if str(path.parent) not in sys.path:
                sys.path.insert(0, str(path.parent))
            spec.loader.exec_module(module)
            if provider == 'session':
                # The private Core factory selects our exact Core hook provider.
                # The public load_session factory and its globals are untouched.
                module.task_hook_module = task_hook_module
        except BaseException:
            sys.modules.pop(name, None)
            raise
        return module


def task_rules():
    return _load('task_rule_execution')


def task_hook_module():
    return _load('task_hook')


def session_module():
    return _load('session')


def workbook_module():
    return _load('workbook')


def loader_module():
    return _load('loader')


def provider_for(path):
    """Resolve only the supported Core parsing/session providers for Learning."""
    selected = {'core/data-loader/scripts/load_session.py': 'session',
                'core/data-loader/scripts/upload_and_initiate.py': 'loader',
                'core/data-loader/scripts/xlsx_sample_workbook.py': 'workbook'}
    return _load(selected[path]) if path in selected else None
