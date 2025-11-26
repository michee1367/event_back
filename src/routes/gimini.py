from flask import Blueprint
from controllers.giminiController import prompt, chat, add_event
from hashlib import pbkdf2_hmac

gimini = Blueprint('gimini_route', __name__)
gimini.route('/prompt', methods=['POST'])(prompt)
gimini.route('/chat', methods=['POST'])(chat)
gimini.route('/services', methods=['POST'])(add_event)
