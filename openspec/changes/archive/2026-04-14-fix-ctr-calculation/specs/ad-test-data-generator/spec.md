## MODIFIED Requirements

### Requirement: Ad statistical data generation
The system SHALL generate ad_stat_data records for creative that is running and within adgroup active period.

The overall click-through rate (CTR = total clicks ÷ total impressions) SHALL be between 0.5% and 4% after full data generation.
The overall conversion rate (CVR = total conversions ÷ total clicks) SHALL be between 1% and 5% after full data generation.

For each (creative, date, hour) that has impressions data:
- There SHALL always be at least 1 click
- Click count SHALL be calculated as `ceil(impressions × random_ctr)` where random_ctr is uniformly distributed between 0.005 and 0.04
- Click count SHALL NOT exceed (impressions - 1) (guarantees CTR < 100%)

For each (creative, date, hour) that has clicks:
- There SHALL always be at least 1 conversion
- Conversion count SHALL be calculated as `ceil(clicks × random_cvr)` where random_cvr is uniformly distributed between 0.01 and 0.05
- Conversion count SHALL NOT exceed (clicks - 1) (guarantees CVR < 100%)

#### Scenario: CTR within expected range
- **WHEN** data generation completes
- **THEN** calculating (SUM(data_value where data_type=CLICK) ÷ SUM(data_value where data_type=IMPRESSION)) yields a value between 0.005 and 0.04

#### Scenario: CVR within expected range
- **WHEN** data generation completes
- **THEN** calculating (SUM(data_value where data_type=CONVERSION) ÷ SUM(data_value where data_type=CLICK)) yields a value between 0.01 and 0.05

#### Scenario: Every impression hour has at least one click
- **WHEN** an hour has impression data
- **THEN** there exists a click record for that (creative, date, hour) with data_value ≥ 1

#### Scenario: Every click hour has at least one conversion
- **WHEN** an hour has click data
- **THEN** there exists a conversion record for that (creative, date, hour) with data_value ≥ 1

#### Scenario: Click count never exceeds impression count
- **WHEN** looking at any (creative, date, hour)
- **THEN** click_count < impression_count

#### Scenario: Conversion count never exceeds click count
- **WHEN** looking at any (creative, date, hour)
- **THEN** conversion_count < click_count
