#!/usr/bin/env python3
"""
Elasticsearch 广告测试数据生成器
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
from datetime import datetime

from utils.es_client import ESClient, clear_all_indices, bulk_write
from constants import (
    ADVERTISER_COUNT,
    CAMPAIGN_MIN_PER_ADVERTISER,
    CAMPAIGN_MAX_PER_ADVERTISER,
    ADGROUP_MIN_PER_CAMPAIGN,
    ADGROUP_MAX_PER_CAMPAIGN,
    CREATIVE_MIN_PER_ADGROUP,
    CREATIVE_MAX_PER_ADGROUP,
    BATCH_SIZE,
    INDICES
)
from generators.advertiser import AdvertiserGenerator
from generators.campaign import CampaignGenerator
from generators.adgroup import AdGroupGenerator
from generators.creative import CreativeGenerator
from generators.ad_stat_data import AdStatDataGenerator
from generators.ad_stat_audience import AdStatAudienceGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting AD test data generation...")

    # Initialize ES client
    es = ESClient()
    if not es.ping():
        logger.error("Cannot connect to Elasticsearch")
        exit(1)
    logger.info("Connected to Elasticsearch successfully")

    # Step 1: Clear all existing data
    logger.info("Step 1: Clearing all existing data...")
    clear_all_indices(es, INDICES)
    logger.info("All indices cleared")

    # Step 2: Generate advertisers
    logger.info("Step 2: Generating advertisers...")
    adv_gen = AdvertiserGenerator()
    advertisers = adv_gen.generate_all()
    bulk_write(es, INDICES['advertiser'], advertisers, BATCH_SIZE)
    logger.info(f"Generated {len(advertisers)} advertisers")

    # Step 3: Generate campaigns
    logger.info("Step 3: Generating campaigns...")
    campaign_gen = CampaignGenerator(advertisers)
    campaigns = campaign_gen.generate_all()
    bulk_write(es, INDICES['campaign'], campaigns, BATCH_SIZE)
    logger.info(f"Generated {len(campaigns)} campaigns")

    # Step 4: Generate adgroups
    logger.info("Step 4: Generating adgroups...")
    adgroup_gen = AdGroupGenerator(campaigns)
    adgroups = adgroup_gen.generate_all()
    bulk_write(es, INDICES['adgroup'], adgroups, BATCH_SIZE)
    logger.info(f"Generated {len(adgroups)} adgroups")

    # Step 5: Generate creatives
    logger.info("Step 5: Generating creatives...")
    creative_gen = CreativeGenerator(adgroups)
    creatives = creative_gen.generate_all()
    bulk_write(es, INDICES['creative'], creatives, BATCH_SIZE)
    logger.info(f"Generated {len(creatives)} creatives")

    # Step 6: Generate ad_stat_data
    logger.info("Step 6: Generating ad_stat_data...")
    stat_gen = AdStatDataGenerator(creatives, adgroups)
    ad_stat_data = stat_gen.generate_all()
    bulk_write(es, INDICES['ad_stat_data'], ad_stat_data, BATCH_SIZE)
    logger.info(f"Generated {len(ad_stat_data)} ad_stat_data records")

    # Step 7: Generate ad_stat_audience
    logger.info("Step 7: Generating ad_stat_audience...")
    audience_gen = AdStatAudienceGenerator(ad_stat_data)
    total_audience = 0
    for batch in audience_gen.generate_batch():
        bulk_write(es, INDICES['ad_stat_audience'], batch, len(batch))
        total_audience += len(batch)
        logger.info(f"Written {total_audience} ad_stat_audience records")
    logger.info(f"Generated {total_audience} ad_stat_audience records")

    # Final statistics
    logger.info("=" * 50)
    logger.info("Data generation completed!")
    logger.info(f"Total records generated:")
    logger.info(f"  - advertiser: {len(advertisers)}")
    logger.info(f"  - campaign: {len(campaigns)}")
    logger.info(f"  - adgroup: {len(adgroups)}")
    logger.info(f"  - creative: {len(creatives)}")
    logger.info(f"  - ad_stat_data: {len(ad_stat_data)}")
    logger.info(f"  - ad_stat_audience: {total_audience}")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
