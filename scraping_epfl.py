"""
Script de web scraping pour extraire les événements du site Memento de l'EPFL.
Ce programme récupère automatiquement les informations des événements sur plusieurs pages
et les sauvegarde dans un fichier CSV pour analyse ultérieure.
"""

import requests  # Pour faire des requêtes HTTP vers le site web
from bs4 import BeautifulSoup  # Pour parser et extraire les données du HTML
import csv  # Pour créer et écrire dans un fichier CSV
import time  # Pour ajouter des pauses entre les requêtes
import os  # Pour gérer les chemins de fichiers

# Configuration de base
# Je récupère le répertoire où se trouve ce script Python
script_dir = os.path.dirname(os.path.abspath(__file__))
# Je crée le chemin complet du fichier CSV dans le même répertoire que le script
nom_fichier_csv = os.path.join(script_dir, 'epfl_events.csv')
base_url = "https://memento.epfl.ch/epfl/"  # URL de base du site Memento EPFL

# J'utilise un User-Agent pour simuler un vrai navigateur
# Certains sites bloquent les requêtes qui viennent de scripts, donc je me fais passer pour Chrome
# pour éviter d'être bloqué par le serveur
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Je crée une liste vide pour stocker tous les événements de toutes les pages
# Je vais remplir cette liste au fur et à mesure que je parcours les pages
tous_les_evenements = []

# === PARTIE 1 : PARCOURIR TOUTES LES PAGES ===
# Le site Memento utilise une pagination (plusieurs pages d'événements)
# J'ai vérifié manuellement qu'il y a environ 16 pages, donc je boucle de 1 à 17 (exclu)
for page_num in range(1, 17):

    # Je construis l'URL de chaque page avec le paramètre ?page=X
    current_url = f"{base_url}?page={page_num}"
    print(f"--- Connexion à la page {page_num} : {current_url} ---")

    # J'implémente un système de retry (nouvelle tentative) au cas où le serveur serait temporairement indisponible
    # ou si ma connexion internet a un problème momentané
    max_retries = 3  # Je tente maximum 3 fois avant d'abandonner cette page
    retry_delay = 2  # Délai initial de 2 secondes entre chaque tentative

    # Boucle de retry : j'essaie jusqu'à 3 fois de me connecter à la page
    for attempt in range(max_retries):
        try:
            # Je fais la requête GET avec un timeout de 10 secondes
            # Le timeout évite que mon script se bloque indéfiniment si le serveur ne répond pas
            response = requests.get(current_url, headers=headers, timeout=10)

            # raise_for_status() lève une exception si le code HTTP n'est pas 200 (ex: 404, 500)
            response.raise_for_status()

            # Si tout va bien, je récupère le contenu HTML de la page
            html_content = response.text
            print("Connexion réussie !")
            break  # Succès ! Je sors de la boucle de retry

        except requests.exceptions.RequestException as e:
            # Si une erreur se produit (timeout, erreur serveur, etc.)
            if attempt < max_retries - 1:  # Si ce n'est pas la dernière tentative
                print(f"Tentative {attempt + 1} échouée : {e}")
                print(f"Nouvelle tentative dans {retry_delay} secondes...")
                time.sleep(retry_delay)  # J'attends avant de réessayer
                retry_delay *= 2  # J'augmente exponentiellement le délai (2s, puis 4s, puis 8s...)
                                 # C'est une bonne pratique pour ne pas surcharger le serveur
            else:
                # C'était la dernière tentative et ça a échoué
                print(f"Erreur lors de la requête après {max_retries} tentatives : {e}")
                print(f"Page {page_num} ignorée.")
                break
    else:
        # Ce 'else' s'exécute si la boucle for se termine normalement (sans break)
        # Cela signifie que toutes les tentatives ont échoué
        continue  # Je passe à la page suivante

    # === PARTIE 2 : PARSER (ANALYSER) LE HTML DE LA PAGE ===
    # Je transforme le HTML brut en un objet BeautifulSoup que je peux facilement parcourir
    soup = BeautifulSoup(html_content, 'html.parser')

    # Je cherche tous les conteneurs d'événements sur la page
    # J'ai inspecté le HTML du site avec l'inspecteur de Chrome et j'ai trouvé que chaque événement
    # est dans une <div> avec la classe 'list-group-teaser-content'
    event_containers = soup.find_all('div', class_='list-group-teaser-content')

    # Si je ne trouve aucun événement, j'affiche un message et je passe à la page suivante
    if not event_containers:
        print("Aucun conteneur d'événement trouvé sur cette page.")
        continue

    print(f"Trouvé {len(event_containers)} événements sur cette page.")

    # Je parcours chaque événement trouvé sur cette page
    for event in event_containers:

        # Pour chaque événement, j'extrais les 4 informations qui m'intéressent
        # J'ai identifié ces sélecteurs CSS en inspectant le code HTML du site

        # Le titre de l'événement se trouve dans un <p> avec la classe 'card-title'
        titre_element = event.find('p', class_='card-title')

        # La date de début se trouve dans un <span> avec la classe 'event-date'
        # (il peut y avoir plusieurs dates, mais je prends seulement la première = date de début)
        date_element = event.find('span', class_='event-date')

        # Les heures de début et de fin se trouvent dans des <span> avec la classe 'event-time'
        # Il peut y avoir 0, 1 ou 2 éléments (pas d'heure, seulement début, ou début et fin)
        time_elements = event.find_all('span', class_='event-time')

        # Le lieu est dans un <span> avec la classe 'event-location'
        lieu_element = event.find('span', class_='event-location')

        # La catégorie est dans un <span> avec la classe 'event-category'
        categorie_element = event.find('span', class_='event-category')

        # === NETTOYAGE DES DONNÉES ===
        # J'utilise .text.strip() pour extraire le texte et enlever les espaces inutiles au début/fin
        # Si l'élément n'existe pas (None), je mets "Non trouvé" par défaut
        titre = titre_element.text.strip() if titre_element else "Non trouvé"
        date = date_element.text.strip() if date_element else "Non trouvé"

        # Extraction des heures de début et de fin
        # Si aucune heure n'est présente, je mets "Non trouvé"
        # Si une seule heure est présente, c'est l'heure de début
        # Si deux heures sont présentes, la première est l'heure de début, la deuxième est l'heure de fin
        heure_debut = time_elements[0].text.strip() if len(time_elements) > 0 else "Non trouvé"
        heure_fin = time_elements[1].text.strip() if len(time_elements) > 1 else "Non trouvé"

        # Pour le lieu et la catégorie, le site affiche "Location: ..." et "Category: ..."
        # Je retire ces préfixes avec .replace() pour avoir seulement la valeur
        lieu = lieu_element.text.replace("Location:", "").strip() if lieu_element else "Non trouvé"
        categorie = categorie_element.text.replace("Category:", "").strip() if categorie_element else "Non trouvé"

        # Je crée un dictionnaire avec toutes les infos de l'événement
        # J'utilise un dictionnaire pour que ce soit facile à écrire dans le CSV après
        data_evenement = {
            "Evenement": titre,
            "Date": date,
            "Heure_debut": heure_debut,
            "Heure_fin": heure_fin,
            "Lieu": lieu,
            "Categorie": categorie
        }

        # J'ajoute cet événement à ma liste globale
        tous_les_evenements.append(data_evenement)

    # Je fais une pause d'1 seconde entre chaque page pour être "poli" avec le serveur
    # Trop de requêtes trop rapides pourraient être considérées comme une attaque et me faire bloquer
    time.sleep(1)

# === PARTIE 3 : SAUVEGARDER LES DONNÉES DANS UN FICHIER CSV ===

# Avant d'écrire le fichier, je vérifie que j'ai bien récupéré au moins un événement
# Si la liste est vide, ça ne sert à rien de créer un fichier vide
if not tous_les_evenements:
    print("\nLa liste totale des événements est vide, aucun fichier ne sera créé.")
    exit()  # Je quitte le programme

print(f"\nÉcriture de {len(tous_les_evenements)} événements au total dans {nom_fichier_csv}...")

# J'utilise les clés du premier dictionnaire comme en-têtes de colonnes
# Toutes mes données ont la même structure (Evenement, Date, Lieu, Categorie)
headers = tous_les_evenements[0].keys()

try:
    # J'ouvre le fichier en mode écriture ('w')
    # - newline='' : nécessaire pour éviter des lignes vides supplémentaires sous Windows
    # - encoding='utf-8' : important pour supporter les caractères français (é, è, à, etc.)
    with open(nom_fichier_csv, 'w', newline='', encoding='utf-8') as f:

        # Je crée un writer CSV qui sait écrire des dictionnaires
        # C'est plus pratique que d'écrire chaque valeur une par une
        writer = csv.DictWriter(f, fieldnames=headers)

        # J'écris d'abord la ligne d'en-tête (Evenement, Date, Lieu, Categorie)
        writer.writeheader()

        # Ensuite j'écris toutes les lignes de données (tous mes événements)
        writer.writerows(tous_les_evenements)

    print(f"Terminé ! Les données sont dans {nom_fichier_csv}.")

except IOError as e:
    # Si je n'ai pas les permissions d'écriture ou si le disque est plein
    print(f"Erreur lors de l'écriture du fichier : {e}")
except KeyError:
    # Cette erreur ne devrait normalement pas arriver vu la vérification au début
    # mais je la garde au cas où
    print("Erreur: 'tous_les_evenements' est vide.")