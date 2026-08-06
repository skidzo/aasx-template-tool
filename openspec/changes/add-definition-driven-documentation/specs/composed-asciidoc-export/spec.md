## ADDED Requirements

### Requirement: Composed submodel documentation
The system SHALL compose each submodel `.adoc` from canonical AASX facts, any
accepted JSON definition facts, and selected validated content blocks without
silently replacing one source with another.

#### Scenario: Use-case text is composed with model facts
- **WHEN** a submodel has both an accepted definition and a selected use-case block
- **THEN** its document contains deterministic model sections, the selected use-case section, and provenance for both sources

### Requirement: Defined copy-and-paste placements
The system SHALL support the named placements `document-introduction`,
`applicable-standards`, `use-cases`, and `further-reading`; profiles SHALL
select placements explicitly and the renderer SHALL preserve their documented
section order.

#### Scenario: Standards precede use cases
- **WHEN** a selected document contains both standards and use-case blocks
- **THEN** the `Applicable standards` section precedes the `Use cases` section
