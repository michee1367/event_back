from flask import Blueprint
from controllers.giminiController import prompt
from hashlib import pbkdf2_hmac

gimini = Blueprint('gimini_route', __name__)
gimini.route('/prompt', methods=['POST'])(prompt)
