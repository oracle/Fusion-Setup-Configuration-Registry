"""BSTC existing-account evidence validation, without external operations.

This consumes normalized evidence acquired by the owning authenticated workflow.
It does not authenticate observations, authorize imports or create accounts.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re

class AccountCheckError(ValueError):
    """A bounded failure; raw server data is never included in diagnostics."""


def _text(value: object) -> str:
    if (not isinstance(value, str) or value != value.strip()
            or any(ord(char) < 32 or ord(char) == 127 for char in value)):
        raise AccountCheckError("Expected an exact scalar without control characters.")
    return value


def _id(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,37}", value):
        raise AccountCheckError("A positive existing identifier is required.")
    return value


def _vector(values: object) -> tuple[str, ...]:
    if not isinstance(values, tuple) or len(values) != 30:
        raise AccountCheckError("A complete thirty-position physical vector is required.")
    for value in values:
        _text(value)
    if not any(values):
        raise AccountCheckError("The physical vector cannot be empty.")
    return values


def parse_segments(value: str) -> tuple[str, ...]:
    """Read the newline CSV representation, preserving zeros and empty slots."""
    if not isinstance(value, str) or "\r" in value:
        raise AccountCheckError("Expected the canonical LF-delimited representation.")
    # A final LF terminates the last slot; it does not introduce another slot.
    slots = (value[:-1] if value.endswith("\n") else value).split("\n")
    if not 1 <= len(slots) <= 30:
        raise AccountCheckError("Expected one through thirty segment slots.")
    return _vector(tuple(slots + [""] * (30 - len(slots))))


@dataclass(frozen=True)
class Context:
    environment: str
    principal: str
    ledger_name: str
    ledger_id: str
    coa_id: str
    baseline_sha256: str
    # Each entry is the qualified source field for that physical slot. Blank
    # entries designate unused slots, never compressed segment numbering.
    physical_fields: tuple[str, ...]
    as_of: date

    def validate(self) -> None:
        for value in (self.environment, self.principal, self.ledger_name):
            if not _text(value):
                raise AccountCheckError("Environment, principal and ledger are required.")
        _id(self.ledger_id)
        _id(self.coa_id)
        if (not isinstance(self.baseline_sha256, str)
                or not re.fullmatch(r"[a-f0-9]{64}", self.baseline_sha256)):
            raise AccountCheckError("A baseline SHA-256 is required.")
        if not isinstance(self.physical_fields, tuple) or len(self.physical_fields) != 30:
            raise AccountCheckError("The qualified physical mapping must contain thirty slots.")
        names = [_text(value) for value in self.physical_fields if value]
        if not names or len(set(names)) != len(names):
            raise AccountCheckError("The physical mapping is missing or ambiguous.")
        if any(not isinstance(value, str) for value in self.physical_fields):
            raise AccountCheckError("Physical mapping entries must be strings.")
        if type(self.as_of) is not date:
            raise AccountCheckError("An explicit business eligibility date is required.")


@dataclass(frozen=True)
class Account:
    ccid: str
    coa_id: str
    segments: tuple[str, ...]
    enabled: bool
    posting_allowed: bool
    summary: bool
    start: date | None = None
    end: date | None = None


@dataclass(frozen=True)
class Page:
    offset: int
    limit: int
    has_more: bool
    accounts: tuple[Account, ...]


@dataclass(frozen=True)
class Snapshot:
    context: Context
    pages: tuple[Page, ...]


def existing_account(context: Context, segments: tuple[str, ...], snapshot: Snapshot) -> Account:
    """Require a complete, unique, eligible match in a context-bound snapshot."""
    context.validate()
    _vector(segments)
    if context != snapshot.context:
        raise AccountCheckError("Lookup evidence does not match the requested context.")
    if any(value and not field for value, field in zip(segments, context.physical_fields)):
        raise AccountCheckError("A populated physical slot has no qualified mapping.")
    if not isinstance(snapshot.pages, tuple) or not snapshot.pages:
        raise AccountCheckError("A complete lookup snapshot is required.")
    offset, seen, matches = 0, set(), []
    for index, page in enumerate(snapshot.pages):
        if (type(page.offset) is not int or type(page.limit) is not int
                or page.offset != offset or not 1 <= page.limit <= 10000
                or type(page.has_more) is not bool
                or not isinstance(page.accounts, tuple)
                or len(page.accounts) > page.limit):
            raise AccountCheckError("Invalid lookup pagination.")
        if page.has_more != (index < len(snapshot.pages) - 1):
            raise AccountCheckError("Lookup pages are incomplete or continue past the terminal page.")
        if page.has_more and not page.accounts:
            raise AccountCheckError("An empty continuation page cannot prove completeness.")
        for account in page.accounts:
            _id(account.ccid)
            _id(account.coa_id)
            _vector(account.segments)
            if account.coa_id != context.coa_id or account.ccid in seen:
                raise AccountCheckError("Lookup scope or account identity is inconsistent.")
            seen.add(account.ccid)
            if account.segments == segments:
                matches.append(account)
        # A server may return fewer rows than requested while hasMore is true.
        # Advancing by the limit can skip a duplicate match in the unseen gap.
        offset += len(page.accounts)
    if len(matches) != 1:
        raise AccountCheckError("Exactly one visible complete account match is required.")
    account = matches[0]
    if (account.enabled is not True or account.posting_allowed is not True
            or account.summary is not False):
        raise AccountCheckError("The existing account is not eligible for posting.")
    if any(value is not None and type(value) is not date for value in (account.start, account.end)):
        raise AccountCheckError("Account eligibility dates are malformed.")
    if ((account.start and account.end and account.start > account.end)
            or (account.start and context.as_of < account.start)
            or (account.end and context.as_of > account.end)):
        raise AccountCheckError("The existing account is outside its eligibility dates.")
    return account
