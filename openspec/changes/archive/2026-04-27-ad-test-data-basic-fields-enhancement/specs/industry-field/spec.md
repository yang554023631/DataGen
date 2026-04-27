## ADDED Requirements

### Requirement: Advertiser industry field generation
The data generator SHALL include an `industry` field for each advertiser, randomly selected from a predefined list of 30 industry values.

#### Scenario: New advertiser has industry field
- **WHEN** generating a new advertiser record
- **THEN** the advertiser record SHALL contain an `industry` field with one of the 30 predefined industry values

### Requirement: Existing advertiser data migration
The system SHALL provide a script to add the `industry` field to existing advertiser records in Elasticsearch.

#### Scenario: Run industry field migration script
- **WHEN** the migration script is executed against an existing Elasticsearch index
- **THEN** all advertiser records SHALL have the `industry` field populated with a random industry value
- **AND** no advertiser record SHALL be missing the `industry` field after migration
