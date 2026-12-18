"""Source-backed offline checks for the bank transaction code task.

No network calls, lookup inference or baseline canonicalization belongs here.
The caller supplies exact raw package rows after generic structural validation.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence


ISO_FIELDS = ("Domain", "Family", "SubFamily")
REQUIRED_FIELDS = ("TrxCode", "TrxType", "Description")

# SRC-LOOKUP-SEEDS; pinned source SHA-256: 2babc8fd0a19271434c1a58a00a7a6b7a953701d0ec5769df261ebd40d61f19f
# These lists restrict this snapshot policy; Oracle lookups remain extensible.
ISO_SEED_CODES = {
    'Domain': frozenset('ACMT CAMT CMDT DERV FORX LDAS PMET PMNT SECU TRAD XTND'.split()),
    'Family': frozenset('ACCB ACOP ADOP BLOC CAPL CASH CCRD CLNC CNTR COLC COLL CORP CSLN CUST DCCT DLVR DOCC DRFT FORC FTDP FTLN FTUR FWRD GUAR ICCN ICDT ICHQ IDDT LBOX LFUT LOCT LOPT MCOP MCRD MDOP MGLN NDFX NSET NTAV NTDP NTLN OBND OCRD OEQT OIRT OPCL OPTN ORA_IRCT ORA_LOCC ORA_RRCT OSED OSWP OTHB OTHR RCCN RCDT RCHQ RDDT SETT SPOT SWAP SYDN'.split()),
    'SubFamily': frozenset('ACCC ACCO ACCT ACDT ACON ACOR ADBT ADJT APAC ARET AREV ARPD ASET ATXN AUTT BACT BBDD BCDP BCHQ BCKV BCWD BIDS BKFE BONU BOOK BPUT BROK BSBC BSBO CAJT CAPG CASH CCCH CCHQ CDIS CDPT CHAR CHKD CHRG CLAI CLCQ CMBO CMCO COAT COME COMI COMM COMT CONV CPRB CQRV CRCQ CROS CSHA CSLI CWDL DAJT DDFT DDWN DECR DMCG DMCT DPST DRAW DRIP DTCH DVCA DVOP EQBO EQCO ERTA ERWA ERWI ESCT ESDD EXOF EXRI EXWA FCDP FCTA FCWD FEES FICT FIDD FIOA FLTA FRZF FUCO FUTU FWBC FWCC GEN1 GEN2 ICCT INFD INSP INTR ISSU LBCA LBDB LBDP LIQU MARG MCAL MGCC MIXD MNFE MRGR MSCD NETT NPCC NSYN NTAV ODFT ODLT OODD OPBC OPCC OPCQ ORA_COMD ORA_CQRN ORA_FXCT ORCQ OTCC OTCG OTCN OTHR OVCH OWNE OWNI PADD PAIR PCAL PLAC PMDD PORT POSC POSD POSP PPAY PRCT PRDD PRIN PRIO PRUD PSTE RCDD REAA REDM REPU RESI RHTS RIMB RNEW RPCR RPMT RRTN RVPO RVSL RWPL SABG SALA SDVA SECB SECL SHPR SLBC SLCC SMRT SOSE SOSI SSPL STAC STAM STDO STLM STLR SUAA SUBS SWAP SWBC SWCC SWEP SWFP SWIC SWPP SWRS SWUF SYND TAXE TBAC TCDP TCWD TEND TOPG TOUT TRAD TREC TRFE TRIN TRPO TRVO TTLS TURN UDFT UNCO UPCQ UPCT UPDD URCQ URDD VALD VCOM WITH XBCP XBCQ XBCT XBCW XBDD XBRD XBSA XCHC XCHG XCHN XICT XPCQ XRCQ XSTD YTDA ZABA'.split()),
}


class SemanticError(ValueError):
    """A deterministic task business check failed."""


def validate_requested_values(values: Mapping[str, str], *, require_all: bool = False) -> None:
    """Check required values and requested canonical ISO snapshot membership.

    Generic normalization resolves seed meanings before this hook. Only requested
    fields reach it: unrequested legacy/custom baseline values remain untouched.
    Empty optional ISO values retain the existing clearing behavior; membership
    does not establish deployed eligibility, dates or a lookup hierarchy.
    """
    for field in REQUIRED_FIELDS:
        if (require_all or field in values) and (
            not isinstance(values.get(field), str) or not values[field].strip()
        ):
            raise SemanticError(f"{field} requires a nonblank business value")
    for field, codes in ISO_SEED_CODES.items():
        if field in values and (
            not isinstance(values[field], str)
            or (values[field] != "" and values[field] not in codes)
        ):
            raise SemanticError(
                f"{field} value is unsupported by the pinned seed snapshot; "
                "choose a listed code or request an evidence-backed snapshot update. "
                "This does not establish that the value is invalid in Oracle."
            )


def _index(rows: Sequence[Mapping[str, str]]) -> dict[str, Mapping[str, str]]:
    indexed: dict[str, Mapping[str, str]] = {}
    for row in rows:
        key = row.get("TrxCode", "")
        if not isinstance(key, str) or not key.strip():
            raise SemanticError("Package row requires a nonblank TrxCode")
        if key in indexed:
            raise SemanticError("Package has duplicate exact TrxCode identities")
        indexed[key] = row
    return indexed


def _tuple(row: Mapping[str, str]) -> tuple[str, ...] | None:
    values = tuple(row.get(field, "") for field in ISO_FIELDS)
    if not all(isinstance(value, str) for value in values):
        raise SemanticError("ISO package values must be strings")
    # Only complete tuples are established here. Null/partial-tuple acceptance
    # remains an application-validation boundary, not an invented local rule.
    return values if all(values) else None


def validate_tuple_delta(
    baseline_rows: Sequence[Mapping[str, str]],
    requested_rows: Sequence[Mapping[str, str]],
) -> None:
    """Check newly introduced complete raw ISO tuples in the final delta.

    Requested rows are the complete proposed business rows, not partial values.
    Unrelated historical duplicate tuples and unchanged tuples are preserved.
    This preflight does not promise Fusion import order or atomic rollback.
    """
    baseline = _index(baseline_rows)
    requested = _index(requested_rows)
    final = {**baseline, **requested}
    identities_by_tuple: dict[tuple[str, ...], set[str]] = defaultdict(set)
    for key, row in final.items():
        iso_tuple = _tuple(row)
        if iso_tuple is not None:
            identities_by_tuple[iso_tuple].add(key)
    for key, row in requested.items():
        iso_tuple = _tuple(row)
        if iso_tuple is None:
            continue
        previous = baseline.get(key)
        if previous is not None and _tuple(previous) == iso_tuple:
            continue
        if len(identities_by_tuple[iso_tuple]) > 1:
            raise SemanticError(
                "New or changed Domain/Family/SubFamily tuple collides with "
                "another transaction-code identity; review the requested values"
            )
