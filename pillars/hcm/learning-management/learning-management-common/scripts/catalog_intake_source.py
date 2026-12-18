"""Materialize a reviewed CAP/Community row for the public loader session.

The caller must obtain fields from the task's business resolver. This module
does not decide identity, privileges, metadata, or approval. Core captures and
validates the file; the task adapter independently checks its captured rows.
"""
from __future__ import annotations

import os
from pathlib import Path
import tempfile

import catalog_import

SECTIONS = {
    'manage-catalog-administration-profiles': {'learningCatalogProfiles', 'contributorCriteria'},
    'manage-official-communities': {'learningCommunities', 'communityLearningCatalogItems', 'membershipCriteria', 'personAttachment', 'userAccess'},
    'manage-topics': {'learningCommunities', 'communityLearningCatalogItems', 'membershipCriteria', 'personAttachment', 'userAccess'},
    'manage-categories': {'learningCommunities', 'communityLearningCatalogItems', 'membershipCriteria', 'personAttachment', 'userAccess'},
}


def source_text(task_slug: str, sections: list[dict]) -> str:
    """Serialize resolved sections without silently rewriting any values."""
    if task_slug not in SECTIONS:
        raise ValueError('Select an exact CAP or Community task.')
    normalized = catalog_import.canonical(sections)
    if len(normalized) > 12 or sum(len(rows) for _, _, rows in normalized) > 100:
        raise ValueError('Split this request into smaller reviewed loads.')
    lines = []
    for discriminator, headers, rows in normalized:
        if discriminator not in SECTIONS[task_slug] or 'RestAction' not in headers:
            raise ValueError('Unsupported component or missing RestAction.')
        if any(not value or any(c in value for c in '|\r\n') for value in (discriminator, *headers)):
            raise ValueError('Invalid loader header.')
        lines.append('METADATA|' + '|'.join((discriminator, *headers)))
        for row in rows:
            if any(any(c in value for c in '|\r\n') or '\x00' in value for value in row):
                raise ValueError('Loader values cannot contain pipe or line breaks.')
            action = row[headers.index('RestAction')]
            if action not in {'POST', 'PATCH', 'DELETE'}:
                raise ValueError('Exact RestAction is required for every row.')
            directive = 'DELETE' if action == 'DELETE' else 'MERGE'
            lines.append(directive + '|' + '|'.join((discriminator, *row)))
    return '\n'.join(lines) + '\n'


def stage(task_slug: str, sections: list[dict], *, directory: str | Path | None = None) -> Path:
    """Stage a private source until core snapshots it; caller then unlinks it.

    The source is never an approval artifact or a project record. Its contents
    must still pass current metadata, task rules and independent intent checks.
    """
    content = source_text(task_slug, sections)
    name = 'learningCatalogProfiles.dat' if task_slug == 'manage-catalog-administration-profiles' else 'learningCommunities.dat'
    base = Path(directory) if directory is not None else Path(tempfile.gettempdir())
    if not base.is_dir() or base.is_symlink():
        raise ValueError('Select a private existing staging directory.')
    root = Path(tempfile.mkdtemp(prefix='fscr-catalog-', dir=base))
    os.chmod(root, 0o700)
    target = root / name
    try:
        with target.open('x', encoding='utf-8') as stream:
            os.chmod(target, 0o600)
            stream.write(content)
        return target
    except BaseException:
        target.unlink(missing_ok=True)
        root.rmdir()
        raise


def discard(path: str | Path) -> None:
    """Remove the staged source after core confirms it captured source bytes."""
    item = Path(path)
    if item.name not in {'learningCatalogProfiles.dat', 'learningCommunities.dat'} or not item.parent.name.startswith('fscr-catalog-'):
        raise ValueError('Only this adapter\'s staged source can be discarded.')
    if item.parent.is_symlink() or item.is_symlink() or item.parent.stat().st_mode & 0o777 != 0o700:
        raise ValueError('Staging directory changed; do not delete it automatically.')
    item.unlink(missing_ok=True)
    item.parent.rmdir()
