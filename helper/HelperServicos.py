from helper.HelperLog import HelperLog

from arcgis.features import FeatureLayerCollection, Feature, FeatureSet
from arcgis.geometry import project, Point

log = HelperLog()


fieldsPardrao = [
    {
        "name": "OBJECTID",
        "type": "esriFieldTypeOID",
        "alias": "OBJECTID",
        "nullable": False,
        "editable": False,
    },
    {
        "name": "GlobalID",
        "type": "esriFieldTypeGlobalID",
        "alias": "GlobalID",
        "sqlType": "sqlTypeOther",
        "length": 38,
        "nullable": False,
        "editable": False,
        "domain": None,
        "defaultValue": "NEWID() WITH VALUES",
    },
    {
        "name": "CreationDate",
        "type": "esriFieldTypeDate",
        "alias": "CreationDate",
        "sqlType": "sqlTypeOther",
        "length": 8,
        "nullable": True,
        "editable": False,
        "domain": None,
        "defaultValue": None,
        "precision": 1,
    },
    {
        "name": "Creator",
        "type": "esriFieldTypeString",
        "alias": "Creator",
        "sqlType": "sqlTypeOther",
        "length": 128,
        "nullable": True,
        "editable": False,
        "domain": None,
        "defaultValue": None,
    },
    {
        "name": "EditDate",
        "type": "esriFieldTypeDate",
        "alias": "EditDate",
        "sqlType": "sqlTypeOther",
        "length": 8,
        "nullable": True,
        "editable": False,
        "domain": None,
        "defaultValue": None,
        "precision": 1,
    },
    {
        "name": "Editor",
        "type": "esriFieldTypeString",
        "alias": "Editor",
        "sqlType": "sqlTypeOther",
        "length": 128,
        "nullable": True,
        "editable": False,
        "domain": None,
        "defaultValue": None,
    },
]


class HelperServicos:

    def __init__(self, gis, config):
        self.gis = gis
        self.config = config

    def buscar_servico(self):
        """Busca um serviço de feições existente pelo nome."""
        search_result = self.gis.content.search(
            query=f'title:"{self.config["serviceNome"]}" AND type:"Feature Service"',
            max_items=1,
        )

        if search_result:
            feature_service = search_result[0]
            return {"url": feature_service.url, "itemId": feature_service.id}
        else:
            return {}

    def create_service(self):
        """Cria um serviço de feições vazio no ArcGIS Online."""
        service_params = {
            "name": self.config["serviceNome"],
            "description": "Feature Service com múltiplas camadas",
            "capabilities": "Query,Create,Delete,Update,Editing,Sync,Extract",
            "spatialReference": self.config["spatialReference"],
            "allowGeometryUpdates": True,
            "allowTrueCurvesUpdates": False,
        }

        feature_service = self.gis.content.create_service(
            name=self.config["serviceNome"],
            service_type="featureService",
            create_params=service_params,
        )

        if feature_service:
            return {"url": feature_service.url, "itemId": feature_service.id}
        else:
            return {}

    def create_layer_definition(self, layer_name, geometry_type, fields):
        """Cria a definição de uma camada para o serviço de feições."""
        try:
            fields.extend(fieldsPardrao)

            layer_definition = {
                "name": layer_name,
                "geometryType": geometry_type,
                "objectIdField": "OBJECTID",  # chave primária automática
                "fields": fields,
                "spatialReference": self.config["spatialReference"],
            }
            return layer_definition
        except Exception as e:
            log.registrar(f"Erro ao criar definição da camada: {e}", "error")
            return None

    def create_feature_collection(self, feature_service_url, layers):
        """Adiciona camadas a um serviço de feições existente."""
        try:
            flc = FeatureLayerCollection(feature_service_url, self.gis)
            response = flc.manager.add_to_definition({"layers": layers})
            return {
                "success": response.get("success", False),
                "flc": flc,
                "response": response,
            }
        except Exception as e:
            log.registrar(
                f"Erro ao criar FeatureCollection: {e}",
                "error",
            )
            return {"success": False, "error": str(e)}

    def create_feature_layer_item(self, layer, geojson_data):
        """Cria um item de camada de feição a partir de um GeoJSON."""
        features = geojson_data.get("features", [])
        if not features:
            log.registrar("Nenhuma feature encontrada no GeoJSON.", "error")
            return None

        for feature in features:
            if "geometry" not in feature or feature["geometry"] is None:
                log.registrar("Feature sem geometria encontrada no GeoJSON.", "error")
                return None

            coords = feature["geometry"]["coordinates"]

            # Projeção de 4326 para 3857
            point_4326 = {
                "x": coords[0],
                "y": coords[1],
                "spatialReference": self.config["spatialReference"],
            }
            point_3857 = project([point_4326], in_sr=4326, out_sr=3857)[0]
            point_geometry = Point(point_3857)

            # Pontos com spatialReference 4326 com erros
            # point_geometry = Point(
            #     {
            #         "x": coords[0],
            #         "y": coords[1],
            #         "spatialReference": self.config["spatialReference"],
            #     }
            # )
            feature = Feature(geometry=point_geometry, attributes=feature["properties"])
            fs = FeatureSet([feature])
            result = layer.edit_features(adds=fs)

            if "addResults" in result and result["addResults"][0]["success"]:
                log.registrar(
                    f"Feature adicionada com sucesso: OBJECTID {result['addResults'][0]['objectId']}",
                    "success",
                )
            else:
                log.registrar(f"Erro ao adicionar feature: {result}", "error")
