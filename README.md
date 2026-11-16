\# Database Quality Investigator



A Python and MySQL-based project for investigating database quality issues and identifying unusual database activity using machine learning.



\## Project Overview



Database Quality Investigator analyzes database records to identify data quality problems and investigate potentially unusual database activity.



The project combines data profiling, data cleaning, audit logging, and machine learning-based anomaly detection.



\## Key Features



\### 1. Database Connection

\- Connects Python applications to MySQL.

\- Uses SQLAlchemy for database operations.

\- Loads database configuration from environment variables.



\### 2. Data Profiling

\- Analyzes database records and columns.

\- Identifies missing values.

\- Detects duplicate records.

\- Reports column data types.



\### 3. Data Quality Detection

\- Identifies missing student information.

\- Detects duplicate student IDs.

\- Checks invalid email addresses.

\- Identifies suspicious age values.



\### 4. Audit Logging

\- Records database activities.

\- Captures usernames, IP addresses, actions, and timestamps.

\- Classifies records as REAL or TEST.



\### 5. Data Preprocessing

\- Cleans audit log data.

\- Handles duplicate records and missing values.

\- Extracts time-based features.

\- Preserves record source information.



\### 6. Security Anomaly Detection

\- Identifies high-impact database actions.

\- Analyzes activity by username and IP address.

\- Uses Isolation Forest to flag unusual activity.

\- Generates security investigation reports.



\## Technologies Used



\- Python

\- MySQL

\- Pandas

\- SQLAlchemy

\- Scikit-learn

\- Isolation Forest

\- PyMySQL

\- Python-dotenv



\## Project Structure



```text

DatabaseQualityInvestigator/

│

├── database/

│   ├── \_\_init\_\_.py

│   └── audit\_logger.py

│

├── preprocessing/

│   └── data\_cleaning.py

│

├── data/

│   ├── processed/

│   └── reports/

│

├── db\_connection.py

├── profiling.py

├── detection.py

├── recommendations.py

├── .env

└── .gitignore

```



\## Installation



1\. Clone or download the project.

2\. Open the project folder in a terminal.

3\. Create and activate a virtual environment.



```bash

python -m venv .venv

```



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



4\. Install the required packages.



```bash

pip install pandas sqlalchemy pymysql python-dotenv scikit-learn

```



5\. Configure your MySQL database credentials in a `.env` file.



Example:



```text

DB\_USER=your\_username

DB\_PASSWORD=your\_password

DB\_HOST=localhost

DB\_NAME=your\_database

DB\_PORT=3306

```



Use your actual database credentials. Never upload `.env` to GitHub.



\## Running the Project



Run the following modules from the project root:



```bash

python profiling.py

```



```bash

python recommendations.py

```



```bash

python -m database.audit\_logger

```



```bash

python -m preprocessing.data\_cleaning

```



```bash

python detection.py

```



Note: Running the audit logger's sample script inserts additional TEST records.



\## Investigation Reports



The security investigation report is generated at:



```text

data/reports/security\_investigation\_report.csv

```



The report includes anomaly status, anomaly scores, activity details, and record source information.



\## Record Classification



| Source | Description |

|---|---|

| REAL | Normal audit records |

| TEST | Simulated records created for testing |



\## Machine Learning



The project uses the Isolation Forest algorithm from Scikit-learn to identify unusual database activity.



Anomaly detection results are indicators for further investigation and do not independently establish malicious activity.



\## Future Enhancements



\- Interactive investigation dashboard.

\- Real-time security monitoring.

\- Advanced anomaly detection models.

\- Automated investigation recommendations.

\- More detailed audit analytics.



\## Author



Developed as a Python and MySQL database investigation project.

