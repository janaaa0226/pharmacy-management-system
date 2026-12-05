# Pharmacy Inventory and Sales Management System: web interface

Python + Streamlit on top of the PharmacyDB MySQL database (CS351 project).

## How it fits together

    Browser  ->  Streamlit app (Python)  ->  MySQL Server  <-  MySQL Workbench

Workbench and the app are two separate windows onto the same server, so a sale made in the
app is visible in Workbench after you run a SELECT again.

## Setup (once)

1. Install Python 3.10 or newer (on Windows, tick "Add Python to PATH").
2. Make sure MySQL Server is running. INTERSECT and EXCEPT need MySQL 8.0.31 or newer
   (check with `SELECT VERSION();` in Workbench).
3. Open `sql/main.sql` in Workbench and run it. (The app can also create the database.)
4. Open a terminal in this folder and run:

       python -m pip install -r requirements.txt

## Run

    python -m streamlit run app.py

The browser opens at http://localhost:8501. If the app cannot log in, it shows a form: enter
the same user and password you use in Workbench. To avoid typing it each time, copy
`.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and edit it.
Do not submit or upload `secrets.toml`, because it holds your password.

## Pages

| Page | What it does | Requirement |
|---|---|---|
| Dashboard | totals, low stock, expiring batches, revenue chart | FR7, FR8 |
| Sales | new sale, history, delete | FR5, FR6, FR9 |
| Purchases | record a purchase with its batches, history | FR3, FR6 |
| Inventory | stock per medicine, low stock, batches, expiry | FR4, FR7, FR8 |
| Medicines | search, add, edit, delete | FR1, FR2 |
| Categories, suppliers, staff | view, search, add, edit, delete | FR2, FR3 |
| Reports | sales and purchases between two dates, CSV download | FR10 |
| Query library | all statements in `sql/queries.sql` | |
| SQL console | your own read-only queries | |
| Reset database | rebuilds the sample data from `sql/main.sql` | |

## Files

    app.py              navigation and connection screen
    db.py               connection, transactions, reading the .sql files
    services.py         sale, purchase and delete logic
    queries_shared.py   stock, low-stock and expiry queries
    ui.py               shared screen helpers
    views/              one file per page
    sql/                your main.sql and queries.sql, unchanged

## Design decisions worth explaining in your presentation

- **The trigger does the stock reduction.** The app only inserts into Sale_Item.
- **Transactions:** a sale or purchase is saved completely or not at all.
- **FR9:** the app refuses to sell expired stock and takes the earliest-expiring batch first.
  This rule is in the app, so an INSERT typed directly in Workbench can still sell an expired batch.
- **Deleting a sale:** ON DELETE CASCADE removes the items but does not give the stock back
  (in queries.sql, batch 1 stays at 95). The app returns the units when you leave that box ticked.
- **Low stock:** FR7 says "at or below", while queries.sql and the Medicine_Stock view use `<`
  and skip medicines with no batches. The app's alerts use `<=`, include medicines with no
  batches and ignore expired units. The Query library shows your SQL exactly as written.
- **IDs:** the tables have no AUTO_INCREMENT, so the app uses the highest ID + 1.
- **Parameters:** values typed by the user are passed separately from the SQL (`%s`),
  which prevents SQL injection.

## Not covered

- **Security requirement (authorized users only):** the schema has no usernames or passwords,
  so anyone who can open the app can change data. Adding it needs a login table or similar.
- **Data recovery:** use Workbench > Server > Data Export to back up PharmacyDB.

## Troubleshooting

- `streamlit` is not recognised: use `python -m streamlit run app.py`.
- Can't connect: check that the MySQL service is running and the port (usually 3306).
- "Duplicate entry" when applying the INSERT / UPDATE / DELETE script: it was already applied.
  Use Reset database, or use Preview mode.
