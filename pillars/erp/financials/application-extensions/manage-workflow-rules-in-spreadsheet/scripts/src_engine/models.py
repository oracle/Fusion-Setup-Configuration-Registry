"""Immutable source contracts, separate from task and authentication context."""
from dataclasses import dataclass
import hashlib
import json

CONTRACT_VERSION = 1
COMPILER_VERSION = 'src-template-contract-v4.2'


class ContractError(ValueError):
    failure_class = 'catalog_or_metadata_mismatch'

    def __init__(self, code, message, source=None):
        self.code, self.source = code, source
        super().__init__(code + ': ' + message + (' [' + source + ']' if source else ''))


@dataclass(frozen=True)
class TemplateContract:
    """Canonical serialized state prevents mutation through nested dictionaries."""
    document: str

    @classmethod
    def from_metadata(cls, metadata):
        # Stage and declaration order must survive the compatibility view.
        return cls(json.dumps(metadata, separators=(',', ':'), ensure_ascii=False))

    @property
    def sha256(self):
        return hashlib.sha256(self.document.encode('utf-8')).hexdigest()

    def metadata(self):
        return json.loads(self.document)

    def evidence(self):
        value = self.metadata()
        return {'schemaVersion': CONTRACT_VERSION, 'compilerVersion': COMPILER_VERSION,
                'contractSha256': self.sha256, 'workflowCode': value['workflowName'],
                'templateVersion': value['templateVersion'], 'templateSha256': value['templateSha256'],
                'metadata': value}
