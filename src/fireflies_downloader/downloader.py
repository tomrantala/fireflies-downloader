"""Core downloader functionality for Fireflies.ai transcripts."""

import os
import re
import json
import time
from typing import List, Dict, Any, Optional

import requests
from dateutil import parser as date_parser


class FirefliesDownloader:
    """Download meeting transcripts from Fireflies.ai in batches."""
    
    API_URL = "https://api.fireflies.ai/graphql"
    DEFAULT_OUTPUT_DIR = "transcripts"
    DEFAULT_BATCH_SIZE = 50
    DEFAULT_SLEEP_BETWEEN_CALLS = 0.3
    
    TRANSCRIPTS_QUERY = """
    query Transcripts(
      $limit: Int!,
      $skip: Int!,
      $fromDate: DateTime,
      $toDate: DateTime,
      $mine: Boolean,
      $keyword: String
    ) {
      transcripts(
        limit: $limit,
        skip: $skip,
        fromDate: $fromDate,
        toDate: $toDate,
        mine: $mine,
        keyword: $keyword
      ) {
        id
        title
        dateString
        transcript_url
        duration
        summary {
          overview
          short_overview
          bullet_gist
          action_items
          keywords
          topics_discussed
          meeting_type
        }
        sentences {
          index
          speaker_name
          text
          start_time
          end_time
        }
        participants
        fireflies_users
      }
    }
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        output_dir: str = DEFAULT_OUTPUT_DIR,
        batch_size: int = DEFAULT_BATCH_SIZE,
        sleep_between_calls: float = DEFAULT_SLEEP_BETWEEN_CALLS,
    ):
        """
        Initialize the Fireflies downloader.
        
        Args:
            api_key: Fireflies API key. If not provided, reads from FIREFLIES_API_KEY env var.
            output_dir: Directory to save transcripts (default: "transcripts").
            batch_size: Number of transcripts to fetch per request (default: 50).
            sleep_between_calls: Seconds to sleep between API calls (default: 0.3).
        """
        self.api_key = api_key or os.environ.get("FIREFLIES_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "API key required. Set FIREFLIES_API_KEY environment variable "
                "or pass api_key parameter."
            )
        self.output_dir = output_dir
        self.batch_size = batch_size
        self.sleep_between_calls = sleep_between_calls
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _run_query(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a GraphQL query against the Fireflies API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        resp = requests.post(
            self.API_URL,
            headers=headers,
            json={"query": query, "variables": variables}
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Query failed with status {resp.status_code}: {resp.text}")
        data = resp.json()
        if "errors" in data:
            raise RuntimeError(f"GraphQL errors: {data['errors']}")
        return data["data"]
    
    @staticmethod
    def _sanitize_filename(value: str) -> str:
        """Sanitize a string for use as a filename."""
        value = value.strip()
        value = re.sub(r"[\/:*?\"<>|]", "", value)
        value = re.sub(r"\s+", "_", value)
        return value[:80] if value else "untitled"
    
    @staticmethod
    def _parse_date(date_string: Optional[str]) -> str:
        """Parse a date string and return YYYY-MM-DD format."""
        if not date_string:
            return "unknown-date"
        try:
            dt = date_parser.isoparse(date_string)
            return dt.strftime("%Y-%m-%d")
        except Exception:
            return "unknown-date"
    
    def _transcript_to_filepath(
        self, transcript: Dict[str, Any], output_dir: Optional[str] = None
    ) -> str:
        """Generate a filepath for a transcript."""
        date_part = self._parse_date(transcript.get("dateString"))
        title_part = self._sanitize_filename(transcript.get("title") or "untitled")
        filename = f"{date_part}_{title_part}.json"
        target_dir = output_dir or self.output_dir
        os.makedirs(target_dir, exist_ok=True)
        return os.path.join(target_dir, filename)
    
    def save_transcript(
        self, transcript: Dict[str, Any], output_dir: Optional[str] = None
    ) -> str:
        """
        Save a transcript to a JSON file.
        
        Args:
            transcript: Transcript data dictionary.
            output_dir: Optional custom output directory.
            
        Returns:
            Path to the saved file.
        """
        path = self._transcript_to_filepath(transcript, output_dir)
        if os.path.exists(path):
            return path
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(transcript, f, ensure_ascii=False, indent=2)
        return path
    
    def fetch_and_save_transcripts(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        mine: bool = True,
        keyword: Optional[str] = None,
        tag_filter: Optional[str] = None,
        output_dir: Optional[str] = None,
    ) -> int:
        """
        Fetch and save transcripts from Fireflies.ai.
        
        Args:
            from_date: Start date in ISO 8601 format (e.g., '2024-01-01T00:00:00.000Z').
            to_date: End date in ISO 8601 format.
            mine: Only fetch transcripts you have access to (default: True).
            keyword: Search term to filter transcripts.
            tag_filter: Exact tag to filter by (e.g., "#nhk") - checks in title and summary.
            output_dir: Custom output directory (default: uses instance output_dir).
            
        Returns:
            Number of transcripts downloaded.
        """
        skip = 0
        total_downloaded = 0
        total_filtered = 0
        
        while True:
            variables = {
                "limit": self.batch_size,
                "skip": skip,
                "fromDate": from_date,
                "toDate": to_date,
                "mine": mine,
            }
            
            if keyword:
                variables["keyword"] = keyword
            
            print(
                f"Requesting transcripts: skip={skip}, limit={self.batch_size}"
                + (f", keyword='{keyword}'" if keyword else "")
            )
            data = self._run_query(self.TRANSCRIPTS_QUERY, variables)
            transcripts: List[Dict[str, Any]] = data.get("transcripts", [])
            
            if not transcripts:
                print("No more transcripts found.")
                break
            
            for t in transcripts:
                # Apply tag filter if specified
                if tag_filter:
                    title = t.get("title", "").lower()
                    summary_overview = (
                        t.get("summary", {}).get("overview", "").lower()
                        if t.get("summary") else ""
                    )
                    summary_keywords = (
                        " ".join(t.get("summary", {}).get("keywords", [])).lower()
                        if t.get("summary") else ""
                    )
                    
                    tag_lower = tag_filter.lower()
                    if (
                        tag_lower not in title
                        and tag_lower not in summary_overview
                        and tag_lower not in summary_keywords
                    ):
                        total_filtered += 1
                        continue
                
                path = self.save_transcript(t, output_dir)
                if os.path.exists(path) and skip == 0:
                    print(f"Skipping existing file: {path}")
                else:
                    print(f"Saved: {path}")
                total_downloaded += 1
            
            skip += len(transcripts)
            time.sleep(self.sleep_between_calls)
        
        print(f"Done. Total transcripts processed this run: {total_downloaded}")
        if tag_filter:
            print(
                f"Filtered out {total_filtered} transcripts that didn't match tag '{tag_filter}'"
            )
        
        return total_downloaded
