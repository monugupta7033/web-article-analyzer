# Text Analysis Project

A comprehensive text analysis system that performs web scraping, sentiment analysis, and text complexity analysis on articles.

## Project Overview

This project analyzes articles by:
- Scraping content from provided URLs
- Performing sentiment analysis using custom dictionaries
- Calculating text complexity metrics
- Generating comprehensive analysis reports

## Project Structure

```
├── Inputs/
│   ├── StopWords/           # Stopword files for text preprocessing
│   ├── MasterDictionary/    # Positive and negative word dictionaries
│   ├── Input.xlsx          # Main input data with URLs
│   ├── Output Data Structure.xlsx  # Expected output format
│   ├── Objective.docx      # Project objectives
│   └── Text Analysis.docx  # Analysis requirements
├── Documentation/
│   ├── Documentation.pdf   # Project documentation
│   └── jupyter_analysis.pdf # Jupyter notebook analysis
├── main.py                 # Main script for text analysis
├── Text_analysis.ipynb     # Jupyter notebook for analysis
└── text_analysis_results.csv # Analysis results
```

## Requirements

- Python 3.x
- Required Python packages:
  - pandas
  - beautifulsoup4
  - nltk
  - requests
  - chardet
  - openpyxl

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd [repository-name]
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Download NLTK data:
```python
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
```

## Usage

1. Prepare your input data in `Inputs/Input.xlsx` with the following columns:
   - URL_ID
   - URL

2. Run the main script:
```bash
python main.py
```

3. The script will:
   - Scrape articles from provided URLs
   - Process and analyze the text
   - Generate results in `text_analysis_results.csv`

## Features

- Parallel URL processing for efficient scraping
- Custom stopword handling
- Sentiment analysis using positive/negative dictionaries
- Text complexity metrics calculation
- Comprehensive error handling and progress tracking

## Output

The analysis generates a CSV file containing:
- Text complexity metrics
- Sentiment analysis scores
- Article statistics
- Other relevant metrics

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- NLTK for natural language processing capabilities
- BeautifulSoup for web scraping
- Pandas for data manipulation 