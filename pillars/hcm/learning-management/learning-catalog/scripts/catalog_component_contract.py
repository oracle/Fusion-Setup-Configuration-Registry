"""Pure component/field checks; transport, identity and approval remain core-owned.

Call from the task's loader-registration resolver with current Describe and the
core-resolved schema. Passing this check never establishes live authorization.
"""
from __future__ import annotations

TASKS = {
    "manage-self-paced-learning": ("learningSelfPacedItems", None),
    "manage-events": ("learningEvents", None),
    "manage-courses": ("learningCourses", None),
    "manage-learning-paths": ("learningPaths", None),
    "manage-official-communities": ("learningCommunities", "ORA_OFFICIAL_COMMUNITY"),
    "manage-categories": ("learningCommunities", "ORA_CATEGORY_COMMUNITY"),
    "manage-topics": ("learningCommunities", "ORA_TOPIC_COMMUNITY"),
}
METHODS = {"read": ("item", "GET"), "create": ("collection", "POST"),
           "update": ("item", "PATCH"), "delete": ("item", "DELETE")}
UNVERIFIED_COMMUNITY_CHILDREN = {"learningContentItems", "learningContentItemBinaryData"}


def component_path(schema, discriminator):
    """Resolve the full registered ancestry; never match a workbook leaf alone."""
    parts, visited = [], set()
    while discriminator:
        if discriminator in visited:
            raise ValueError("Cyclic registration ancestry")
        visited.add(discriminator)
        component = schema.components.get(discriminator)
        if not component or component.get("BusObjFileDiscriminator") != discriminator:
            raise ValueError("Missing or inconsistent registered component ancestry")
        parts.append(discriminator)
        discriminator = component.get("ParentBusObjFileDiscriminator")
    return "/".join(reversed(parts))


def assess(task, path, operation, payload, describe, schema):
    """Check one requested component without dropping fields or authorizing writes.

    path is a complete resource/component path without item IDs or /child/.
    Describe is the full Resources document; schema is core.data-loader's
    resolved schema. Separate task checks own business values, people, CAP,
    dates, privileges, child eligibility and source-required create graphs.
    """
    errors = []

    def block(code, message):
        errors.append({"code": code, "path": path, "message": message})

    if task not in TASKS or operation not in METHODS or not isinstance(payload, dict):
        block("input_validation", "Select a canonical task, supported CRUD operation and object payload.")
        return {"status": "blocked", "errors": errors, "execution_authorized": False}
    root, subtype = TASKS[task]
    if task == 'manage-self-paced-learning' and path == 'learningItemAudiences':
        root = 'learningItemAudiences'
        if (operation != 'create' or payload.get('learningItemType') != 'ORA_ELEARNING'
                or payload.get('sourceType') not in ('ORA_PERSON', 'ORA_LEARNING_ORGANIZATION')):
            block('business_rule', 'Self-paced audiences support Person/User Group association creation only.')
    if task == 'manage-learning-paths' and path == 'learningItemAudiences':
        root = 'learningItemAudiences'
        if operation != 'create' or payload.get('learningItemType') != 'ORA_SPECIALIZATION' or payload.get('sourceType') != 'ORA_LEARNING_ORGANIZATION':
            block('business_rule', 'Learning Path audiences support User Group association creation only.')
    parts = path.split("/") if isinstance(path, str) else []
    if not parts or parts[0] != root or any(not part for part in parts):
        block("catalog_mismatch", "Use the exact business object and full component ancestry.")
    if subtype and any(part in UNVERIFIED_COMMUNITY_CHILDREN for part in parts[1:]):
        block("catalog_mismatch", "Community content tabs are excluded until canonical endpoint mapping is verified.")
    if subtype and parts == [root]:
        if operation == "delete":
            block("business_rule", "The task excludes parent deletion even when Describe advertises DELETE.")
        if operation == "create" and payload.get("learningItemSubType") != subtype:
            block("business_rule", "Creation requires this task's explicit learningItemSubType.")
        if "learningItemSubType" in payload and payload["learningItemSubType"] != subtype:
            block("business_rule", "A task cannot create or change an item to another subtype.")

    resource = describe.get("Resources", {}).get(root) if isinstance(describe, dict) else None
    for part in parts[1:]:
        resource = resource.get("children", {}).get(part) if isinstance(resource, dict) else None
    if resource is None or not parts or parts[0] != root:
        block("catalog_mismatch", "The complete path is absent from the canonical resource Describe.")
        return {"status": "blocked", "errors": errors, "execution_authorized": False}
    scope, method = METHODS[operation]
    actions = resource.get(scope, {}).get("actions", [])
    if not any(a.get("method") == method and not a.get("header") for a in actions):
        block("unsupported_operation", "Describe does not advertise the requested standard operation.")

    try:
        # Unrequested optional components cannot invalidate a sound parent.
        # Validate every ancestor of the selected discriminator only.
        matches = [key for key in schema.components
                   if key == parts[-1] and component_path(schema, key) == path]
        if len(matches) != 1:
            raise ValueError("One exact registered component path is required")
        discriminator = matches[0]
        section = schema.sections_by_discriminator.get(discriminator)
        if section is None:
            raise ValueError("The component has no current template section")
        columns = set(section.attribute_names)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        block("catalog_mismatch", str(exc))
        columns = set()
    attributes = {a["name"]: a for a in resource.get("attributes", [])}
    for field in payload:
        if field not in attributes:
            block("unmapped_field", f"{field} is not a scalar attribute at the selected Describe path; validate child rows separately.")
            continue
        attribute = attributes[field]
        if operation != "read":
            allow = attribute.get("allowChanges")
            if (attribute.get("updatable") is False or allow == "never"
                    or (operation == "create" and attribute.get("creatable") is False)
                    or (operation == "update" and allow == "inCreate")):
                block("read_only_field", f"{field} is not writable for {operation}.")
            elif attribute.get("updatable") is not True and allow not in ("always", "inCreate"):
                block("unverified_field", f"{field} has no affirmative writable metadata.")
            if field not in columns:
                block("unmapped_field", f"{field} is absent from the registered template; do not silently drop it.")
    return {"status": "blocked" if errors else "eligible_for_task_validation",
            "errors": errors, "execution_authorized": False}
