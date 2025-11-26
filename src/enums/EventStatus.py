from enum import Enum


class EventStatus(Enum):
    Pending = "1.En attente"
    Confirmed = "2.Confirmé"
    In_Progress = "3.En cours"
    Completed = "4.Terminé"
    Cancelled = "5.Annulé"
    Postponed = "6.Reporté"
    Awaiting_Payment = "7.En attente de paiement"
    Paid = "8.Payé"