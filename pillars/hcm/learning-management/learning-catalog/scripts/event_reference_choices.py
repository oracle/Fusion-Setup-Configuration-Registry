"""Event instruction-language choices through existing Core-owned reads."""
from catalog_foundations import FoundationReads
from community_create_resolver import VERSION, attributes, resource

LANGUAGES = f'/fscmRestApi/resources/{VERSION}/naturalLanguagesLOV'
LANGUAGE_FINDER = 'EnabledLanguageFinder'


class EventReferenceReads(FoundationReads):
    def __init__(self, project, **options):
        super().__init__(project, 'manage-events', **options)
        self.read_roots += (LANGUAGES,)


from event_reference_metadata import instruction_languages
