## ADDED Requirements

### Requirement: REACH metric type
The data generator SHALL support `data_type=5` for unique user reach count.

#### Scenario: REACH data records exist
- **WHEN** generating ad statistics data
- **THEN** records with `data_type=5` SHALL be generated for each time slot

### Requirement: FREQUENCY metric type
The data generator SHALL support `data_type=6` for average frequency per user.

#### Scenario: FREQUENCY data records exist
- **WHEN** generating ad statistics data
- **THEN** records with `data_type=6` SHALL be generated for each time slot

### Requirement: Impression, Reach, Frequency mathematical consistency
The relationship Impression ≈ Reach × Frequency SHALL be maintained within a reasonable error margin.

#### Scenario: Metrics satisfy mathematical relationship
- **WHEN** generating ad statistics data for a single time slot
- **THEN** `data_value` of IMPRESSION (1) SHALL be approximately equal to `data_value` of REACH (5) multiplied by `data_value` of FREQUENCY (6)
- **AND** the margin of error SHALL not exceed 5%
