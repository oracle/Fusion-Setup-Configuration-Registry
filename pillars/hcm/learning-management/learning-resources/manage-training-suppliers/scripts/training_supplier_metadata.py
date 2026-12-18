"""Training Supplier compatibility adapter for Core Data Loader metadata.

Keep Fusion's collection-level finder description compatible with Core's
resource-level reader. Authentication, lookup validation and schema loading stay
in Core; this adapter neither changes Core globals nor performs supplier writes.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "core").is_dir())
if str(ROOT / "core/data-loader/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "core/data-loader/scripts"))

import data_loader_metadata as metadata


def normalize_describe(payload):
    """Expose advertised collection finders without inventing a finder."""
    if not isinstance(payload, dict):
        return payload  # Core supplies the malformed-response diagnostic.
    normalized = deepcopy(payload)
    resources = normalized.get("Resources", normalized.get("resources"))
    if isinstance(resources, dict):
        resource = resources.get("dataLoaderBusinessObjects")
    elif isinstance(resources, list):
        matches = [item for item in resources if isinstance(item, dict) and any(
            item.get(key) == "dataLoaderBusinessObjects"
            for key in ("name", "resourceName", "collectionName")
        )]
        resource = matches[0] if len(matches) == 1 else None
    else:
        resource = None
    if isinstance(resource, dict) and "collection" in resource:
        collection = resource["collection"]
        if not isinstance(collection, dict):
            raise metadata.DataLoadError(
                "business-object-validation",
                "Business-object describe returned a malformed collection definition.",
            )
        if "finders" in collection or "Finders" in collection:
            # Preserve empty or malformed declarations for Core to handle;
            # never fall back to a conflicting resource-level finder.
            resource["finders"] = collection.get("finders", collection.get("Finders"))
    return normalized


def load_schema(config, *, getter=None, byte_getter=None):
    """Read the exact registered supplier schema through Core's FSCR sequence."""
    scripts = ROOT / 'pillars/hcm/learning-management/learning-resources/scripts'
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    import learning_resources_transport as transport
    if config.get('host') and transport.routing_decision(config['host'])['route'] == 'direct':
        getter = getter or transport.get_json
        byte_getter = byte_getter or transport.get_bytes
    def read(url, auth, *, stage):
        parsed = urlsplit(url)
        finder = parse_qs(parsed.query).get("finder", [""])[0].split(";", 1)[0]
        if getter is not None:
            response = getter(url, auth, stage=stage)
        elif parsed.path == metadata.FSCR_BUSINESS_OBJECTS_PATH and finder == metadata.FSCR_FINDER:
            # Preserve Core's FSCR timeout and no-retry behavior through the adapter.
            response = metadata.request_json(url, auth, stage=stage, refresh_http_statuses=frozenset())
        else:
            response = metadata.get_json(url, auth, stage=stage)
        if parsed.path == metadata.FSCR_BUSINESS_OBJECTS_PATH + "/describe":
            return normalize_describe(response)
        return response

    options = {} if byte_getter is None else {"byte_getter": byte_getter}
    return metadata.load_business_object_schema(
        "learningTrainingSuppliers", config, allow_aliases=False,
        allow_attribute_schema_fallback=True, sample_attribute_lookup=True,
        getter=read, **options,
    )
