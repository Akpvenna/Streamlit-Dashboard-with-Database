# FIA WEC Telemetry Management System

An interactive web application built with **Python**, **Streamlit**, and **Python DB-API** (`sqlite3` and `mysql.connector`) for managing FIA World Endurance Championship (WEC) car telemetry records with full CRUD functionality and live analytics.

## Features

- **Dual Database Support:** Switch seamlessly between **SQLite** (`wec_telemetry.db`) and **MySQL** (`wec_db`) directly from the dashboard.
- **Create:** Validated input form to insert new 8-attribute car telemetry records.
- **Read:** Interactive data table with vehicle class filtering, minimum top-speed slider, and live search across car number, team, and driver.
- **Update:** Pre-populated form to modify existing telemetry records by `car_number`.
- **Delete:** Record preview with a mandatory confirmation checkbox before permanent deletion.
- **Live Telemetry Overview:** Real-time KPI metric cards and interactive bar charts comparing Top Speed vs. Avg Speed by car and Laps Completed by vehicle class.
- **Security & Reliability:** Parameterized SQL queries (`?` for SQLite, `%s` for MySQL) to prevent SQL injection, explicit `commit()`/`rollback()` transaction handling, and guaranteed cursor/connection cleanup.

## Database Schema (`wec_cars`)

| Column           | SQLite Type       | MySQL Type        | Description                    |
| :--------------- | :---------------- | :---------------- | :----------------------------- |
| `car_number`     | `INT PRIMARY KEY` | `INT PRIMARY KEY` | Unique car identifier          |
| `team_name`      | `TEXT`            | `VARCHAR(100)`    | Racing team name               |
| `driver_name`    | `TEXT`            | `VARCHAR(100)`    | Primary driver name            |
| `manufacturer`   | `TEXT`            | `VARCHAR(50)`     | Chassis/engine manufacturer    |
| `vehicle_class`  | `TEXT`            | `VARCHAR(50)`     | `HYPERCAR`, `LMP2`, or `LMGT3` |
| `top_speed`      | `REAL`            | `FLOAT`           | Peak speed trap reading (km/h) |
| `avg_kph`        | `REAL`            | `FLOAT`           | Average lap speed (KPH)        |
| `laps_completed` | `INT`             | `INT`             | Total laps completed           |

## Project Structure

```text
├── 2647202_P10_WEC.py   # Main Streamlit web application & dashboard
├── db_operations.py     # DB-API connectivity and parameterized CRUD functions
├── wec_telemetry.db     # Local SQLite database file
├── requirements.txt     # Python package dependencies
└── README.md            # Project documentation and setup guide
```
