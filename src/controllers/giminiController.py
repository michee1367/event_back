from flask import jsonify
from flask import request

from flask_jwt_extended import create_access_token
import jwt
import datetime
from flask import Flask, request, jsonify, session
from flask_cors import CORS
#from flask_session import Session
from google.oauth2 import id_token
from google.auth.transport import requests
from functools import wraps
from services.auth_service import create_jwt
from models.User import User
from models import db
from services.google_genai import process_single_description
from services.google_genai_itr import process_chat, save_event
from tools.role import get_all_roles
#from app import app
import jwt
import base64
import json

from flask import current_app


def prompt() :
    """
    permet de repondre au client
    ---
    parameters:
      - name: desciption
        in: query
        type: string
        required: false
        description: desciption du client
    responses:
        200:
          description: All possible service need
          examples:
            application/json: 
              {
                "data": []
              }
"""
    desciption = request.args.get('desciption', None , type=str)
    servicesNeeds = process_single_description(desciption)
    return servicesNeeds
  
def chat() :
  """
  permet de repondre au chat
  ---
  parameters:
    - name: message
      in: body
      type: string
      required: true
      description: message du client
    - name: historique
      in: body
      type: object
      required: false
      description: historique chat
  responses:
      200:
        description: All possible service need
        examples:
          application/json: 
            {
              "data": []
            }
"""
  
  payload = request.json or {}
  user_message = payload.get('message')
  historique = payload.get('historique', [])
  
  if not user_message:
    return jsonify({"error": "message is required"}), 400
  
  resp = process_chat(message=user_message, historique=historique)
  if resp :
    return jsonify(resp), 200
  else :
    jsonify({"error": "message is required"}), 400
    
    
def add_event() :
  """
  add event
  ---
  parameters:
    - name: type_service
      in: body
      type: string
      required: true
      description: message du client
    - name: lieu
      in: body
      type: string
      required: false
      description: historique chat
    - name: noms
      in: body
      type: string
      required: false
      description: historique chat
    - name: telephone
      in: body
      type: string
      required: false
      description: historique chat
    - name: date
      in: body
      type: string
      required: false
      description: historique chat
    - name: description
      in: body
      type: string
      required: false
      description: historique chat
    - name: budget_estime
      in: body
      type: string
      required: false
      description: historique chat
    - name: autres_infos
      in: body
      type: string
      required: false
      description: historique chat
  responses:
      200:
        description: All possible service need
        examples:
          application/json: 
            {
              "message": []
            }
"""

  payload = request.json or {}
  try :
    message = save_event(payload)
    print("###################")
    print(message)
    return jsonify({"message":message}), 200
  except Exception as e :
    print("###################")
    print(e.args)
    return jsonify({"message":str(e.args[0])}), 400
  