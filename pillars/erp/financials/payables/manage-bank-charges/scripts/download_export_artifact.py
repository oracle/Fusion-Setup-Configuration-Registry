"""Publish an existing Bank Charges export using Shared's public download CLI.

This boundary only protects files. The agent interprets process/result responses
and the owning Shared workflow controls authentication and download eligibility.
It never initiates an export or import and never retries the child command.
"""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import uuid
import zipfile

from artifact_io import (ArtifactError, absolute, artifact_scope, directory,
                         root, staged_output, validate_output)


class DownloadError(ArtifactError):
    """The delegated download process failed; no output was published."""

    def __init__(self, message, diagnostic):
        super().__init__(message)
        self.diagnostic = diagnostic


def failure_diagnostic(args, *, stdout=b'', stderr=b'', exit_code=None, timed_out=False):
    """Extract bounded, allowlisted facts; never return arbitrary child text."""
    def bounded_text(value):
        if isinstance(value, bytes):
            return value[:32768].decode('utf-8', errors='replace')
        return str(value or '')[:32768]

    text = bounded_text(stderr) + '\n' + bounded_text(stdout)
    statuses = set(re.findall(r'\bHTTP(?:Error)?[ :]+([45][0-9]{2})\b', text, re.I))
    http_status = int(next(iter(statuses))) if len(statuses) == 1 else None
    failure_class, category = 'process_failed', 'shared_download_failure'
    action = 'Inspect the same export process and its ProcessLog through the declared workflow; do not resubmit.'
    if timed_out:
        failure_class, category = 'process_timeout', 'download_timeout'
        action = 'Check the same export process and retained partial artifact before an authorized retry.'
    elif http_status in (401, 403):
        failure_class = 'auth_expired_or_invalid' if http_status == 401 else 'authorization_or_privilege'
        category = 'authentication_or_access_failure'
        action = 'Use the owning authentication workflow to check the selected profile and privileges; do not automatically retry.'
    elif http_status is not None:
        failure_class, category = 'fusion_api_error', 'http_failure'
    elif re.search(r'certificate verify failed|SSLCertVerificationError', text, re.I):
        failure_class, category = 'transport_or_environment', 'tls_verification_failure'
        action = 'Correct trust configuration through the owning workflow; do not disable TLS verification.'
    elif re.search(r'gaierror|name or service not known|nodename nor servname|getaddrinfo failed', text, re.I):
        failure_class, category = 'transport_or_environment', 'dns_failure'
    elif re.search(r'ConnectionRefusedError|connection refused|connection reset|timed out|TimeoutError', text, re.I):
        failure_class, category = 'transport_or_environment', 'connection_failure'
    elif re.search(r'PermissionError|FileNotFoundError|No space left on device', text):
        failure_class, category = 'artifact_persistence', 'local_file_failure'
    status_match = re.search(r'^StatusCode: (COMPLETED_ERRORS|ERROR|FAILED|COMPLETED_WARNINGS|COMPLETED)\s*$', text, re.M)
    return {
        'stage': 'shared_existing_export_download', 'failure_class': failure_class,
        'category': category, 'httpStatus': http_status, 'exitCode': exit_code,
        'processId': args.process_id, 'taskCode': 'ORA_AP_MANAGE_BANK_CHARGES',
        'kind': args.kind, 'reportedStatus': status_match.group(1) if status_match else None,
        'timeoutSeconds': 180 if timed_out else None, 'recommended_action': action,
        'diagnosticTextOmitted': True,
    }


def shared_script():
    relative = Path('shared/setup-export/task-level-export/scripts/get_setup_task_csv_export_result.py')
    # Fixed repository layout; never search a working directory or an unrelated
    # ancestor for executable code.
    parent = Path(__file__).resolve().parents[6]
    current = parent
    for component in relative.parts:
        current = current / component
        if current.is_symlink():
            raise ArtifactError('Linked Shared downloader is not supported.')
    if not current.is_file():
        raise ArtifactError('The public Shared task-export downloader is unavailable.')
    return current


def repository_root():
    return Path(__file__).resolve().parents[6]


def selected_project_id():
    selected = root()
    if (selected.parent != absolute(repository_root() / 'project')
            or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', selected.name)
            or selected.name == '_template'):
        raise ArtifactError('Select an initialized project under this repository\'s project directory.')
    # Shared performs the authoritative initialized-state check before auth.
    return selected.name


@contextmanager
def shared_destination(parent_path):
    """Give Shared a new pathname in a private project directory.

    Both directory identity and the downloaded inode are checked around the
    read. Failures retain the private directory; cleanup uses held handles.
    """
    with directory(parent_path, create=True) as parent:
        name = '.bank-charges-download-' + uuid.uuid4().hex + '.staging'
        os.mkdir(name, mode=0o700, dir_fd=parent)
        descriptor = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                             dir_fd=parent)
        path = parent_path / name
        identity = os.fstat(descriptor)

        def verify():
            current = os.fstat(descriptor)
            if current.st_uid != os.geteuid() or stat.S_IMODE(current.st_mode) != 0o700:
                raise ArtifactError('Shared download staging permissions changed.')
            with directory(path) as visible:
                if not os.path.samestat(identity, os.fstat(visible)):
                    raise ArtifactError('Shared download staging directory changed.')

        try:
            verify()
            yield path / 'download.partial', descriptor, verify
            verify()
            # The caller checked the file through this same directory handle.
            os.unlink('download.partial', dir_fd=descriptor)
            if os.listdir(descriptor):
                raise ArtifactError('Shared download staging contains unexpected files.')
            if not os.path.samestat(identity, os.stat(name, dir_fd=parent, follow_symlinks=False)):
                raise ArtifactError('Shared download staging directory changed.')
            os.rmdir(name, dir_fd=parent)
        finally:
            os.close(descriptor)


def copy_download(descriptor, stream, kind, verify):
    verify()
    fd = os.open('download.partial', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                 dir_fd=descriptor)
    with os.fdopen(fd, 'rb') as source:
        before = os.fstat(source.fileno())
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                or before.st_uid != os.geteuid() or before.st_mode & 0o077):
            raise ArtifactError('Shared download must be a private single-link regular file.')
        if before.st_size == 0:
            raise ArtifactError('Shared returned an empty artifact.')
        if kind != 'log' and not zipfile.is_zipfile(source):
            raise ArtifactError('Shared returned no ZIP; retained partial artifact, not an export.')
        source.seek(0)
        shutil.copyfileobj(source, stream, length=1024 * 1024)
        after = os.fstat(source.fileno())
        named = os.stat('download.partial', dir_fd=descriptor, follow_symlinks=False)
        if (not os.path.samestat(before, named)
                or (before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                != (after.st_size, after.st_mtime_ns, after.st_ctime_ns)):
            raise ArtifactError('Shared download changed during validation.')
        verify()


def download(args):
    if not args.process_id.isdigit() or int(args.process_id) <= 0:
        raise ArtifactError('Supply the existing positive export process ID.')
    project_id = selected_project_id()
    output = validate_output(args.output)
    exports = root() / 'exports' / 'financials' / 'payables' / 'manage-bank-charges'
    if not output.is_relative_to(exports) or output == exports:
        raise ArtifactError('Downloads must be under project exports/financials/payables/manage-bank-charges/.')
    command = [sys.executable, '-B', str(shared_script()),
               '--properties', str(args.properties.absolute()),
               '--project-id', project_id,
               '--task-code', 'ORA_AP_MANAGE_BANK_CHARGES',
               '--process-id', args.process_id, '--wait-seconds', '0', '--no-open-browser']
    if args.kind == 'template':
        command.append('--template-only')
    if args.kind == 'log':
        command.append('--download-log')
    with staged_output(output) as stream:
        with shared_destination(output.parent) as (temporary, descriptor, verify):
            try:
                child = subprocess.run(command + ['--output', str(temporary), '--log-output', str(temporary)],
                                       capture_output=True, timeout=180, check=False)
            except subprocess.TimeoutExpired as exc:
                raise DownloadError('Shared download timed out; private staging retained; no retry.',
                                    failure_diagnostic(args, stdout=exc.stdout, stderr=exc.stderr, timed_out=True)) from None
            acceptable = {0, 4} if args.kind == 'log' else {0}
            if child.returncode not in acceptable:
                raise DownloadError('Shared download failed (exit %s); private staging retained; no retry.' % child.returncode,
                                    failure_diagnostic(args, stdout=getattr(child, 'stdout', b''),
                                                       stderr=getattr(child, 'stderr', b''), exit_code=child.returncode))
            copy_download(descriptor, stream, args.kind, verify)
    return {'status': 'DOWNLOADED_NOT_VERIFIED', 'path': str(output),
            'processId': args.process_id, 'kind': args.kind}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--properties', required=True, type=Path)
    parser.add_argument('--process-id', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--kind', choices=['data', 'template', 'log'], default='data')
    args = parser.parse_args()
    try:
        with artifact_scope(args.project_root):
            print(json.dumps(download(args)))
        return 0
    except (ArtifactError, OSError) as exc:
        diagnostic = exc.diagnostic if isinstance(exc, DownloadError) else None
        failure_class = diagnostic['failure_class'] if diagnostic else 'artifact_persistence'
        print(json.dumps({'status': 'BLOCKED', 'failure_class': failure_class,
                          'processId': args.process_id,
                          'message': str(exc), 'diagnostic': diagnostic}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
