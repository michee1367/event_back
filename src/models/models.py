from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class TypeService(db.Model):
    __tablename__ = "type_service"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)

    services = db.relationship("Service", back_populates="type_service")

    def __repr__(self):
        return f"<TypeService {self.nom}>"


class QualiteService(db.Model):
    __tablename__ = "qualite_service"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)

    services = db.relationship("Service", back_populates="qualite_service")

    def __repr__(self):
        return f"<QualiteService {self.nom}>"


class Client(db.Model):
    __tablename__ = "client"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    numero_telephone = db.Column(db.String(50), nullable=False)

    events = db.relationship("Event", back_populates="client")

    def __repr__(self):
        return f"<Client {self.nom}>"


class Service(db.Model):
    __tablename__ = "service"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    prix = db.Column(db.Float, nullable=False)

    type_service_id = db.Column(db.Integer, db.ForeignKey("type_service.id"))
    qualite_service_id = db.Column(db.Integer, db.ForeignKey("qualite_service.id"))

    type_service = db.relationship("TypeService", back_populates="services")
    qualite_service = db.relationship("QualiteService", back_populates="services")
    events = db.relationship("Event", back_populates="service")

    def __repr__(self):
        return f"<Service {self.nom}>"


class Event(db.Model):
    __tablename__ = "event"

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(db.Integer, db.ForeignKey("client.id"))
    service_id = db.Column(db.Integer, db.ForeignKey("service.id"))

    date = db.Column(db.DateTime, default=datetime.utcnow)
    lieux = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    montant_paye = db.Column(db.Float, default=0.0)
    etat_service = db.Column(db.String(50), nullable=False)

    client = db.relationship("Client", back_populates="events")
    service = db.relationship("Service", back_populates="events")

    def __repr__(self):
        return f"<Event {self.id}>"
