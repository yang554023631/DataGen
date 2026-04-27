## 1. Constants & Enums

- [x] 1.1 Add Industry enum class and INDUSTRY_LIST constant with 30 industry values
- [x] 1.2 Add OS_VERSION enum class and AUDIENCE_TAG_VALUES for OS versions (iOS 15/16/17, Android 10-14)
- [x] 1.3 Add COUNTRY enum class and AUDIENCE_TAG_VALUES for 5 countries (China, US, Japan, Germany, UK)
- [x] 1.4 Add CITY enum class and AUDIENCE_TAG_VALUES for TOP 20 cities, with country-specific encoding
- [x] 1.5 Add REACH=5 and FREQUENCY=6 to DataType enum class

## 2. Advertiser Generator Updates

- [x] 2.1 Add industry field generation in AdvertiserGenerator.generate_one()
- [x] 2.2 Verify all generated advertisers have industry field populated

## 3. Ad Stat Audience Generator Updates - OS_VERSION

- [x] 3.1 Update AdStatAudienceGenerator to generate audience_type=5 records
- [x] 3.2 Implement OS → OS_VERSION联动逻辑：基于 OS 拆分结果生成对应版本的拆分，保证数值总和一致

## 4. Ad Stat Audience Generator Updates - Geo Dimensions

- [x] 4.1 Update AdStatAudienceGenerator to generate audience_type=6 (COUNTRY) records
- [x] 4.2 Update AdStatAudienceGenerator to generate audience_type=7 (CITY) records
- [x] 4.3 Implement COUNTRY → CITY联动逻辑：基于国家拆分结果生成对应城市的拆分，保证数值总和一致

## 5. Ad Stat Data Generator Updates - Reach & Frequency

- [x] 5.1 Update AdStatDataGenerator to generate data_type=5 (REACH) records
- [x] 5.2 Update AdStatDataGenerator to generate data_type=6 (FREQUENCY) records
- [x] 5.3 Implement Impression ≈ Reach × Frequency 数学关系校验，保证误差在 5% 以内

## 6. Migration Script

- [x] 6.1 Create `scripts/add_industry_to_existing_advertisers.py` for incremental industry field population
- [x] 6.2 Script SHALL query all existing advertisers and add industry field to each
- [x] 6.3 Add validation: verify all advertisers have industry field after migration

## 7. Verification & Testing

- [x] 7.1 Run full data generation and verify all new fields are present
- [x] 7.2 Verify OS/OS_VERSION data consistency
- [x] 7.3 Verify COUNTRY/CITY data consistency
- [x] 7.4 Verify Impression/Reach/Frequency mathematical relationship
- [x] 7.5 Test migration script against existing ES data
