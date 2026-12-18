"""Events attachment metadata reader, kept outside mutation dependency imports."""
from catalog_foundations import FoundationReads
from event_media_client import TRACKER, UPLOAD


class EventMediaReads(FoundationReads):
    def __init__(self, project, **options):
        super().__init__(project, 'manage-events', **options)
        self.read_roots += (TRACKER + '/describe', UPLOAD + '/describe')
