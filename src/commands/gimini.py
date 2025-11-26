import click
from flask import Blueprint
import json
import pandas as pd
import numpy as np

from models.User import User

from models import db
import haversine as hs
from haversine import Unit
import math
from services.ExceptionService import ExceptionService
from shapely.geometry import shape
from shapely.wkt import dumps
from sqlalchemy import func
import geopandas as gpd
from shapely.geometry import MultiPolygon, MultiLineString, LineString
from shapely.ops import polygonize
from shapely.wkt import loads
from pyproj import Transformer
gimini = Blueprint('gimini', __name__)
import os
import re
import zipfile
import fiona
import math
from sqlalchemy import and_
from services.google_genai import process_single_description



@gimini.cli.command('demand-service')
@click.argument('descrition')
def demandeService(descrition) :
    question = process_single_description(descrition)
    print(question)