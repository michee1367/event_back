from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Column, String, Date, DateTime, Float, Integer, DECIMAL, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models import db  # db = SQLAlchemy(app)
from models.User import User

class TypeService(db.Model):
    __tablename__ = "type_service"
    __fillables__ = ["nom"]
    __showables__ = ["id", "nom"]
    __rel_showables__= []

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)

    services = db.relationship("Service", back_populates="type_service")
    events = db.relationship("Event", back_populates="typeService")
    
    def getWording(self) :
        return self.nom

    def __repr__(self):
        return f"<TypeService {self.nom}>"
