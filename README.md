# 📚 CBSE PYQ — Past Year Papers & Marking Schemes

> Automated scraping, organization, and interactive web archive viewer for CBSE Class 10 and 12 past year question papers and official marking schemes.

[![Next.js](https://img.shields.io/badge/Next.js-16.2.7-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2.4-blue?style=for-the-badge&logo=react)](https://react.dev/)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![Lucide Icons](https://img.shields.io/badge/Lucide-Icons-orange?style=for-the-badge&logo=lucide)](https://lucide.dev/)
[![Maintenance](https://img.shields.io/badge/Status-Maintained-success?style=for-the-badge)]()

---

## 📖 Overview

**CBSE PYQ** is a specialized archival platform and web viewer engineered to simplify access to CBSE Board past year examination papers. It features a suite of Python scraping scripts that crawl the official CBSE portal, extract subject-wise question papers (QP) and marking schemes (MS), and normalize directory structures. 

The accompanying client-side Next.js web application provides an intuitive explorer interface featuring side-by-side split comparison of questions against marking schemes, in-browser PDF preview via Mozilla PDF.js, full-text instant search across years, and responsive dark/light theme support.

---

## ✨ Features

- **Automated Web Scrapers**: Python scripts utilizing `requests` and `BeautifulSoup4` to download, filter (excluding compartmental/duplicate variants), and organize Class 10 & 12 question papers and marking schemes from `cbse.gov.in`.
- **Side-by-Side Split View**: Compare question papers directly alongside official marking schemes in synchronized columns (`.split-header.qp` and `.split-header.ms`).
- **Interactive PDF Viewer**: Embedded modal preview utilizing Mozilla's PDF.js viewer iframe for zero-download instant document inspection.
- **Dynamic File Cataloging**: Node.js indexer (`scripts/generate-index.js`) that automatically traverses the public asset tree and generates `file-index.json` with file sizes and relative paths.
- **Instant Search & Filtering**: Real-time multi-attribute search across subjects, years (e.g., "Science 2019"), and paper types.
- **View Customization**: Toggle between Grid and List views with persistence stored in `localStorage`.
- **Theme Support**: Seamless Dark Mode and Light Mode switching with local preference persistence.
- **Static Export**: Configured with `output: "export"` in `next.config.mjs` for lightning-fast edge delivery or static hosting via `serve`.

---

## 🛠️ Tech Stack

### Web Application
- **Framework**: Next.js 16.2.7 (Static App Router)
- **UI Library**: React 19.2.4 & React DOM
- **Icons**: Lucide React 1.17.0
- **PDF Rendering**: Mozilla PDF.js (CDN-integrated iframe viewer)
- **Static Server**: `serve` 14.2.6

### Scrapers & Pipeline
- **Scripting**: Python 3.x
- **Parsing**: BeautifulSoup4, urllib3, requests
- **Automation / Scraping**: Puppeteer 25.2.1 (web crawler integration)
- **Archive Extraction**: `extract_rar.py` / Python archive utilities

---

## 🚀 Getting Started

### Prerequisites
- **Node.js**: v18.0.0 or higher
- **npm** or **bun** / **yarn**
- **Python**: 3.8+ (required only if running scraping scripts)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/AryansDevStudios/CBSE_PYQ.git
   cd CBSE_PYQ
   ```

2. **Install web dependencies**:
   ```bash
   npm install
   ```

3. **Install Python scraper dependencies** *(optional, for scraping fresh papers)*:
   ```bash
   pip install requests beautifulsoup4 urllib3
   ```

### Scraping & Indexing

To fetch the latest papers and update the web catalog:

```bash
# Run the scraper for Class 10 papers
python download_class10_pyqs.py

# Run the scraper for marking schemes
python download_class10_ms.py

# Re-index all PDFs in public/ into public/file-index.json
node scripts/generate-index.js
```

### Running the Web Application

- **Development server**:
  ```bash
  npm run dev
  ```
  Open [http://localhost:3000](http://localhost:3000) in your browser.

- **Static build and production serve**:
  ```bash
  npm run build
  npm start
  ```

---

## 📁 Project Structure

```plaintext
CBSE_PYQ/
├── download_class10_pyqs.py     # Class 10 question papers scraper
├── download_class10_ms.py       # Class 10 marking schemes scraper
├── download_archived_pyqs.py    # Historical archive papers collector
├── download_archived_ms.py      # Historical archive marking schemes collector
├── download_it.py               # Information Technology paper collector
├── extract_pyqs.py              # Archive unzipping and normalization
├── next.config.mjs              # Next.js static export configuration
├── package.json                 # Project dependencies & scripts
├── public/                      # Static PDF storage directory
│   ├── file-index.json          # Scanned JSON catalog of all PDFs
│   ├── Mathematics/             # Subject paper repositories
│   └── Science/
├── scripts/
│   └── generate-index.js        # Public folder scanner and JSON generator
└── src/
    └── app/
        ├── layout.jsx           # Root layout with theme provider
        ├── page.jsx             # Main dashboard, search & split viewer
        └── globals.css          # Styling rules & split-view layout
```

---

## 🤝 Contributing

Contributions to expand scrapers, add missing examination years, or refine the viewer UI are welcome!
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AddYear2025`)
3. Commit your Changes (`git commit -m 'Add 2025 question papers'`)
4. Push to the Branch (`git push origin feature/AddYear2025`)
5. Open a Pull Request

---

## 📄 License

This repository is maintained for educational and archival purposes. Examination question papers and marking schemes are the copyright of the Central Board of Secondary Education (CBSE), India. Source code is released under the [MIT License](LICENSE).
