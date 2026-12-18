# Oracle Public Documentation Reference

## Purpose and use

Use this resource when a user asks what a Career Sites feature does, how to configure it in Fusion, why it behaves a certain way, or where they can read the Oracle guidance themselves. Lead with a concise, tenant-specific answer when known, then provide the most relevant official Oracle documentation link below.

These are public functional references, not a Data Loader implementation contract. Do not derive registration attributes, REST payload shape, generated identifiers, parent/child routing, or approval requirements from them. For those decisions, continue to use the fresh live registration, live LOVs, global capability result, and verified Site Editor behavior required by this skill.

## Topic guide

| User topic | Offer this official Oracle reference |
| --- | --- |
| Create a Career Site; site name, code, language, template, activation | [Create a Career Site](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/create-a-career-site.html) |
| First Career Site sequence and site ordering | [Manage Multiple Career Sites](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/manage-multiple-career-sites.html) — Oracle documents sequence `1` for the first site and `2` for the second. This describes site ordering; it does not assert that a starter site is seeded or that the REST service supplies a default sequence. |
| Who can access Career Sites Configuration; quick-action access and delegated administration | [Access to Career Site Administration](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25b/recr-25b/25B-recruiting-wn-f36985.htm) |
| General Career Site administration; filters, links, layouts, and site configuration | [Configure a Career Site](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/configure-a-career-site.html) |
| Cookie banner, policy, consent choices, and preferences | [Configure Cookie Consent on the Career Site](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/configure-cookie-consent-on-the-career-site.html) |
| Smart Search availability or behavior | [Enable Smart Search for Jobs in Candidate Experience](https://docs.oracle.com/en/cloud/saas/talent-management/farqa/how-do-i-enable-smart-search-for-jobs-in-candidate-experience.html) |
| Workplace display and related search experience | [Display the Workplace on Career Sites](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/display-the-workplace-on-career-sites.html) |
| Talent Community purpose and enablement | [Set Up a Talent Community](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/set-up-a-talent-community.html) |
| Candidate communication preference defaults | [Set a Default Communication Method for Career Sites](https://docs.oracle.com/en/cloud/saas/talent-management/farqa/how-do-i-set-a-default-communication-method-for-career-sites.html) |
| Theme selection and branding | [Configure a Career Site Theme](https://docs.oracle.com/en/cloud/saas/talent-management/faimh/configure-a-career-site-theme.html) |
| Broad Recruiting and Candidate Experience product documentation | [Recruiting and Candidate Experience Offering](https://docs.oracle.com/en/cloud/saas/talent-management/24b/faimh/recruiting-and-candidate-experience-offering.html) |

## Response rules

1. Match the link to the user's actual question; do not send the whole catalog unless they ask for it.
2. State whether the answer describes documented product behavior, the current tenant's persisted configuration, or an editor default. These are different kinds of evidence.
3. If the documentation and current tenant behavior differ, report the observed tenant behavior and flag the difference. Do not change a Data Loader archive merely to conform to a public-doc example.
4. Do not claim a field, option, or capability is available just because it appears in documentation. Confirm it through the live UI/LOV/global capability or registration workflow when the user asks to act on it.
