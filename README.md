# EPFL Events Scraper

A Python web scraper that extracts event information from the EPFL Memento website and saves it to a CSV file for analysis.

## Description

This script automatically scrapes event data from [EPFL's Memento website](https://memento.epfl.ch/epfl/), extracting information across multiple pages and organizing it into a structured CSV format. It's designed to be robust with retry mechanisms and respectful of server resources.

## Features

- **Multi-page scraping**: Automatically navigates through 16 pages of events
- **Robust error handling**: Implements retry logic with exponential backoff
- **Rate limiting**: Includes delays between requests to avoid overloading the server
- **Data extraction**: Captures the following event details:
  - Event title
  - Date
  - Start time
  - End time
  - Location
  - Category
- **CSV export**: Saves all data in a structured CSV file with UTF-8 encoding

## Requirements

- Python 3.x
- Required libraries:
  ```
  requests
  beautifulsoup4
  ```

## Installation

1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd Scraping
   ```

2. Install dependencies:
   ```bash
   pip install requests beautifulsoup4
   ```

## Usage

Run the script from the command line:

```bash
python scraping_epfl.py
```

The script will:
1. Connect to each page of the EPFL Memento website
2. Extract event information from each page
3. Save all data to `epfl_events.csv` in the same directory

## Output

The script generates a CSV file (`epfl_events.csv`) with the following columns:

| Column | Description |
|--------|-------------|
| Evenement | Event title |
| Date | Event date |
| Heure_debut | Start time |
| Heure_fin | End time |
| Lieu | Location |
| Categorie | Event category |

## Implementation Details

### Error Handling
- **Retry mechanism**: Attempts each page up to 3 times with exponential backoff (2s, 4s, 8s)
- **Timeout protection**: 10-second timeout on HTTP requests
- **Graceful degradation**: Continues to next page if one fails

### Respectful Scraping
- **User-Agent header**: Identifies as a modern browser to avoid blocks
- **Rate limiting**: 1-second delay between page requests
- **Exponential backoff**: Increases delay between retries to reduce server load

### Data Processing
- **HTML parsing**: Uses BeautifulSoup4 to extract structured data
- **Text cleaning**: Strips whitespace and removes label prefixes
- **Missing data handling**: Sets "Non trouvé" (Not found) for missing fields

## Technical Notes

- The script is heavily commented in French for educational purposes
- Uses CSS selectors identified through browser inspection tools
- Saves output in the same directory as the script for portability

## Limitations

- Currently configured for 16 pages (hardcoded range)
- Requires stable internet connection
- Dependent on EPFL website structure remaining consistent

## Future Improvements

- Dynamic page count detection
- Command-line arguments for configuration
- Progress bar for better user feedback
- Support for filtering by date or category
- Database export option

## License

This project is for educational purposes. Please respect EPFL's robots.txt and terms of service when scraping their website.

## Author

Created as part of ECE B3 Python coursework.

## Disclaimer

This scraper is intended for educational and personal use only. Always ensure you have permission to scrape a website and comply with its terms of service and robots.txt file.
