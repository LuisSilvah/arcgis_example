import time
import json
import os

from helper.HelperArcGIS import HelperArcGIS
from helper.HelperLog import HelperLog
from helper.HelperServicos import HelperServicos

from arcgis.features import FeatureLayer, FeatureLayerCollection

arcgis = HelperArcGIS()
log = HelperLog()

# Descrição: Exemplo de publicação de um arquivo GeoJSON como um serviço de feições no ArcGIS Online usando a API do ArcGIS para Python.

# OBSERVAÇÃO: Certifique-se de que o geoJson seja de pontos (Point) e não de polígonos (Polygon) ou linhas (LineString).
# Codigo testado e validado apenas para pontos (Point).

# Autor: Luis Gustavo
# Data: 29/08/2025
# GitHub: https://github.com/LuisSilvah
# Contato: luis.gustavo@proceshub.com


def config_arcgis():
    """Gera a configuração para o serviço de feições no ArcGIS Online."""

    ts = str(int(time.time() * 1000))

    config = {
        "serviceNome": f"feature_service_{ts}",
        "spatialReference": {"wkid": 102100, "latestWkid": 3857},
        # "spatialReference": {"wkid": 4326, "latestWkid": 4326},
        "pasta": "/app/example/geojson",
    }

    return config


def selecionar_arquivo_geojson(config):
    # Listar GeoJSONs disponíveis
    geojsonArquivos = arcgis.listar_arquivos_geojson(config["pasta"])
    if not geojsonArquivos:
        return

    # Seleção do arquivo
    choice = input(f"Selecione o arquivo (1-{len(geojsonArquivos)}): ")
    if not choice.isdigit() or int(choice) not in range(1, len(geojsonArquivos) + 1):
        log.registrar("Escolha inválida.", "error")
        return

    # Carregar GeoJSON
    geojson_path = f'{config["pasta"]}/{geojsonArquivos[int(choice) - 1]}'
    with open(geojson_path, "r", encoding="utf-8") as gf:
        geojson_data = json.load(gf)
    log.registrar(f"GeoJSON '{geojson_path}' carregado com sucesso.", "info")

    # Validar GeoJSON
    is_valid, message = arcgis.validar_geojson(geojson_data)
    if not is_valid:
        log.registrar(f"Erro na validação do GeoJSON: {message}", "error")
        return

    return geojson_path, geojson_data


def create_feature():
    # 1) Versão
    versao = arcgis.help_versao_gis()

    # Conexão ao ArcGIS Online
    gis = arcgis.conecta_arcgis("arcgis")

    if gis is None:
        log.registrar("Conexão ao ArcGIS Online falhou.", "error")
        return

    log.registrar(
        f"""Configuração do Ambiente
            \nPython version: {versao["system"]}
            \nArcGIS API for Python version: {versao["arcgis"]}
            \n\n--- Arcgis:
            \nLogado como: {gis.properties.user.username}
            \nOrg ID: {gis.properties.user.orgId}
        """,
        "info",
    )

    try:
        # Configuração
        config = config_arcgis()
        servicos = HelperServicos(gis, config)
        geojson_path, geojson_data = selecionar_arquivo_geojson(config)

        # Buscar serviço de feições existente
        findFeatureService = servicos.buscar_servico()

        if not findFeatureService:
            while True:
                print("\n===== MENU =====")
                print(
                    "1 - Exemplo 01 - Envio de GeoJSON diretamente Feature service + geojson (Funciona para alterações de pontos via arcgis online)"
                )
                print(
                    "2 - Exemplo 02 - Criação de Feature Service + Feature Collection + Feature Layer (Precisa fazer a projeção dos pontos)"
                )
                print("3 - Sair")

                opcao = input("Escolha uma opção: ")

                if opcao == "1":
                    # 1) Primeira maneira: publicar o GeoJSON diretamente (funciona para alterações de pontos)

                    geojson_item = gis.content.add(
                        {
                            "type": "GeoJson",
                            "title": config["serviceNome"],
                            "tags": "GeoJSON, Argis Exemplo",
                        },
                        data=geojson_path,
                    )
                    log.registrar("GeoJSON enviado com sucesso.")

                    # Publicar como Feature Layer
                    feature_layer_item = geojson_item.publish(
                        publish_parameters={"name": config["serviceNome"]}
                    )
                    log.registrar(f"Feature Layer publicado: {feature_layer_item.url}")

                    break
                elif opcao == "2":
                    # 2) Segunda maneira: criar serviço de feições e adicionar camadas (precisa fazer a projeção dos pontos)

                    # Feature Service não encontrado, criando um novo
                    createFeatureService = servicos.create_service()

                    if createFeatureService:
                        log.registrar(
                            f'Serviço de feições "{config["serviceNome"]}" criado com sucesso.',
                            "success",
                        )

                        # Definir campos adicionais, se necessário
                        field = [
                            {
                                "name": "CODIGO",
                                "type": "esriFieldTypeString",
                                "alias": "CODIGO",
                                "length": 50,
                                "nullable": True,
                                "editable": True,
                            }
                        ]

                        # Camadas a serem criadas
                        layers = []

                        layer_amostra = servicos.create_layer_definition(
                            "PONTOS", "esriGeometryPoint", field
                        )

                        layers.append(layer_amostra)

                        # Criar Feature Collection
                        createFeatureCollection = servicos.create_feature_collection(
                            createFeatureService["url"], layers
                        )

                        # Verificar se a Feature Collection foi criada com sucesso
                        if createFeatureCollection["success"]:
                            flc = createFeatureCollection["flc"]

                            for layer in flc.layers:
                                arcgis.save_json_to_file(
                                    layer.properties,
                                    f'{config["pasta"]}/layer_{layer.properties.id}.json',
                                )

                                # Adicionar features do GeoJSON à camada
                                servicos.create_feature_layer_item(layer, geojson_data)

                    else:
                        log.registrar(
                            f'Falha ao criar o serviço de feições "{config["serviceNome"]}".',
                            "error",
                        )

                    break
                elif opcao == "3":
                    print("Saindo...")
                    break
                else:
                    print("Opção inválida! Tente novamente.")

        else:
            log.registrar(
                f'Serviço de feições "{config["serviceNome"]}" encontrado com Item ID: {findFeatureService["itemId"]}',
                "info",
            )

    except Exception as e:
        log.registrar(f"Erro no processo: {e}", "error")


def buscar_feature_layer():
    # 1) Versão
    versao = arcgis.help_versao_gis()

    # Conexão ao ArcGIS Online
    gis = arcgis.conecta_arcgis("arcgis")

    if gis is None:
        log.registrar("Conexão ao ArcGIS Online falhou.", "error")
        return

    log.registrar(
        f"""Configuração do Ambiente
            \nPython version: {versao["system"]}
            \nArcGIS API for Python version: {versao["arcgis"]}
            \n\n--- Arcgis:
            \nLogado como: {gis.properties.user.username}
            \nOrg ID: {gis.properties.user.orgId}
        """,
        "info",
    )

    try:
        # Configuração
        config = config_arcgis()

        service_nome = input("Digite o nome do serviço a ser buscado: ")
        indice_layer_str = input("Digite o índice da camada (geralmente 0): ")

        # Se não digitar nada, usa 0 como padrão
        indice_layer = int(indice_layer_str) if indice_layer_str.strip() != "" else 0

        feature_layer_url = f"https://services3.arcgis.com/{gis.properties.user.orgId}/arcgis/rest/services/{service_nome}/FeatureServer/{indice_layer}"
        layer = FeatureLayer(feature_layer_url, gis)

        print(f"URL da camada: {layer.url}")
        print(f"ID da camada: {layer.properties['id']}")
        print(f"Título da camada: {layer.properties['name']}")

        # Buscar todas as features
        features = layer.query(where="1=1").features
        print(f"Total de features: {len(features)}\n")

        # Exibir extent da camada
        if "extent" in layer.properties:
            extent = layer.properties["extent"]
            print("Extent da camada:")
            print(f"XMin: {extent['xmin']}")
            print(f"YMin: {extent['ymin']}")
            print(f"XMax: {extent['xmax']}")
            print(f"YMax: {extent['ymax']}")
            print(f"Spatial Reference: {extent['spatialReference']}")
        else:
            print("Layer não possui extent definido.")

        # Exibir extent de cada feature
        for i, f in enumerate(features, start=1):
            geom = f.geometry

            codigo = f.attributes.get("CODIGO", "Sem CODIGO")

            if not geom:
                print(f"Feature {i} | Ponto: {codigo}: sem geometria")
                continue

            # Ponto
            if "x" in geom and "y" in geom:
                xmin = xmax = geom["x"]
                ymin = ymax = geom["y"]

            # Polígono ou polilinha
            elif "rings" in geom:
                xs = [p[0] for ring in geom["rings"] for p in ring]
                ys = [p[1] for ring in geom["rings"] for p in ring]
                xmin, xmax = min(xs), max(xs)
                ymin, ymax = min(ys), max(ys)

            elif "paths" in geom:  # polilinha
                xs = [p[0] for path in geom["paths"] for p in path]
                ys = [p[1] for path in geom["paths"] for p in path]
                xmin, xmax = min(xs), max(xs)
                ymin, ymax = min(ys), max(ys)

            else:
                print(f"Feature {i} | Ponto: {codigo}: geometria desconhecida")
                continue

            sr = geom.get(
                "spatialReference", layer.properties["extent"]["spatialReference"]
            )

            print(f"Feature {i} | Ponto: {codigo} extent:")
            print(f"  XMin: {xmin}")
            print(f"  YMin: {ymin}")
            print(f"  XMax: {xmax}")
            print(f"  YMax: {ymax}\n")
            print(f"  Spatial Reference: {sr}\n")

        layer_properties = dict(layer.properties)
        arcgis.save_json_to_file(
            layer_properties,
            f'{config["pasta"]}/{service_nome}_layer_{indice_layer}.json',
        )

    except Exception as e:
        log.registrar(f"Erro no processo: {e}", "error")


def buscar_feature_service():
    # 1) Versão
    versao = arcgis.help_versao_gis()

    # Conexão ao ArcGIS Online
    gis = arcgis.conecta_arcgis("arcgis")

    if gis is None:
        log.registrar("Conexão ao ArcGIS Online falhou.", "error")
        return

    log.registrar(
        f"""Configuração do Ambiente
            \nPython version: {versao["system"]}
            \nArcGIS API for Python version: {versao["arcgis"]}
            \n\n--- Arcgis:
            \nLogado como: {gis.properties.user.username}
            \nOrg ID: {gis.properties.user.orgId}
        """,
        "info",
    )

    try:
        # Configuração
        config = config_arcgis()

        service_nome = input("Digite o nome do serviço a ser buscado: ")

        flc_url = f"https://services3.arcgis.com/{gis.properties.user.orgId}/arcgis/rest/services/{service_nome}/FeatureServer"
        flc = FeatureLayerCollection(flc_url, gis)

        for layer in flc.layers:
            print("\n--- LAYER ---")
            print(f"URL da camada: {layer.url}")
            print(f"ID da camada: {layer.properties.id}")
            print(f"Título da camada: {layer.properties.name}")

        layer_properties = dict(flc.properties)
        arcgis.save_json_to_file(
            layer_properties,
            f'{config["pasta"]}/{service_nome}_service.json',
        )

    except Exception as e:
        log.registrar(f"Erro no processo: {e}", "error")


if __name__ == "__main__":
    log.limpar(todos_logs=True)

    while True:
        print("\n===== MENU =====")
        print("1 - Buscar Feature Layer")
        print("2 - Buscar Feature Service")
        print("3 - Criar Feature Service")
        print("4 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            buscar_feature_layer()
        elif opcao == "2":
            buscar_feature_service()
        elif opcao == "3":
            create_feature()
        elif opcao == "4":
            print("Saindo...")
            break
        else:
            print("Opção inválida! Tente novamente.")
