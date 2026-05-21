# 💰 Financial Intelligence: Resilient Crypto Extractor

## Overview
An automated, fault-tolerant Python ETL pipeline engineered to extract live cryptocurrency market data, handle API rate limits, and inject clean financial metrics into a MySQL database.

## Architecture & Tech Stack
* **Language:** Python 3
* **Libraries:** `pandas`, `requests`, `mysql-connector-python`, `python-dotenv`, `schedule`
* **Database:** MySQL
* **Concepts:** Exponential Backoff, Try/Except 'Blast Shield' Architecture, Automated Task Scheduling.

## The Pipeline Process (STAR Method)
* **Situation:** Financial API endpoints (like CoinGecko) are highly volatile, strictly rate-limited, and prone to server-side crashes (500/502 errors).
* **Task:** Build a resilient extraction engine that can pull live market caps and discounted prices without fatal crashes.
* **Action:** Engineered a robust 'While Loop' architecture featuring exponential backoff. If the server crashes, the script automatically pauses and retries. Utilized Pandas for rapid data transformation and `mysql.connector` for database injection.
* **Result:** Successfully automated the reliable extraction of crypto assets into the `Financial_Intelligence` database, ready for real-time dashboarding.