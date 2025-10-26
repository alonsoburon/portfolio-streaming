#!/usr/bin/env python3
"""Manual data cleanup script"""
import argparse
import logging
from src.storage.cleanup import DataCleanup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Main cleanup function"""
    parser = argparse.ArgumentParser(description="Clean up old data files")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force cleanup regardless of size limits"
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show storage statistics only"
    )
    
    args = parser.parse_args()
    
    cleanup = DataCleanup()
    
    if args.stats:
        # Show statistics only
        stats = cleanup.get_storage_stats()
        print("\n📊 Storage Statistics:")
        print(f"Database Size: {stats['database_size_mb']} MB")
        print(f"Parquet Files: {stats['parquet_files_count']}")
        print(f"Parquet Size: {stats['parquet_size_mb']} MB")
        print(f"Total Storage: {stats['total_size_mb']} MB")
        print(f"Last Cleanup: {stats['last_cleanup']}")
        return
    
    if args.force:
        logger.info("Force cleanup requested")
        cleanup.cleanup_database()
        cleanup.cleanup_parquet_files()
        logger.info("Force cleanup completed")
    else:
        # Normal cleanup
        cleanup.cleanup_if_needed()
    
    # Show final stats
    stats = cleanup.get_storage_stats()
    print(f"\n✅ Cleanup completed. Total storage: {stats['total_size_mb']} MB")


if __name__ == "__main__":
    main()
