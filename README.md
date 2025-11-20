# Fireflies Downloader

A Python package to bulk download meeting transcripts from [Fireflies.ai](https://fireflies.ai) using their GraphQL API.

## Features

- 📥 Batch download meeting transcripts as JSON files
- 🔍 Filter by keyword, date range, or tags
- 🚀 CLI tool for easy usage
- 📦 Installable Python package
- 🔄 Skip existing files automatically

## Installation

```bash
pip install fireflies-downloader
```

Or install from source:

```bash
git clone https://github.com/tomrantala/fireflies-downloader.git
cd fireflies-downloader
pip install -e .
```

## Setup

1. Get your Fireflies API key from **Settings → Developer** or **API** in Fireflies.

2. Set the API key as an environment variable:

```bash
export FIREFLIES_API_KEY="your_api_key_here"
```

## Usage

### Command Line

Download all your transcripts:

```bash
fireflies-download
```

Download transcripts with a keyword filter:

```bash
fireflies-download --keyword "nhk" --output-dir transcripts_nhk
```

Download transcripts from a date range:

```bash
fireflies-download --from-date "2024-01-01T00:00:00.000Z" --to-date "2024-12-31T23:59:59.999Z"
```

Filter by tag (client-side filtering):

```bash
fireflies-download --keyword "nhk" --tag-filter "#nhk"
```

### Python API

```python
from fireflies_downloader import FirefliesDownloader

# Initialize downloader
downloader = FirefliesDownloader(
    api_key="your_api_key_here",  # or set FIREFLIES_API_KEY env var
    output_dir="transcripts"
)

# Download all transcripts
downloader.fetch_and_save_transcripts()

# Download with filters
downloader.fetch_and_save_transcripts(
    keyword="nhk",
    output_dir="transcripts_nhk"
)

# Download date range
downloader.fetch_and_save_transcripts(
    from_date="2024-01-01T00:00:00.000Z",
    to_date="2024-12-31T23:59:59.999Z"
)
```

## CLI Options

```
--api-key          Fireflies API key (or set FIREFLIES_API_KEY env var)
--output-dir       Directory to save transcripts (default: transcripts)
--from-date        Start date in ISO 8601 format
--to-date          End date in ISO 8601 format
--keyword          Search term to filter transcripts
--tag-filter       Exact tag to filter by (e.g., '#nhk')
--batch-size       Number of transcripts per request (default: 50)
--sleep            Seconds to sleep between API calls (default: 0.3)
--all              Fetch all transcripts (not just yours)
```

## Output Format

Each transcript is saved as a JSON file with the following naming pattern:

```
YYYY-MM-DD_Meeting_Title.json
```

The JSON file contains:
- Meeting metadata (id, title, date, duration)
- Summary (overview, action items, keywords, topics)
- Full transcript with sentences (speaker, text, timestamps)
- Participants and Fireflies users

## Notes

- The script automatically skips existing files, so you can re-run it safely
- The Fireflies API doesn't expose tags directly, so tag filtering is done client-side by checking title and summary fields
- Default batch size is 50 (Fireflies API maximum)
- A small sleep between API calls (0.3s) is included to be gentle on the API

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

