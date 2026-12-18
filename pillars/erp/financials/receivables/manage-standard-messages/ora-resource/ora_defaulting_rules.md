# New standard message defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |
| To Date | Blank for an open-ended message | Omitted | No | |
| TextType | Blank | CREATE through the inspected UI shape and the optional service field | No | |
| Translations | Header text in the target import language, with target-managed language copies | No additional language text supplied | No | |
| SourceLang | Same Oracle language code as the independently authored additional text | An additional language version is supplied | No | |

The Add Row controls started blank. Ask for Type and From Date rather than
inferring a choice or date. The 15-row reference export contained no To Dates.
Fourteen existing headers used STMT in the optional hidden TextType column and
one was blank. Neither the UI binding nor the entity declares a TextType
default. Preserve a blank TextType for new messages under this contract. The
export's child rows used the language itself as SourceLang and contained two
languages per parent. Resolve language in the active environment and create
additional text only on explicit request.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.DEFAULT | step | 10 | apply_default | applied->SM.INPUT;blocked->SM.ERROR | none | stop | Apply omission defaults and preserve explicit user choices |
