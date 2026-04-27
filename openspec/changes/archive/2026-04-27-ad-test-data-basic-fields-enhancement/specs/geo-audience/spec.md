## ADDED Requirements

### Requirement: COUNTRY audience dimension
The data generator SHALL support `audience_type=6` for country breakdown, covering at least 5 major countries.

#### Scenario: Country audience records exist
- **WHEN** generating audience statistics data
- **THEN** records with `audience_type=6` SHALL be generated for each country

### Requirement: CITY audience dimension
The data generator SHALL support `audience_type=7` for city breakdown, covering TOP 20 major cities.

#### Scenario: City audience records exist
- **WHEN** generating audience statistics data
- **THEN** records with `audience_type=7` SHALL be generated for each city

### Requirement: COUNTRY and CITY data consistency
The sum of CITY data values for cities within a specific country SHALL match the COUNTRY data value for that country.

#### Scenario: China cities sum matches China country value
- **WHEN** audience statistics are generated
- **THEN** the sum of `data_value` for all China cities (tag_value starting with 2) SHALL equal the `data_value` for China (audience_type=6, tag_value=101)

#### Scenario: US cities sum matches US country value
- **WHEN** audience statistics are generated
- **THEN** the sum of `data_value` for all US cities (tag_value starting with 3) SHALL equal the `data_value` for US (audience_type=6, tag_value=102)
