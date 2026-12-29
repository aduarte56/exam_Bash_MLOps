"""
-------------------------------------------------------------------------------
Ce script exécute l'entraînement d'un modèle XGBoost pour prédire les ventes de 
cartes graphiques à partir des données prétraitées.

1. Il commence par rechercher le dernier fichier CSV prétraité dans le dossier 
   'data/processed/'.
2. Si un modèle standard (model.pkl) n'existe pas, il charge les données, les 
   divise en ensembles d'entraînement et de test, entraîne un modèle sur ces 
   données, l'évalue, puis le sauvegarde dans 'model/model.pkl'.
3. Si un modèle standard existe déjà, il entraîne un nouveau modèle sur les 
   données les plus récentes, l'évalue, puis sauvegarde le modèle dans le dossier 
   'model/' sous formats : model_YYYYMMDD_HHMM.pkl.
4. Les métriques de performance (RMSE, MAE, R²) sont affichées et sauvegardées dans 
   le fichier de log.
5. Des erreurs éventuelles sont gérées et signalées dans les logs.

Les modèles sont sauvegardés dans le dossier 'model/' avec le nom 'model.pkl' pour 
le modèle standard et avec un horodatage pour les versions ultérieures.
Les métriques du modèle sont enregistrées dans les logs du script.
-------------------------------------------------------------------------------
"""
import os
import pickle
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor


#Setting the necessary variables: 
# Main variables
logfile = "logs/train.logs"
processed_folder = "data/processed"
model_folder = "model"
base_model_path = os.path.join(model_folder, "model.pkl")
runtime = datetime.now().strftime("%Y%m%d_%H%M")
path_to_recent_model = os.path.join(model_folder, f"model_{runtime}.pkl")

def write_log(log):
    starting_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(logfile, "a", encoding="utf-8") as f:
        f.write(f"[{starting_time}] {log}\n")

write_log("----Training Starts Now----")

# 1. Find latest CSV in data/raw/
csv_files = []
for name in os.listdir(processed_folder):
    if name.endswith(".csv"):
        csv_files.append(os.path.join(processed_folder, name))

if len(csv_files) == 0:
    write_log(f"ERROR SUMMARY: No .csv files found in {processed_folder}")
    raise SystemExit(1)

latest_file = max(csv_files, key=os.path.getmtime)
write_log(f"Using latest file: {latest_file}")

# 2. Load and prepare data
df = pd.read_csv(latest_file)

#Making sure all columns are in the df
if "sales" not in df.columns:
    raise ValueError(f"Missing required column 'sales' in {latest_file}")

feature_cols = [c for c in df.columns if c.startswith("model_")]
if not feature_cols:
    raise ValueError(f"Missing required 'model_*' feature columns in {latest_file}")

if len(df) < 2:
    raise ValueError("Not enough valid rows to train and evaluate the model")

X = df[feature_cols]
y = df["sales"]

X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42  )

# 3. Train the XGBoost model
xgb = XGBRegressor(
   n_estimators=50,
   max_depth=3,
   learning_rate=0.1,
   random_state=42,
)
xgb.fit(X_train, y_train)


# 4. Evaluate model (RMSE, MAE, R²)
preds = xgb.predict(X_test)
rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
mae = float(mean_absolute_error(y_test, preds))
r2 = float(r2_score(y_test, preds))

metrics_summary = f"RMSE={rmse:.4f} | MAE={mae:.4f} | R2={r2:.4f}"
print(metrics_summary)
write_log(f"Metrics ({latest_file}): {metrics_summary}")

# 5. Save model.pkl if missing, otherwise model_YYYYMMDD_HHMM.pkl
if not os.path.exists(base_model_path):
   target_model_path = base_model_path
else:
   target_model_path = path_to_recent_model

with open(path_to_recent_model, "wb") as f:
   pickle.dump(xgb, f)

#for tests: update the model.pkg with the latest version of the model
from pathlib import Path
Path("model/model.pkl").write_bytes(Path(target_model_path).read_bytes())

write_log(f"SUMMARY: Saved model to {target_model_path} ({metrics_summary})")