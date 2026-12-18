"""Fixed instructor CLI paths and source-backed read query contracts."""
from pathlib import Path
import sys
from instructor_validation import BUSINESS_OBJECT

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL.parent / "scripts"))
import learning_resource_sets as resource_sets
ROOT = SKILL.parents[4]
REST_CLIENT = ROOT / "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py"
PLANNER = SKILL.parents[1] / "learning-management-common/scripts/rule_execution_plan.py"
BASE = "/hcmRestApi/resources/11.13.18.05/"
PATHS = {"people": BASE + "workersLov", "instructors": BASE + BUSINESS_OBJECT,
         "providers_metadata": BASE + "learningProviders/describe",
         "providers": BASE + "learningProviders",
         "suppliers": BASE + "learningTrainingSuppliers",
         "people_metadata": BASE + "workersLov/describe", "instructor_metadata": BASE + BUSINESS_OBJECT + "/describe",
         "set_profile": "/fscmRestApi/resources/11.13.18.05/profileOptions/ORA_WLF_LEARN_FILTER_BY_SET_MAPPING",
         "set_effective": "/fscmRestApi/resources/11.13.18.05/profileValues"}
SET_PROFILE = "ORA_WLF_LEARN_FILTER_BY_SET_MAPPING"
SET_EFFECTIVE_QUERY = {"finder": "ProfileOptionNameFinder;ProfileOptionName=" + SET_PROFILE,
                       "fields": "ProfileOptionName,ProfileOptionValue", "onlyData": "true",
                       "limit": 2, "offset": 0}
PROFILE_ROUTES = {"set_profile": SET_PROFILE, "hcm_set_profile_alias": resource_sets.HCM_PROFILE_ALIAS,
                  "hcm_set_profile": resource_sets.HCM_PROFILE}
EFFECTIVE_ROUTES = {"set_effective": SET_PROFILE, "hcm_set_effective_alias": resource_sets.HCM_PROFILE_ALIAS,
                    "hcm_set_effective": resource_sets.HCM_PROFILE}
PATHS.update({key: resource_sets.profile_path(code) for key, code in PROFILE_ROUTES.items()})
PATHS.update({key: PATHS["set_effective"] for key in EFFECTIVE_ROUTES})
PATHS.update(sets=resource_sets.SETS_PATH, sets_metadata=resource_sets.SETS_PATH + '/describe')
FIELDS = "PersonId,DisplayName,PersonNumber,DepartmentName,LocationName,JobName,BusinessUnitName,AssignmentStatusType"
FINDER = ("findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,"
          "AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,"
          "FilterAttributes=DisplayName PersonNumber DepartmentName")
