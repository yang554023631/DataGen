## 1. Core Implementation

- [x] 1.1 Modify `src/generators/ad_stat_data.py` click generation logic to use proportional CTR calculation
- [x] 1.2 Modify `src/generators/ad_stat_data.py` conversion generation logic to use proportional CVR calculation
- [x] 1.3 Add boundary checks to guarantee click_count < impression_count and conversion_count < click_count

## 2. Verification

- [x] 2.1 Add CTR/CVR overall calculation to `sample_check_values.py` verification script
- [ ] 2.2 Verify that after data generation, the overall CTR and CVR fall within expected ranges

## 3. Validation

- [ ] 3.1 Clear all Elasticsearch indices as requested
- [ ] 3.2 Run full data generation to verify the changes work correctly
