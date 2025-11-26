from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Column, String, Date, DateTime, Float, Integer, DECIMAL, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models import db  # db = SQLAlchemy(app)

class QualiteService(db.Model):
    __tablename__ = "qualite_service"
    __fillables__ = ["client_id","nom"]
    __showables__ = ["id", "client_id","nom"]
    __rel_showables__= []

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)

    services = db.relationship("Service", back_populates="qualite_service")
    
    def getWording(self) :
        return self.nom

    def __repr__(self):
        return f"<QualiteService {self.nom}>"
