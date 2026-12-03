# Python Web Scraper.

A simple web-based application built with Python that extracts useful information from websites and allows users to export the results.

## Features

- Enter a website URL to scrape.
- Extract website titles.
- Extract headings (H1, H2, H3).
- Extract paragraphs.
- Extract website links.
- Extract image URLs and alt text.
- View extraction statistics.
- Export extracted data to CSV and Excel.

## Technologies Used

- **Python** – Main programming language
- **FastAPI** – Backend API
- **BeautifulSoup** – HTML parsing and data extraction
- **Requests** – Fetching website content
- **HTML, CSS & JavaScript** – Frontend dashboard
- **OpenPyXL** – Excel export

## Project Structure

```text
Python-Web-Scraper/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── scraper.py
│   └── exporter.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── exports/
├── requirements.txt
└── README.md
```

## Installation.

**1. Clone the repository**

```bash
git clone https://github.com/Diddie029/Python-Web-Scraper.git
```

**2. Navigate into the project folder**

```bash
cd Python-Web-Scraper
```

**3. Create a virtual environment**

```bash
python -m venv venv
```

**4. Activate the virtual environment**

Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

## Running the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

Open your browser and visit:

**Dashboard:** http://127.0.0.1:8000

**API Documentation:** http://127.0.0.1:8000/docs

## How to Use

1. Open the dashboard.
2. Enter a publicly accessible website URL.
3. Click **Scrape Website**.
4. View the extracted headings, paragraphs, links and images.
5. Export the results to CSV or Excel.

## Important Notes

- Only HTTP and HTTPS URLs are supported.
- The application is designed for publicly accessible webpages.
- Some websites may restrict automated requests.
- The scraper currently extracts HTML content and does not execute JavaScript.

## Future Improvements

- Scraping history.
- Support for JavaScript-rendered websites.
- More export formats.
- Improved data filtering and search.
- Dashboard analytics.

## Author

**Diddie**

GitHub: [@Diddie029](https://github.com/Diddie029)

---

Built with Python, FastAPI and BeautifulSoup.
