# NRI Panchang for cities outside India (USA, Canada, UK, Europe, Australia, Gulf, Singapore, Malaysia)

Static site with a daily panchang, festival dates and Ekadashi dates calculated for each city's local sunrise.

- `engine/panchang.py`: tithi, nakshatra, yoga, karana, sunrise/sunset, rahu kalam (Swiss Ephemeris, Lahiri ayanamsa, amanta months)
- `engine/daily.py`: Durmuhurtham, Varjyam, Amrita Kalam and Lagnam (`tools/check_daily.py` compares them with Drik Panchang)
- `engine/ceremonies.py`: muhurat dates for weddings, housewarmings and six other ceremonies (`tools/check_ceremonies.py` compares them with published lists)
- `engine/festivals.py`: festival and Ekadashi rules (Smarta)
- `engine/cities.py`: city list
- `engine/lang.py`: languages. English is the default at `/`; the others live under `/telugu/`, `/hindi/`, `/tamil/` and so on
- `engine/priests.py`: opt-in priest listing, read at build time from a published CSV (`PRIESTS_FORM`, `PRIESTS_CSV` in `build.py`)
- `kundli/`: the 3D birth chart page, worked out in the browser (`npm install && npm run build` there writes `static/kundli/*.js`; `npm test` compares it with the Swiss Ephemeris). `engine/kundli.py` holds its names in each language and the deities of the 27 stars
- `engine/navagraha.py`: the nine grahas page, with the sources of each fact
- `build.py`: generates `site/` (HTML, per-city JSON, .ics feeds, sitemap)

Build locally:

```
pip install -r requirements.txt
python build.py
```

Deployed to GitHub Pages by `.github/workflows/pages.yml` on every push to `main` and monthly.
Set `BASE_URL` and `BASE_PATH` (empty for a custom domain) when building for another host.

## Accuracy checks

2027 results were compared with Drik Panchang for Dallas and San Jose: daily timings within a minute, all 25 Ekadashi dates, and the 13 Telugu festivals Drik Panchang lists for Dallas.

## License

GNU AGPL-3.0, because the site uses the Swiss Ephemeris under its AGPL license.
