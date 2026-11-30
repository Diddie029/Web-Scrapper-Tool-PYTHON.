
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import socket
import ipaddress


def validate_url(url):
    """Validate URL and prevent access to private/internal networks."""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid URL.")

    hostname = parsed.hostname

    if hostname.lower() == "localhost":
        raise ValueError("Localhost URLs are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname, None, type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Could not resolve website address.")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError("Private or restricted IP addresses are not allowed.")

    except socket.gaierror:
        raise ValueError("Could not resolve website address.")

    return url


def scrape_website(url):
    """Download and extract information from a webpage."""

    validate_url(url)

    headers = {
        "User-Agent": "PythonWebScraper/1.0"
    }

    with requests.Session() as session:
        session.trust_env = False

        response = session.get(
            url,
            headers=headers,
            timeout=(5, 15),
            allow_redirects=False,
            stream=True
        )

        if 300 <= response.status_code < 400:
            raise ValueError("Redirects are not supported in this version.")

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            raise ValueError("The URL does not point to an HTML webpage.")

        content_length = response.headers.get("Content-Length")

        if content_length and int(content_length) > 2_000_000:
            raise ValueError("Website HTML exceeds the 2 MB limit.")

        chunks = []
        total_size = 0

        for chunk in response.iter_content(chunk_size=8192):
            if not chunk:
                continue

            total_size += len(chunk)

            if total_size > 2_000_000:
                raise ValueError("Website HTML exceeds the 2 MB limit.")

            chunks.append(chunk)

        html = b"".join(chunks)

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        # Remove unnecessary elements
        for element in soup(["script", "style", "noscript"]):
            element.decompose()

        # Extract website title
        title = (
            soup.title.get_text(strip=True)
            if soup.title else "No title found"
        )

        # Extract headings
        headings = []

        for tag in ["h1", "h2", "h3"]:
            for heading in soup.find_all(tag):
                headings.append({
                    "tag": tag,
                    "text": heading.get_text(" ", strip=True)
                })

        # Extract paragraphs
        paragraphs = [
            p.get_text(" ", strip=True)
            for p in soup.find_all("p")
            if p.get_text(strip=True)
        ]

        # Extract links
        links = []

        for link in soup.find_all("a", href=True):
            links.append({
                "text": link.get_text(" ", strip=True),
                "url": urljoin(response.url, link["href"])
            })

        # Extract images
        images = []

        for img in soup.find_all("img", src=True):
            images.append({
                "alt": img.get("alt", ""),
                "url": urljoin(response.url, img["src"])
            })

        return {
            "url": url,
            "title": title,
            "headings": headings[:100],
            "paragraphs": paragraphs[:100],
            "links": links[:100],
            "images": images[:100],
            "statistics": {
                "headings": len(headings),
                "paragraphs": len(paragraphs),
                "links": len(links),
                "images": len(images)
            }
        }
