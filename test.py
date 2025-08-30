import sys
import arcgis
from arcgis.gis import GIS

gis = GIS()
print("ArcGIS API for Python installed successfully!")

print("python version: " + sys.version)
print("arcgis version: " + arcgis.__version__)
