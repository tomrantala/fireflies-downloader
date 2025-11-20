"""Command-line interface for Fireflies downloader."""

import argparse
import sys
from typing import Optional

from .downloader import FirefliesDownloader


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Download meeting transcripts from Fireflies.ai in batches."
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="Fireflies API key (or set FIREFLIES_API_KEY env var)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="transcripts",
        help="Directory to save transcripts (default: transcripts)",
    )
    parser.add_argument(
        "--from-date",
        type=str,
        help="Start date in ISO 8601 format (e.g., '2024-01-01T00:00:00.000Z')",
    )
    parser.add_argument(
        "--to-date",
        type=str,
        help="End date in ISO 8601 format",
    )
    parser.add_argument(
        "--keyword",
        type=str,
        help="Search term to filter transcripts",
    )
    parser.add_argument(
        "--tag-filter",
        type=str,
        help="Exact tag to filter by (e.g., '#nhk') - checks in title and summary",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=50,
        help="Number of transcripts per request (default: 50)",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.3,
        help="Seconds to sleep between API calls (default: 0.3)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Fetch all transcripts (not just yours)",
    )
    
    args = parser.parse_args()
    
    try:
        downloader = FirefliesDownloader(
            api_key=args.api_key,
            output_dir=args.output_dir,
            batch_size=args.batch_size,
            sleep_between_calls=args.sleep,
        )
        
        downloader.fetch_and_save_transcripts(
            from_date=args.from_date,
            to_date=args.to_date,
            mine=not args.all,
            keyword=args.keyword,
            tag_filter=args.tag_filter,
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

