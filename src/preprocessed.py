"""
-------------------------------------------------------------------------------
Ce script preprocessed.py récupère les données du dernier fichier CSV créé 
dans le dossier 'data/raw/'.

1. Il applique un prétraitement aux données
   
2. Les résultats du prétraitement sont enregistrés dans un nouveau fichier CSV 
   dans le dossier 'data/processed/', avec un nom au format 
   'sales_processed_YYYYMMDD_HHMM.csv'.
   
3. Toutes les étapes du prétraitement sont enregistrées dans le fichier 
   'logs/preprocessed.logs' afin de garantir un suivi détaillé du processus.

Les erreurs ou anomalies éventuelles sont également loguées pour assurer la traçabilité.
-------------------------------------------------------------------------------
"""

import pandas as pd
from datetime import datetime
import os
import re
import io

#Setting important variables
logfile= "logs/preprocessed.logs"
runtime = datetime.now().strftime("%Y%m%d_%H%M")
output_file = f"data/processed/sales_processed_{runtime}.csv"
issues=[]

#Defining the function to write the log
def write_log(log):
   starting_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
   with open(logfile, "a",encoding="utf-8") as f:
            f.write(f"[{starting_time}] {log}\n")
   
#Starting logging
write_log("----Start preprocessing----")

# Data Preprocessing as such
# 1. Find latest CSV in data/raw/
csv_files = []
for name in os.listdir("data/raw"):
    if name.endswith(".csv"):
        csv_files.append(os.path.join("data/raw", name))

if len(csv_files) == 0:
    write_log("ERROR SUMMARY: No .csv files found in data/raw/")
    raise SystemExit(1)

latest_file = max(csv_files, key=os.path.getmtime)
write_log(f"Using latest file: {latest_file}")


# 2. Load and validate data. Taking into account that some rows might have two registries at the same time
try:
    with open(latest_file, "r", encoding="utf-8") as f:
        raw_text = f.read()

    fixed_text, glued_fixes = re.subn(
        r"(\S)(\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2})",
        r"\1\n\2",
        raw_text,
    )
    if glued_fixes > 0:
        issues.append(f"split {glued_fixes} glued record(s)")

    df = pd.read_csv(io.StringIO(fixed_text))
except Exception as err:
    write_log(f"ERROR SUMMARY: Failed to read {latest_file} ({err})")
    raise SystemExit(1)

# 3. Format validations
for col in ["timestamp", "model", "sales"]:
    if col not in df.columns:
        issues.append(f"missing column '{col}'")

if "timestamp" in df.columns:
    df["timestamp"] = pd.to_datetime(df["timestamp"],format="mixed", utc=True, errors="coerce")
    bad_dates = int(df["timestamp"].isna().sum())
    if bad_dates > 0:
        issues.append(f"{bad_dates} invalid timestamp(s)")

if "model" in df.columns:
    df["model"] = df["model"].astype(str).str.strip()
    bad_models = int((df["model"] == "").sum()) + int(df["model"].isna().sum())
    if bad_models > 0:
        issues.append(f"{bad_models} empty model(s)")

if "sales" in df.columns:
    df["sales"] = pd.to_numeric(df["sales"], errors="coerce")
    bad_sales = int(df["sales"].isna().sum())
    if bad_sales > 0:
        issues.append(f"{bad_sales} non-numeric/missing sales value(s)")

    neg_sales = int((df["sales"] < 0).sum())
    if neg_sales > 0:
        issues.append(f"{neg_sales} negative sales value(s)")

# 4. Remove duplicates or lines with nas
before_rows = len(df)
df = df.dropna().drop_duplicates()
removed_rows = before_rows - len(df)
if removed_rows > 0:
    issues.append(f"removed {removed_rows} bad/duplicate row(s)")

#as for the test, drop the timestamp column and turn the model column into a dummy variable
df = df.drop(columns=["timestamp"], errors="ignore")
df = pd.get_dummies(df, columns=["model"], dtype=int)
df = df.dropna()
for col in df.columns:
    df[col] = df[col].astype(int)

#5. Saving the file
try:
    df.to_csv(output_file, index=False)
except Exception as error:
    write_log(f"ERROR: Failed to save {output_file} ({error})")
    raise SystemExit(1)

# 5. Summary line for all potential issues 
if len(issues) == 0:
    write_log(f"SUMMARY: OK | saved {len(df)} rows to {output_file} | no issues")
else:
    write_log(f"SUMMARY: {len(issues)} issues: " + "; ".join(issues) + f" | saved {len(df)} rows to {output_file}")

write_log("----Finish preprocessing----")