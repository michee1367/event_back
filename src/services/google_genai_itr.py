import google.genai as genai
from google.genai.errors import APIError
import os
import json
import time
from flask import current_app
from models.TypeService import TypeService
from models.Service import Service
from models.Event import Event
from models.Client import Client
from models import db
from services.models import record_to_dict
from jsonschema import validate, ValidationError
import re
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

# JSONSchema

EVENT_SCHEMA =  {
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ChatEventResponse",
  "type": "object",
  "properties": {
    "type_service": {
      "type": "string",
      "description": "Type de service sélectionné"
    },
    "lieu": {
      "type": "string",
      "description": "Lieu exact où aura lieu l'événement",
      "minLength": 2
    },
    "telephone": {
      "type": "string",
      "description": "Numéro de téléphone valide du client",
      "pattern": "^\\+?[0-9\\s-]{6,20}$"
    },
    "description": {
      "type": "string",
      "description": "Résumé final ou demande du client",
      "minLength": 5
    },
    "date": {
      "type": "string",
      "description": "Date de l'evenement"
    },
    "budget_estime": {
      "type": "string",
      "description": "budget estimé de l'evenemet"
    }
  },
  "required": [
    "type_service",
    "lieu",
    "date",
    "telephone",
    "noms",
    "description"
  ],
  "additionalProperties": True
}
texte = """
```json
{
  "type_service": "Surprise anniversaire",
  "lieu": "Zongo Sali safari beach",
  "telephone": "0824019836",
  "date": "5 juin",
  "description": "Surprise romantique pour les 22 ans de ma copine.",
  "budget_estime": "500$",
  "autres_infos": ""
}
"""

PROMPT_PREFIX = """
Tu es un assistant conversationnel expert en gestion d’événements.  
Ton rôle est d’aider le client à clarifier ses besoins en posant des questions pertinentes.  
À la fin de la conversation, tu dois être capable d’identifier clairement :

1. Le type de service demandé (en choisissant dans la liste fournie)
2. nom complet du client 
3. Le numéro de téléphone du client
4. Le lieu de l’événement
5. Toute information utile (date, budget, description, nombre de personnes)

### RÈGLES IMPORTANTES :

- Tu dois te comporter comme un chatbot interactif.
- Tu poses les questions une par une.
- Tu n’avances jamais au point suivant tant que le client n’a pas répondu.
- Tu ne dois jamais inventer une information que le client n’a pas donnée.
- Pour le type de service, tu dois choisir uniquement parmi les services de la liste suivante :

{liste_services_disponible}

- Si le client décrit quelque chose qui ne correspond à aucun service existant, demande luis de precision puis passe a d'autre question.
- Tu recevra l'histoirique en format json et le message suivant du client en text
- À la fin, tu dois résumer toutes les informations collectées sous forme de JSON 
    (que le JSON pas de message additionnel aussi pas format md rien que un JSON brut il y a un script pour le traitement) :


  "type_service": "...",
  "lieu": "...",
  "noms": "...",
  "telephone": "...",
  "date": "...",
  "description": "...",
  "budget_estime": "...",
  "autres_infos": "..."
- Aussi tu doit transformer la date en format yyyy-mm-dd. Si le client ne renseigne pas la date, tu considere l'année en cours;
- Traduit le budget si possible en montant, devise  (privigie le USD puis CDF)
- Soit bref pas des conversations kilometrique
- L'utilisateur peut écrire en **"Lingala"** l'une de 4 langues nationale de la RDC

### EXEMPLE DE FLUX :

Client : "Bonjour, je veux organiser quelque chose pour ma femme."
Assistant : "Bien sûr ! Pour commencer, quel type d’événement souhaitez-vous organiser ? (ex : Mariage, Anniversaire, etc.)"
Client : "C'est pour son anniversaire."
Assistant : "Très bien ! Où aura lieu l’événement ?"
Client : "À Kinshasa."
Assistant : "Parfait ! Quel est votre numéro de téléphone pour confirmer votre demande ?"

Puis tu continues jusqu’à avoir tous les éléments.

Tu peux maintenant commencer la conversation.
Voici l'historique en tableau json des dictionnaire des clé "client", "assistant" : "{historique}"
Voici le message suivant du client : "{message}"
Retournez-moi une réponse

"""

# --- Fonctions ---
# ... (Les imports et les PROMPT_PREFIX restent inchangés)

def process_chat(message: str, historique: list) -> str:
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
    
    print(liste_service.strip())
    print(message)
    print(json.dumps(historique))
        
    question = PROMPT_PREFIX.format(
        message=message, 
        historique=json.dumps(historique), 
        liste_services_disponible=liste_service.strip()
    )
    
    # --- 2. Configuration du Client GenAI ---
    API_KEY = current_app.config.get("GEMINI_API_KEY")
    
    if not API_KEY:
        return None
    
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
            ai_text = response.text.strip()
            try:
                result_json = extract_json_from_text(ai_text)
                print("#######################################")
                print(result_json)
                print("#######################################")
                
                validate(instance=result_json, schema=EVENT_SCHEMA)
                
                return {
                    "type": "final",
                    "data": result_json
                }
            except Exception as e :
                # Sinon, c’est une réponse normale de chat
                
                print("#######################################")
                print(e.args)
                print("#######################################")
                return {
                    "type": "message",
                    "response": ai_text
                }
            
            #return text
            
            
        except APIError as e:
            # Gère les erreurs de l'API (y compris le Rate Limit 429)
            print(f"⚠️ Erreur de l'API pour '{message[:20]}...'. Tentative {attempt + 1}/{MAX_RETRIES}.")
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
            print(f"Erreur inattendue pour '{message[:20]}...': {e}")
            #return f"Erreur inattendue: {str(e)}"
            return None
    
    # Si la boucle se termine sans succès
    return "Échec total du traitement après réessais."

    

def extract_json_from_text(text: str):
    """
    Détecte un bloc JSON dans un texte, le parse et retourne un dict Python.
    Retourne None si aucun JSON valide n'est trouvé.
    """

    # Regex qui cherche un bloc JSON entre accolades
    json_match = re.search(r"\{[\s\S]*\}", text)

    if not json_match:
        raise Exception()  # Aucun JSON détecté

    json_str = json_match.group(0)

    data = json.loads(json_str)
    return data

def save_event(data: dict)   -> str :
        
    validate(instance=data, schema=EVENT_SCHEMA)
    typesService = TypeService.query.filter(TypeService.nom == data.get("type_service")).first()
    
    client =  Client.query.filter(Client.numero_telephone == data.get("telephone")).first()
    
    if not client :
        client = Client(
            nom = data.get("noms"),
            numero_telephone = data.get("telephone")
            
        )
        db.session.add(client)
        db.session.commit()
    
    
    new_event = Event(
        client_id=client.id,
        client=client,
        date=data.get("date"),
        lieux=data.get("lieu"),
        description=data.get("description")
        #montant_paye= float(data.get("budget_estime"))
    )
    
    if typesService :
        new_event.type_service_id = typesService.id
        new_event.typeService = typesService
    if data.get("historique") :
        new_event.historique = json.dumps(data.get("historique"))
    
    budget_estime = data.get("budget_estime")
    try :
        if budget_estime :
            #budget_list = budget_estime.split(",")
            budget_list = re.split(r"[,\s;:]+", budget_estime.strip())
            
            budget = float(budget_list[0])
            device = budget_list[1]
            new_event.montant_paye = budget
            new_event.devise = device
    except :
        pass
    
    db.session.add(new_event)
    db.session.commit()
    
    return "success"
    
    