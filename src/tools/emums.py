from sqlalchemy import Enum
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

def get_enums_from_model(model_class):
    enums = {}
    for column in model_class.__table__.columns:
        if isinstance(column.type, (Enum, PgEnum)):
            enum_class = column.type.enum_class
            enums[column.name] = [
                {"name": e.name, "value": e.value}
                for e in enum_class
            ]
    return enums
