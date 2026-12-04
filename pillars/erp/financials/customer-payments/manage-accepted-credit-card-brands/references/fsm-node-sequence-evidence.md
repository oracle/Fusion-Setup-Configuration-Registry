# FSM package sequence compatibility


Use the metadata from the fresh validated exact-task export. Node sequence values are local to that export; do not replace them with numbers from a historical package.

Brand and translation rows belong to IBY_CREDIT_CARD.xml. Issuer-range rows belong to IBY_CREDIT_CARD_ISSUER_RANGE.xml and are preserved reference data. Translation rows retain the brand's qualified parent columns.

Require positive integer sequences and reject collisions within the same XML file and path level. Preserve validated metadata bytes in the generated candidate. Sequence flexibility does not permit changing task identity, entity membership, ordered headers, paths, attribute types or parent relationships.
