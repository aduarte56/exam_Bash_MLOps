# ==============================================================================
# Script : collect.sh
# Description :
#   Ce script interroge une API afin de récupérer les ventes des modèles de cartes graphiques suivants :
#     - rtx3060
#     - rtx3070
#     - rtx3080
#     - rtx3090
#     - rx6700
#
#   Les données collectées sont ajoutées à une copie du fichier :
#     data/raw/sales_data.csv
#
#   Le fichier de sortie est sauvegardé au format :
#     data/raw/sales_YYYYMMDD_HHMM.csv
#   avec les colonnes suivantes :
#     timestamp, model, sales
#
#   L’activité de collecte (requêtes, modèles interrogés, résultats, erreurs)
#   est enregistrée dans un fichier de log :
#     logs/collect.logs
#
#   Le log est lisible et doit inclure :
#     - La date et l’heure de chaque requête
#     - Les modèles interrogés
#     - Les ventes récupérées
#     - Les éventuelles erreurs
# ==============================================================================

#!/bin/bash

#setting the format for the timestamp and the present moment
timestamp=$(date +"%Y%m%d_%H%M")

#Setting the necessary files
initial_file="data/raw/sales_data.csv"
output_file="data/raw/sales_${timestamp}.csv"
log_file="logs/collect.logs"

# Make a copy of the initial file on the output file
cp data/raw/sales_data.csv "$output_file"


#starts the logging process for the collection
echo "====Run [$timestamp] | Output: $output_file====" >> "$log_file"

if [ -s "$output_file" ] && [ "$(tail -c 1 "$output_file")" != $'\n' ]; then
    printf '\n' >> "$output_file"
fi
#Requesting information on the graphic cards from the API
for model in rtx3060 rtx3070 rtx3080 rtx3090 rx6700
do
    req_time=$(date +"%Y-%m-%d %H:%M:%S")
    url="http://0.0.0.0:5000/$model"

    # Fetching the data with curl (-s silent, -f failure)
    sales=$(curl -sf "$url"| tr -d '\r' | xargs)
    status=$?

    if [ "$status" -eq 0 ] && [ -n "$sales" ]; then
        echo "$req_time,$model,$sales" >> "$output_file"
        echo "$req_time | Model: $model | Sales: $sales | Status: OK" >> "$log_file"
    else
        echo "$req_time | Model: $model | Sales: N/A | Status: ERROR (curl exit code $status)" >> "$log_file"
    fi
done

echo "====End [$timestamp] ====" >> "$log_file"
