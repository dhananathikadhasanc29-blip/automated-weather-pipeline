\# Automated Weather Data Pipeline



A production-style data engineering project: it pulls live weather data from an API, cleans it, loads it into MySQL, and runs automatically every day.



\## What it does

\- \*\*Extract:\*\* calls the Open-Meteo API for 5 Tamil Nadu cities (7-day forecast)

\- \*\*Transform:\*\* builds a clean table and adds an average temperature column

\- \*\*Load:\*\* upserts into MySQL (new days are added, existing days are updated, no duplicates)

\- \*\*Logging:\*\* every run is written to pipeline.log

\- \*\*Error handling:\*\* failures are logged and the run exits with an error code

\- \*\*Scheduling:\*\* Windows Task Scheduler runs the pipeline daily at 8:00 AM



\## Files

\- pipeline.py: extract, transform and load functions plus logging

\- run\_pipeline.bat: the script Windows Task Scheduler runs



\## How to run

pip install requests pandas sqlalchemy pymysql

Set the MYSQL\_PASSWORD environment variable, then run:

python pipeline.py



The password is read from an environment variable. It is never saved in the code.



\## Tools

Python, Requests, Pandas, MySQL, SQLAlchemy, Logging, Windows Task Scheduler

