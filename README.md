# eBay Manga Tracker
An automated web scraper that monitors eBay's manga listings and sends email notifications when target manga titles are found.

## Features

- **Automated Scraping**: Continuously monitors eBay manga listings
- **Smart Duplicate Detection**: Tracks previously seen items to avoid redundant processing
- **Target Matching**: Compares scraped listings against your target manga list
- **Email Notifications**: Sends consolidated email alerts when matches are found
- **Rate Limiting Protection**: Built-in retry logic and random delays to avoid detection
- **Session Persistence**: Maintains scraping history across runs

## Prerequisites

- Python 3.7+
- Gmail account with App Password enabled ([How to generate](https://support.google.com/accounts/answer/185833))

## Installation

1. Clone the repository:
```bash
git clone 
cd eBay_book_delta_scraper
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install beautifulsoup4 requests pyinstaller
```

## Configuration

### 1. Email Setup

Edit the `send_email()` function in `main.py`:
```python
sender_email = "your_email@gmail.com"
app_password = "your_app_password_here"
```

Update recipient email in `main()`:
```python
send_email("New Manga Matches!", email_body, "recipient@gmail.com")
```

### 2. Target Manga List

Create a `mangas.txt` file in the project root with the following format:
```
Manga Title|Author Name|ISBN|Category
One Piece|Eiichiro Oda|9781421500546|Shonen
Berserk|Kentaro Miura|9781593070205|Seinen
```

**Format Rules:**
- One manga per line
- Fields separated by pipe character (`|`)
- Required fields: name, author, isbn, category
- Encoding: UTF-8

## Usage

### Basic Run
```bash
python main.py
```

### How It Works

1. **Scraping**: Fetches up to 10 pages of eBay manga listings (configurable via `max_page`)
2. **Filtering**: Skips previously seen items using persistent storage
3. **Matching**: Compares new items against your target list (case-insensitive partial matching)
4. **Notification**: Sends a single consolidated email with all matches found
5. **Storage**: Updates tracking files for future runs

### Configuration Options

Edit `main()` function parameters:
```python
page_num = 1          # Starting page
max_page = 10         # Maximum pages to scrape
overlap_ratio = 0.8   # Stop threshold (80% duplicate items)
```

## Output Files

The scraper creates several tracking files:

- `seen_items`: JSON list of previously processed item IDs
- `raw_scraped_books`: Complete history of all scraped items
- `matches_file`: Log of all potential matches found

## Customization

### Search Parameters

Modify `build_url()` to change search criteria:
```python
def build_url(page_num):
    base = "https://www.ebay.com/b/Manga-Asian-Comics/33346/bn_7117708263"
    params = "_sop=10&mag=1&rt=nc"  # _sop=10: Newly listed
    return f"{base}?_pgn={page_num}&{params}"
```

### Matching Logic

Adjust `potential_matches()` for stricter/looser matching:
```python
# Current: Partial match (case-insensitive)
if manga_name in scraped_book_name or scraped_book_name in manga_name:
    # Match found
```

## Building Executable

To create a standalone executable:
```bash
pip install pyinstaller
pyinstaller --onefile --add-data "mangas.txt:." main.py
```

The `resource_path()` function handles file paths for both script and executable modes.

## Error Handling

The scraper includes robust error handling:

- **Network Issues**: Automatic retries with exponential backoff
- **Rate Limiting**: Random delays between requests (4-10 seconds)
- **Parsing Errors**: Graceful continuation on individual item failures
- **Email Failures**: Logged but doesn't interrupt scraping

## Logging

Monitor execution with built-in log levels:

- `[INFO]`: Normal operation events
- `[WARNING]`: Recoverable issues
- `[ERROR]`: Critical failures
- `[DEBUG]`: Detailed matching information (if enabled)

## Legal & Ethical Considerations

- **Terms of Service**: Ensure compliance with eBay's ToS
- **Rate Limiting**: Built-in delays prevent server overload
- **Personal Use**: Intended for individual monitoring, not commercial scraping
- **Robots.txt**: Respect eBay's robots.txt guidelines

## Troubleshooting

### No Matches Found
- Verify `mangas.txt` format is correct
- Check that manga names match eBay listing titles closely
- Enable debug logging in `potential_matches()` to see comparison details

### Email Not Sending
- Verify Gmail App Password is correct
- Check that "Less secure app access" is enabled (if using older Gmail settings)
- Confirm recipient email address is valid

### Connection Errors
- Check internet connectivity
- Try reducing `max_page` to limit request volume
- Increase delay between requests in `main()`

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Submit a pull request

## License

This project is licensed under the MIT License

## Disclaimer

This tool is for educational and personal use only. Users are responsible for ensuring their usage complies with eBay's Terms of Service and applicable laws.

