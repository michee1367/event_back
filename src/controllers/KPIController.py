import json
from flask import jsonify
from models import db
#, db
  
#from services.compress.model import get_search_model_compress
#from services.data_tempo import validate_data
  
#from services.import_file import get_data_import
#from services.data_tempo import get_records
#from services.form_service import insert_data
from services.ExceptionService import ExceptionService
from flask import request
from sqlalchemy import text
from flask import current_app, send_file, after_this_request
import os
#from services.import_file import upload_file
import shutil
from flask import Response


