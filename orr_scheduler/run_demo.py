"""Test script to run Function 1.1 with real demo files.

Usage:
    python run_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from orr_scheduler.io.readers.config_master_reader import ConfigMasterReader
from orr_scheduler.io.readers.demand_reader import DemandReader
from orr_scheduler.io.writers.demand_modified_writer import DemandModifiedWriter
from orr_scheduler.services.demand_processor import DemandProcessor
from orr_scheduler.services.group_aggregator import GroupAggregator
from orr_scheduler.services.verifier import Verifier


def main() -> None:
    """Run Function 1.1 with demo files."""
    # Setup paths
    samples_dir = project_root / "samples"
    config_path = samples_dir / "Config Master Demo.xlsx"
    demand_path = samples_dir / "Demand Demo.xls"
    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)

    logger.info("=" * 60)
    logger.info("ORR Scheduler - Function 1.1: Weekly Demand Processing")
    logger.info("=" * 60)

    # Check files exist
    if not config_path.exists():
        logger.error(f"Config Master not found: {config_path}")
        logger.info("Please place 'Config Master Demo.xlsx' in samples/ directory")
        return

    if not demand_path.exists():
        logger.error(f"Demand file not found: {demand_path}")
        logger.info("Please place 'Demand Demo.xls' in samples/ directory")
        return

    logger.info(f"Config Master: {config_path}")
    logger.info(f"Demand File: {demand_path}")
    logger.info(f"Output Dir: {output_dir}")
    logger.info("")

    # Step 1: Pre-load verification
    logger.info("Step 1: Pre-load verification...")
    verifier = Verifier(
        config_path=config_path, demand_path=demand_path, output_dir=output_dir
    )
    pre_report = verifier.run_pre_load()

    if pre_report.has_error:
        logger.error("Pre-load verification failed!")
        for err in pre_report.errors:
            logger.error(f"  [{err.code}] {err.title_vi}")
            for detail in err.details:
                logger.error(f"    - {detail}")
        return

    logger.success("Pre-load checks passed ✓")
    logger.info("")

    # Step 2: Load data
    logger.info("Step 2: Loading data...")
    try:
        config = ConfigMasterReader(config_path).load()
        logger.success(
            f"Loaded Config Master: {len(config.materials)} materials, "
            f"{len(config.stock_adjustments)} stock adjustments"
        )

        demand = DemandReader(demand_path).load()
        logger.success(
            f"Loaded Demand: {len(demand.blocks)} blocks, "
            f"{len(demand.week_columns)} weeks"
        )
    except Exception as e:
        logger.error(f"Failed to load data: {e}")
        return

    logger.info("")

    # Step 3: Full verification
    logger.info("Step 3: Running full verification (21 V-codes)...")
    full_report = verifier.run_all(config, demand)

    if full_report.has_error:
        logger.error(f"Verification found {len(full_report.errors)} errors:")
        for err in full_report.errors:
            logger.error(f"  [{err.code}] {err.title_vi}")
            for detail in err.details[:3]:  # Show first 3 details
                logger.error(f"    - {detail}")
        logger.error("Please fix errors before proceeding")
        return

    if full_report.warnings:
        logger.warning(f"Verification found {len(full_report.warnings)} warnings:")
        for warn in full_report.warnings[:5]:  # Show first 5 warnings
            logger.warning(f"  [{warn.code}] {warn.title_vi}")

    logger.success("Verification passed ✓")
    logger.info("")

    # Step 4: Process demand
    logger.info("Step 4: Processing demand...")
    processor = DemandProcessor(config)
    valid_blocks, no_data = processor.process(demand)
    logger.success(f"Processed {len(valid_blocks)} valid blocks")
    if no_data:
        logger.warning(f"Found {len(no_data)} materials with missing data")
    logger.info("")

    # Step 5: Aggregate by group
    logger.info("Step 5: Aggregating by group...")
    aggregator = GroupAggregator()
    groups = aggregator.aggregate(valid_blocks)
    logger.success(f"Created {len(groups)} group summaries")
    logger.info("")

    # Step 6: Write output
    logger.info("Step 6: Writing output file...")
    writer = DemandModifiedWriter()
    output_file = writer.write(output_dir, demand, valid_blocks, groups, no_data)
    logger.success(f"Output written: {output_file}")
    logger.info("")

    # Summary
    logger.info("=" * 60)
    logger.info("SUMMARY")
    logger.info("=" * 60)
    logger.info(f"✓ Materials processed: {len(valid_blocks)}")
    logger.info(f"✓ Groups created: {len(groups)}")
    logger.info(f"✓ Output file: {output_file.name}")
    if no_data:
        logger.warning(f"⚠ Materials with missing data: {len(no_data)}")
    logger.info("")
    logger.success("Processing completed successfully! 🎉")


if __name__ == "__main__":
    main()
