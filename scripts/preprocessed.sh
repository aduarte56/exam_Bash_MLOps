# =============================================================================
# Ce script preprocessed.sh exécute le programme src/preprocessed.py
# et enregistre les détails de son exécution dans le fichier de log
# logs/preprocessed.logs.
# =============================================================================

#!/bin/bash

#setting the format for the timestamp
timestamp=$(date +"%Y%m%d_%H%M")

#Setting the log file
log_file="logs/preprocessed.logs"

#starts the logging process for the collection
echo "====Run preprocessed.sh script at [$timestamp] ====" >> "$log_file"

#Running the python script
python3 src/preprocessed.py
status=$?

if [ "$status" -eq 0 ]; then
	echo "[$timestampecho] Finished scripts/preprocessed.sh (exit=0, OK)" >> "$log_file"
else
	echo "[$timestamp] Tried scripts/preprocessed.sh but failed (exit=$status, ERROR)" >> "$log_file"
fi


echo "====End [$timestamp] ====" >> "$log_file"
