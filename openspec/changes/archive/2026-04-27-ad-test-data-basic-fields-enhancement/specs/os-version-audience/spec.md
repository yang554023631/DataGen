## ADDED Requirements

### Requirement: OS_VERSION audience dimension
The data generator SHALL support `audience_type=5` for OS version breakdown.

#### Scenario: OS_VERSION audience records exist
- **WHEN** generating audience statistics data
- **THEN** records with `audience_type=5` SHALL be generated for each OS version

### Requirement: OS and OS_VERSION data consistency
The sum of OS_VERSION data values for a specific operating system SHALL match the OS data value for that operating system.

#### Scenario: iOS versions sum matches iOS OS value
- **WHEN** audience statistics are generated
- **THEN** the sum of `data_value` for all iOS versions (tag_value starting with 1) SHALL equal the `data_value` for iOS OS (audience_type=3, tag_value=1)

#### Scenario: Android versions sum matches Android OS value
- **WHEN** audience statistics are generated
- **THEN** the sum of `data_value` for all Android versions (tag_value starting with 2) SHALL equal the `data_value` for Android OS (audience_type=3, tag_value=2)
