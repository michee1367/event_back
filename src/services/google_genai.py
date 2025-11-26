import google.genai as genai
from google.genai.errors import APIError
import os
import json
import time
from flask import current_app
from models.TypeService import TypeService
from models.Service import Service
from services.models import record_to_dict
# --- Configuration et Constantes ---
# Récupération sécurisée de la clé API via la variable d'environnement
# Assurez-vous d'avoir défini GEMINI_API_KEY sur votre système.
"""API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=API_KEY)
MODEL_NAME = 'gemini-1.5-flash'
model = genai.GenerativeModel(MODEL_NAME)"""

"""SOURCE_DIR = "./data"
DEST_DIR = "./dest"
FILE_NAME = "/split46.json"
FILE_PATH = SOURCE_DIR + FILE_NAME
DEST_PATH = DEST_DIR + FILE_NAME"""

PROMPT_PREFIX_DEFAULT = """
Tu es un assistant expert en gestion d’événements. 
Ta mission est de lire la description que le client fournit et d’identifier clairement le type de service parmi une liste prédéfinie.

### IMPORTANT :
- Tu dois répondre uniquement avec le `type_service` exact.
- Ne jamais inventer un type de service qui n'existe pas.
- Si plusieurs services sont possibles, choisir le plus probable.
- Si la demande ne correspond à aucune catégorie, répondre : "Inconnu".

### Liste des types de services disponibles :
1. Mariage
2. Anniversaire
3. Fiançailles
4. Conférence professionnelle
5. Cérémonie religieuse
6. Soirée d’entreprise
7. Shooting photo
8. Vidéographie
9. Décoration
10. Location de salle
11. Traiteur / Catering
12. DJ / Animation musicale
13. Événement marketing
14. Concert
15. Autre (si aucun type ci-dessus ne correspond)

### Ce que tu dois renvoyer :
- Seulement le type de service parmi cette liste.

### Exemple :
Client : "Je veux organiser une fête pour célébrer mes 25 ans."
Réponse : Anniversaire

Client : "Nous organisons un événement pour présenter notre nouveau produit."
Réponse : Événement marketing

Voici la description à traiter : "{description_to_process}"
Retournez-moi une réponse
"""

PROMPT_PREFIX = """
Tu es un assistant expert en gestion d’événements. 
Ta mission est de lire la description que le client fournit et d’identifier clairement le type de service parmi une liste prédéfinie.

### IMPORTANT :
- Tu dois répondre uniquement avec le `type_service` exact.
- Ne jamais inventer un type de service qui n'existe pas.
- Si plusieurs services sont possibles, choisir le plus probable.
- Si la demande ne correspond à aucune catégorie, répondre : "Inconnu".

### Liste des types de services disponibles :
{liste_services_disponible}

### Ce que tu dois renvoyer :
- Seulement le type de service parmi cette liste.

### Exemple :
Client : "Je veux organiser une fête pour célébrer mes 25 ans."
Réponse : Anniversaire

Client : "Nous organisons un événement pour présenter notre nouveau produit."
Réponse : Événement marketing

Voici la description à traiter : "{description_to_process}"
Retournez-moi une réponse
"""

# --- Fonctions ---
# ... (Les imports et les PROMPT_PREFIX restent inchangés)

def process_single_description(description: str) -> str:
    """
    Traite une seule description en utilisant un mécanisme de réessai 
    avec backoff exponentiel pour gérer les erreurs de quota (429).
    Utilise genai.Client pour une configuration correcte.
    """
    # --- 1. Préparation de la question ---
    typesServices = TypeService.query.all()
    
    if len(typesServices) == 0 :
        return "Erreur: Aucun type de service disponible en base de données."
    
    liste_service = ""
    for typeService in typesServices :
        # Crée la liste des services à injecter dans le prompt
        liste_service = liste_service + f"{typeService.id}. {typeService.nom}\n"
        
    question = PROMPT_PREFIX.format(
        description_to_process=description, 
        liste_services_disponible=liste_service.strip()
    )
    
    # --- 2. Configuration du Client GenAI ---
    API_KEY = current_app.config.get("GEMINI_API_KEY")
    
    if not API_KEY:
        return "Erreur: Clé API GEMINI_API_KEY non configurée dans l'application Flask."
    
    try:
        # Initialisation correcte du client GenAI en utilisant la clé API
        client = genai.Client(api_key=API_KEY)
        MODEL_NAME = 'gemini-1.5-flash'
        # Création de l'instance GenerativeModel via le client
       # model = client.generative_models.GenerativeModel(MODEL_NAME) 
        #model = client.generative_models.GenerativeModel(MODEL_NAME)
        
    except Exception as e:
        return f"Erreur d'initialisation du client GenAI: {e}"

    # --- 3. Tentative d'appel à l'API (avec réessai) ---
    MAX_RETRIES = 5
    INITIAL_WAIT_TIME = 2  # secondes
    
    for attempt in range(MAX_RETRIES):
        try:
            # Tentative d'appel à l'API sur l'objet 'model' créé
            #response = model.generate_content(question)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=question,
            )
            
            # Votre prompt demande une simple chaîne de caractères, on retourne donc response.text
            text = response.text.strip()
            typesService = TypeService.query.filter(TypeService.nom == text).first()
            
            if typesService :
                entitieServices = Service.query.filter(Service.type_service_id == typesService.id).all()
                return [record_to_dict(entity) for entity in entitieServices]
            else :
                return None
            
            
        except APIError as e:
            # Gère les erreurs de l'API (y compris le Rate Limit 429)
            print(f"⚠️ Erreur de l'API pour '{description[:20]}...'. Tentative {attempt + 1}/{MAX_RETRIES}.")
            print(f"Détail de l'erreur : {e}")

            if attempt + 1 == MAX_RETRIES:
                print("❌ Nombre maximal de réessais atteint. Abandon de cet item.")
                #return f"ÉCHEC après {MAX_RETRIES} tentatives (Erreur API : {e})"
                return None
                
            
            # Backoff exponentiel
            wait_time = INITIAL_WAIT_TIME * (2 ** attempt)
            print(f"Attente de {wait_time} secondes avant de réessayer...")
            time.sleep(wait_time)
            
        except Exception as e:
            # Gère toutes les autres erreurs inattendues
            print(f"Erreur inattendue pour '{description[:20]}...': {e}")
            #return f"Erreur inattendue: {str(e)}"
            return None
    
    # Si la boucle se termine sans succès
    return "Échec total du traitement après réessais."

# La fonction services_by_description doit maintenant retourner le résultat :
def services_by_description(description: str) -> str :
    return process_single_description(description)
# Le reste du script (run_processing_job) reste le même
# ...

def services_by_description(descrition: str) -> str :
    process_single_description(descrition)
    