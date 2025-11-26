from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Enum as PgEnum,
    Column, String, Date, DateTime, Float, Integer, DECIMAL, ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models import db  # db = SQLAlchemy(app)
from models.User import User
from enums.EventStatus import EventStatus

class Event(db.Model):
    __tablename__ = "event"
    __fillables__ = ["client_id","service_id","date","lieux","description","montant_paye","etat_service", "devise"]
    __showables__ = ["id", "client_id","service_id","date","lieux","description","montant_paye", "etat_service", "historique", "devise"]
    __rel_showables__= ["client", "service"]

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(db.Integer, db.ForeignKey("client.id"))
    service_id = db.Column(db.Integer, db.ForeignKey("service.id"))
    type_service_id = db.Column(db.Integer, db.ForeignKey("type_service.id"))

    date = db.Column(db.DateTime)
    lieux = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    montant_paye = db.Column(db.Float, default=0.0)
    devise = db.Column(db.String(255), default="USD")
    etat_service = db.Column(PgEnum(EventStatus, name="etat_service", create_type=True), default=EventStatus.Pending)

    client = db.relationship("Client", back_populates="events")
    service = db.relationship("Service", back_populates="events")
    typeService = db.relationship("TypeService", back_populates="events")
    historique = db.Column(db.Text, nullable=True)
    
    def getWording(self) :
        wording = ""
        if self.client and getattr(self.client, "getWording"):
            wording = wording + "_" + self.client.getWording() + "_"
        if self.service and getattr(self.service, "getWording"):
            wording = wording + self.service.getWording() + "_"
        wording = wording + str(self.id)
        return wording

    def __repr__(self):
        return f"<Event {self.id}>"
