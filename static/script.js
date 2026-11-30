
let scrapedData = null;

// Start scraping
async function scrapeWebsite() {
    const urlInput = document.getElementById("websiteUrl");
    const scrapeBtn = document.getElementById("scrapeBtn");
    const loading = document.getElementById("loading");
    const errorMessage = document.getElementById("errorMessage");
    const results = document.getElementById("results");

    const url = urlInput.value.trim();

    errorMessage.classList.add("hidden");
    results.classList.add("hidden");

    if (!url) {
        showError("Please enter a website URL.");
        return;
    }

    try {
        const parsed = new URL(url);

        if (!["http:", "https:"].includes(parsed.protocol)) {
            showError("Only HTTP and HTTPS URLs are supported.");
            return;
        }
    } catch {
        showError("Please enter a valid website URL.");
        return;
    }

    // Show loading
    scrapeBtn.disabled = true;
    loading.classList.remove("hidden");
    document.getElementById("buttonText").textContent = "Scraping...";

    try {
        const response = await fetch("/scrape", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Scraping failed.");
        }

        scrapedData = result.data;

        displayResults(scrapedData);

    } catch (error) {
        showError(error.message || "Something went wrong.");
    } finally {
        scrapeBtn.disabled = false;
        loading.classList.add("hidden");
        document.getElementById("buttonText").textContent = "⌕ Scrape Website";
    }
}


// Display scraped information
function displayResults(data) {

    document.getElementById("websiteTitle").textContent = data.title;
    document.getElementById("websiteUrlDisplay").textContent = data.url;

    document.getElementById("headingCount").textContent =
        data.statistics.headings;

    document.getElementById("paragraphCount").textContent =
        data.statistics.paragraphs;

    document.getElementById("linkCount").textContent =
        data.statistics.links;

    document.getElementById("imageCount").textContent =
        data.statistics.images;

    const total =
        data.headings.length +
        data.paragraphs.length +
        data.links.length +
        data.images.length;

    document.getElementById("totalItems").textContent =
        `${total} displayed items`;

    document.getElementById("results").classList.remove("hidden");

    // Display headings by default
    showTab("headings");

    document.getElementById("results").scrollIntoView({
        behavior: "smooth"
    });
}


// Display content based on selected tab
function showTab(tabName) {

    if (!scrapedData) return;

    const content = document.getElementById("tabContent");
    content.replaceChildren();

    document.querySelectorAll(".tab").forEach(tab => {
        tab.classList.toggle(
            "active",
            tab.dataset.tab === tabName
        );
    });

    const items = scrapedData[tabName];

    if (!items || items.length === 0) {
        const empty = document.createElement("p");
        empty.className = "empty-state";
        empty.textContent = "No information found in this section.";
        content.appendChild(empty);
        return;
    }

    items.forEach(item => {

        const card = document.createElement("div");
        card.className = "result-item";

        if (tabName === "headings") {

            card.textContent =
                `${item.tag.toUpperCase()} — ${item.text}`;

        } else if (tabName === "paragraphs") {

            card.textContent = item;

        } else if (tabName === "links") {

            const label = document.createElement("p");
            label.textContent = item.text || "Unnamed link";

            const link = document.createElement("a");
            link.textContent = item.url;
            link.href = safeWebURL(item.url) || "#";
            link.target = "_blank";
            link.rel = "noopener noreferrer";

            card.append(label, link);

        } else if (tabName === "images") {

            const label = document.createElement("p");
            label.textContent = item.alt || "Image";

            const link = document.createElement("a");
            link.textContent = item.url;
            link.href = safeWebURL(item.url) || "#";
            link.target = "_blank";
            link.rel = "noopener noreferrer";

            card.append(label, link);

        }

        content.appendChild(card);
    });
}


// Allow only HTTP and HTTPS links
function safeWebURL(value) {
    try {
        const url = new URL(value);

        if (url.protocol === "http:" || url.protocol === "https:") {
            return url.href;
        }
    } catch {
        return null;
    }

    return null;
}


// Display errors
function showError(message) {
    const error = document.getElementById("errorMessage");

    error.textContent = message;
    error.classList.remove("hidden");
}


// Tab click events
document.querySelectorAll(".tab").forEach(tab => {

    tab.addEventListener("click", () => {
        showTab(tab.dataset.tab);
    });

});

async function downloadFile(format) {

    if (!scrapedData) {
        alert("Please scrape a website first.");
        return;
    }

    const endpoint = format === "csv"
        ? "/export/csv"
        : "/export/excel";

    const filename = format === "csv"
        ? "scraped_data.csv"
        : "scraped_data.xlsx";

    try {

        const response = await fetch(endpoint, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                data: scrapedData
            })
        });

        if (!response.ok) {
            const error = await response.json();

            throw new Error(
                error.detail || "Export failed."
            );
        }

        const blob = await response.blob();

        const downloadUrl = window.URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = downloadUrl;
        link.download = filename;

        document.body.appendChild(link);

        link.click();

        link.remove();

        window.URL.revokeObjectURL(downloadUrl);

    } catch (error) {

        alert("Download failed: " + error.message);

    }
}
