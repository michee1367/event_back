from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Column, String, Date, DateTime, Float, Integer, DECIMAL, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models import db  # db = SQLAlchemy(app)
from models.User import User

class Service(db.Model):
    __tablename__ = "service"
    __fillables__ = ["nom","description","prix","type_service_id","qualite_service_id"]
    __showables__ = ["id", "nom","description","prix","type_service_id","qualite_service_id"]
    __rel_showables__= ["type_service", "qualite_service"]

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    prix = db.Column(db.Float, nullable=False)

    type_service_id = db.Column(db.Integer, db.ForeignKey("type_service.id"))
    qualite_service_id = db.Column(db.Integer, db.ForeignKey("qualite_service.id"))

    type_service = db.relationship("TypeService", back_populates="services")
    qualite_service = db.relationship("QualiteService", back_populates="services")
    events = db.relationship("Event", back_populates="service")
    
    def getWording(self) :
        wording = ""
        if self.type_service and getattr(self.type_service, "getWording"):
            wording = wording + "_" + self.type_service.getWording() + "_"
        if self.qualite_service and getattr(self.qualite_service, "getWording"):
            wording = wording + self.qualite_service.getWording() + "_"
        wording = wording + str(self.id)
        return wording

    def __repr__(self):
        return f"<Service {self.nom}>"
