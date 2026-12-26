# Electric Vehicle Sales Analysis

**Live demo:** https://sanath-ev-analysis.streamlit.app (the first visit may be slow while the app wakes up)

## Overview
This project explores data about the electric vehicles (EVs) registered in Washington State, USA, using Python. It focuses on identifying adoption trends, geographic distribution, and popular vehicles through exploratory data analysis and visualization.

## Features
- Data cleaning and preprocessing
- Exploratory Data Analysis (EDA)
- EV adoption trend analysis
- Geographic distribution analysis
- Vehicle type comparison
- Forecast, compared with newer official data
- Data visualizations
- Interactive dashboard with filters

## Technologies Used
- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- Jupyter Notebook
- Streamlit and Altair

## Dataset
[Electric Vehicle Population Data](https://data.wa.gov/d/f6w7-q2d2) by the Washington State Department of Licensing, in the version of early 2024 with 177,866 vehicles. It is available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). `Electric_Vehicle_Population_Data.zip` contains the unchanged data.

The data lists the vehicles registered at one point in time. It does not contain sales or registration dates, so trends are shown by model year.

## How to Run
Dashboard:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Notebook with the full analysis:
```bash
pip install -r requirements-notebook.txt
jupyter notebook Analysis.ipynb
```

## Results
- **Growth:** 57,519 vehicles are of model year 2023, about four times as many as of 2018 (14,286).
- **Location:** King County has 52% of the EVs, and Seattle has more than three times as many as any other city.
- **Vehicle types:** 78% are fully electric and 22% are plug-in hybrids.
- **Manufacturers:** Tesla has 45% of the vehicles, followed by Nissan and Chevrolet with 8% each.
- **Electric range:** the average is 196 miles for fully electric vehicles and 31 miles for plug-in hybrids. The range is unknown for 52% of the vehicles, which are left out.
- **Forecast:** continuing the past growth predicted 76,000 to 79,000 vehicles for model year 2024. Official data of December 2026 shows only 49,871, so simple growth curves were not a reliable forecast.

## Author
Sanath Shetty
