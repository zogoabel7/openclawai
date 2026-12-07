#!/usr/bin/env bash
# Installe les polices (sans scripts) pour les gabarits HTML de l'atelier.
set -e
cd "$(dirname "$0")/tools" && npm install --ignore-scripts --silent
echo "OK. Rendu : node atelier/render.js <fichier.html> <sortie.png> <largeur> <hauteur> <echelle>"
