from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Enum as PgEnum,
    Column, String, Date, DateTime, Float, Integer, DECIMAL, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from enums.ModePayment import ModePayment
from sqlalchemy.orm import relationship
from models import db  # db = SQLAlchemy(app)

class Client(db.Model):
    __tablename__ = "client"
    __fillables__ = ["nom","nom","numero_telephone"]
    __showables__ = ["id", "nom","nom","numero_telephone"]
    __rel_showables__= []

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    numero_telephone = db.Column(db.String(50), nullable=False)

    events = db.relationship("Event", back_populates="client")
    
    def getWording(self) :
        return self.nom

    def __repr__(self):
        return f"<Client {self.nom}>"
