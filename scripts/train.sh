# -----------------------------------------------------------------------------
# Ce script train.sh exécute le programme Python src/train.py
# Ce programme entraîne un modèle de prédiction et enregistre le modèle final
# dans le répertoire model/. Le script enregistre également tous les détails
# de l'exécution dans le fichier logs/train.logs.
# -----------------------------------------------------------------------------

#!/bin/bash

#setting the format for the timestamp
timestamp=$(date +"%Y%m%d_%H%M")

#Setting the log file
log_file="logs/train.logs"

#starts the logging process for the collection
echo "====Run train.sh script at [$timestamp] ====" >> "$log_file"

#Running the python script
python3 src/train.py
status=$?

if [ "$status" -eq 0 ]; then
	echo "[$timestampecho] Finished scripts/train.sh (exit=0, OK)" >> "$log_file"
else
	echo "[$timestamp] Tried scripts/train.sh but failed (exit=$status, ERROR)" >> "$log_file"
fi


echo "====End [$timestamp] ====" >> "$log_file"
