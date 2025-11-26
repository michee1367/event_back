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
    
    