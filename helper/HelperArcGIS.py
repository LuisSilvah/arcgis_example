import sys
import os
import configparser as cp

from arcgis.gis import GIS

from helper.HelperLog import HelperLog

log = HelperLog()


class HelperArcGIS:

    def __init__(self):
        config_path = "/app/example/config/configdb.ini"

        self.parser = cp.ConfigParser()
        self.parser.read(config_path)

    def help_versao_gis(self):
        """Retorna a versão do ArcGIS API for Python e do Python."""
        try:
            import arcgis

            return {"system": sys.version, "arcgis": arcgis.__version__}

        except ImportError:
            log.registrar(
                f"ArcGIS API for Python não está instalada neste ambiente.",
                "error",
            )

    def get_conn_param(self, param):
        """Obtém os parâmetros de conexão do arquivo de configuração."""

        conn_params = {
            "url": self.parser.get(param, "host"),
            "username": self.parser.get(param, "username"),
            "password": self.parser.get(param, "password"),
        }

        return conn_params

    def conecta_arcgis(self, param):
        """Conecta ao ArcGIS Online usando parâmetros do arquivo de configuração."""
        try:
            conn_param = self.get_conn_param(param)
            gis = GIS(conn_param["url"], conn_param["username"], conn_param["password"])
            return gis
        except Exception as e:
            log.registrar(
                f"Erro ao conectar ao ArcGIS Online: {e}",
                "error",
            )
            return None

    def listar_arquivos_geojson(self, pasta):
        """Lista arquivos .geojson no diretório especificado."""
        files = [f for f in os.listdir(pasta) if f.endswith(".geojson")]
        if not files:
            print("Nenhum arquivo .geojson encontrado na pasta atual.")
            return None
        print("Arquivos GeoJSON disponíveis:")
        for idx, file in enumerate(files, start=1):
            print(f"{idx}. {file}")
        return files

    def validar_geojson(self, geojson_data):
        """
        Verifica se o GeoJSON está conforme os padrões OGC.
        Retorna True se válido, caso contrário, uma mensagem de erro.
        """
        if not isinstance(geojson_data, dict):
            return False, "GeoJSON inválido: o arquivo não é um objeto JSON."

        if "type" not in geojson_data or geojson_data["type"] != "FeatureCollection":
            return (
                False,
                "GeoJSON inválido: o campo 'type' deve ser 'FeatureCollection'.",
            )

        if "features" not in geojson_data or not isinstance(
            geojson_data["features"], list
        ):
            return False, "GeoJSON inválido: o campo 'features' deve ser uma lista."

        for feature in geojson_data["features"]:
            if "type" not in feature or feature["type"] != "Feature":
                return (
                    False,
                    "GeoJSON inválido: cada item em 'features' deve ter 'type' igual a 'Feature'.",
                )
            if "geometry" not in feature:
                return (
                    False,
                    "GeoJSON inválido: cada 'Feature' deve conter o campo 'geometry'.",
                )
            geometry = feature["geometry"]
            if "type" not in geometry or "coordinates" not in geometry:
                return (
                    False,
                    "GeoJSON inválido: 'geometry' deve conter os campos 'type' e 'coordinates'.",
                )

        return True, "GeoJSON válido conforme os padrões OGC."

    def save_json_to_file(self, data, file_path):
        """Salva um dicionário JSON em um arquivo."""
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                import json

                json.dump(dict(data), f, indent=4, ensure_ascii=False)
            log.registrar(f"Arquivo salvo em: {file_path}", "info")
        except Exception as e:
            log.registrar(f"Erro ao salvar arquivo JSON: {e}", "error")
