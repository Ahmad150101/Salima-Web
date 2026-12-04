# Salima Web V3 — سليمة

Public bilingual catalog. Canonical domain: https://catalog.ahmad150.com.
Independent of all factory management systems. No database, authentication, or secrets.

## Local preview
Run `python -m http.server 8000` in this directory and open http://localhost:8000/.
Do not open via file://; assets use root-relative paths.

## Content and build
- `src/site.json`: production canonical domain.
- `src/products.json`: original catalog data, categories and brands.
- `build.py`: generates the complete static bilingual HTML catalog, sitemap, robots and Vercel redirects. Run `python build.py` after updating data or domain.
- `css/style.css`, `js/site.js`: design and interaction.
- `assets/`: original catalog artwork (web images optimized without changing packaging artwork), logo and PDF.
- No npm build required. Deploy as static HTML, not as Vite/React.

## Deployment to the same repository
Use a separate branch `redesign-v3` from current `main` of Ahmad150101/Salima-Web. Preserve current main and existing deployment until preview is approved. Copy this project into the repository root on that branch (review removed obsolete files first). Do not commit .env files or factory system files. Review `git diff --stat`, build and test; then commit/push branch and use preview deployment. Vercel framework preset Other, no build command, output root (or public static root according to host settings). After approval merge into main, assign catalog.ahmad150.com in hosting and add only the DNS record provided by host; do not change unrelated DNS. If the former public catalog domain is owned and active, configure permanent redirects to equivalent new URLs after checking ownership and mapping; do not redirect any factory domain.

## Google Search Console
1. Verify the exact public catalog domain or a domain property covering it, after deployment.
2. Check HTTP 200, valid HTTPS, public access, no `X-Robots-Tag: noindex` and matching canonical/hreflang on both languages.
3. Submit https://catalog.ahmad150.com/sitemap.xml.
4. Inspect /, /en/, /categories/tissues.html, /en/categories/tissues.html, and priority product pages. Request indexing for priority pages.
5. Monitor Page Indexing and Performance. Google determines ranking, titles and indexing independently.

## Limitations / approvals
- No live deployment, DNS, Google Search Console verification, or actual indexing has been performed.
- Contact details and product/brand claims must be verified by the company before public launch. No invented contact details, pricing, reviews, or health/hygiene claims. Placeholder product imagery retained as indicated in original data; replace it with official imagery if available.
- Static HTML chosen for direct crawlability, simplicity and no runtime rendering dependency; differs from the initial React/Vite proposal.
- Browser test report uses an offline inline-resource Playwright harness; this is not an HTTP hosting test. Local HTTP server testing was blocked by the environment. For repeat testing install playwright and beautifulsoup4 and Chromium; run `python test_browser.py` (adjust Chromium path if necessary).

## V3.1 product content review
- Arabic product and brand names localized; Al Bustan shown without AEROPLANE in visible names. English pages, legacy product IDs, search aliases and canonical URLs retained.
- Rewritten bilingual product descriptions in the catalog and detail pages, using existing specs only. No invented sizes or weights.
- Consistent ivory presentation and image sizing, without modifying product asset pixels. Some original image backgrounds differ; the corn illustration and shared bean photos still require approved replacement artwork.
