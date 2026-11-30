
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.scraper import scrape_website
from app.exporter import export_csv, export_excel


BASE_DIR = Path(__file__).resolve().parent.parent

STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


app = FastAPI(
    title="Python Web Scraper API",
    description="Website data extraction dashboard",
    version="1.0.0"
)


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


templates = Jinja2Templates(
    directory=TEMPLATES_DIR
)


# Request models

class ScrapeRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)


class ExportRequest(BaseModel):
    data: dict


# Dashboard homepage

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# API health check

@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }


# Website scraping endpoint

@app.post("/scrape")
def scrape(request: ScrapeRequest):

    try:

        results = scrape_website(request.url)

        return {
            "success": True,
            "data": results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Unable to scrape the requested website."
        )


# CSV export endpoint

@app.post("/export/csv")
def download_csv(request: ExportRequest):

    try:

        file = export_csv(request.data)

        return StreamingResponse(
            file,
            media_type="text/csv",
            headers={
                "Content-Disposition":
                    'attachment; filename="scraped_data.csv"'
            }
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Could not generate CSV file."
        )


# Excel export endpoint

@app.post("/export/excel")
def download_excel(request: ExportRequest):

    try:

        file = export_excel(request.data)

        return StreamingResponse(
            file,
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            headers={
                "Content-Disposition":
                    'attachment; filename="scraped_data.xlsx"'
            }
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Could not generate Excel file."
        )
