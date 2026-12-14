# Powering the Future

**Exploring Renewable Electricity Across Countries and Time**

An interactive Streamlit dashboard for the approved project question:

> How have renewable electricity generation and its share changed across countries,
> and how do country renewable electricity mixes differ?

The primary dataset is the supplied country CSV. The optional regional CSV remains a
separate dataset and is not appended to country observations.

## Run locally (Windows / VS Code)

1. Open this project folder in VS Code.
2. In the integrated PowerShell terminal, create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use the environment's interpreter directly:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

3. Install project dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the dashboard from the project root:

   ```powershell
   python -m streamlit run app.py
   ```

   Open the local URL Streamlit prints (normally `http://localhost:8501`).
   No paid API or internet access is required at application runtime.

5. Run the verification tests in another terminal:

   ```powershell
   python -m unittest -v
   ```

The two CSVs must remain in `data/` with their supplied names.

## Project files

- `app.py` — Streamlit storytelling dashboard and ten interactive views.
- `data_prep.py` — reusable data loading, validation, geography and view calculations.
- `tests.py` — automated tests using the real CSVs and targeted boundary cases.
- `.streamlit/config.toml` — light burgundy/ivory application theme, independent of the operating system's dark-mode preference.
- `data/` — the original downloaded CSVs; the app does not modify them.
- `report/` — project methodology, evaluation, sources, presentation plan, and report.
- `screenshots/` — full-resolution screenshots of the homepage, all ten views, and report evidence; see `screenshots/README.md`.

## Data and decisions

- Dataset: [Kaggle — Global Renewable Energy by Country (1900–2025)](https://www.kaggle.com/datasets/riyagarg0314/global-renewable-energy-by-country-1900-2025).
- Supporting field definitions: [Our World in Data energy documentation](https://github.com/owid/energy-data) and [codebook](https://github.com/owid/energy-data/blob/master/owid-energy-codebook.csv).
- Renewable electricity share is measured as a percent of total electricity generated; generation fields are TWh.
- GDP is documented as 2011 international dollars in the matching OWID codebook.
- The animated race ranks renewable-electricity share, not generation, and includes
  only countries with an observed value in every year of the selected interval.
- The technology fingerprint can show TWh or technology generation as a percentage
  of the source's total renewable generation. Missing component values remain missing.
- The transition-gap view combines a country-level share distribution, an observed/
  missing country-year matrix, and the separate source-reported regional series.
- Three duplicate column pairs were checked cell by cell and found identical. The loader only removes the repeated copies after checking equality.
- Blank values remain missing. No zeros are inserted, no values are interpolated, and no rows are deleted merely for missing unrelated fields.
- The regional data is not merged with country data. Regional labels can overlap and the file has no ISO country codes.
- Recent observations are uneven. The dashboard exposes selected-year coverage and warns that 2025 is sparse.
- The page uses a burgundy-and-ivory editorial design, a shared country exploration bar, ten linked chapter anchors, and a dark timeline view. The shared country feeds the share-trend and technology views; chapter-specific filters remain independent.
- The interactive 3D globe uses Natural Earth 1:50m country label points. It matches
  209 of 220 dataset ISO-3 entities; unmatched entities are omitted rather than assigned
  invented coordinates. Label points are representative map locations, not centroids.

See [methodology and workflow](report/methodology_and_workflow.md),
[evaluation and verification](report/evaluation_and_verification.md),
[references and data sources](report/references_and_data_sources.md), and the
[midterm report](report/midterm_report.md).

## Screenshots

The `screenshots/` folder contains genuine 1920 x 1080 captures from the running
application with representative data visible. `homepage.png` is the landing-page
capture; `view1.png` through `view10.png` show each visualization. Additional
evidence captures and their descriptions are listed in `screenshots/README.md`.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository's `main` branch.
3. Set the app entry point to `app.py`. The dependencies are declared in
   `requirements.txt`; the local CSV files and map-coordinate data are committed
   under `data/`.
4. Deploy and verify the resulting public URL, including the map, charts, and
   interactive controls.

## AI-use disclosure

AI assistance was used to help implement and document the data preparation, dashboard,
and tests. The student should review the code, run the app and tests, verify the data
interpretations, and understand the final submission before presenting it.
