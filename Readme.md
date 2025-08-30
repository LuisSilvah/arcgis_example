# Projeto Arcgis

Exemplo de publicação de um arquivo GeoJSON como um serviço de feições no ArcGIS Online usando a API do ArcGIS para Python.

## Tecnologias

Utilizando Python 3.1 e as bibliotecas Arcgis 2.3.1 para integração

**Observação**: no momento, já existe a biblioteca Arcgis 2.4.0, porém como
alterou classes "críticas" para o projeto, e existe pouca documentação sobre
o uso das novas classes no momento (2.4.0 = nov/2024), utilizamos a versão 2.3.1

## Estrutura do repositório

- **config**: pasta com conexões para o arcgis online
- **helper**: arquivos com classes com metodos para auxilio no desenvolvimento
- **geojson**: arquivo usados para transitar/atualizar Arcgis Online (construção das Features)
- **logs**: arquivos para manter logs da aplicação

## Configuração do ambiente - Ubuntu 22+

### Docker

```bash
docker-compose up -d --build
```

```bash
docker exec -it arcgis_python bash
```

### Iniciar Python

```bash
python3 -m venv venv
```

```bash
source venv/bin/activate
```

```bash
# sudo apt update
# sudo apt install -y libkrb5-dev
# sudo apt install python3 python3-pip
# sudo apt install python3-dev libproj-dev proj-data proj-bin libgeos-dev

apt-get update && apt-get install -y \
    libkrb5-dev \
    krb5-multidev \
    python3-dev \
    build-essential \
    libproj-dev \
    proj-data \
    proj-bin \
    libgeos-dev \
    curl \
    postgresql-client \
    iputils-ping \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

pip install psycopg2-binary
pip install configparser
pip install arcgis==2.3.1

pip3 show arcgis

```

## Rodar Aplicação

```bash
python3 example/main.py
```

### Script validação da instalação

```python

import sys
import arcgis
from arcgis.gis import GIS
gis = GIS()
print("ArcGIS API for Python installed successfully!")

print("python version: " + sys.version)
print("arcgis version: " + arcgis.__version__)

```

```bash
python example/test.py
```

### Links de pesquisa Arcgis

Atenção: alguns dos links abaixo são da _latest version_

- https://github.com/Esri/arcgis-python-api/
- https://github.com/Esri/arcgis-python-api/blob/conference_talks/talks/DevSummit2024/Managing_Web_Maps_and_Layers_Using_ArcGIS_API_for_Python/Authoring_and_Editing_Webmap.ipynb
- https://developers.arcgis.com/python/latest/api-reference/arcgis.map.toc.html#map
- https://www.esri.com/pt-br/arcgis/products/arcgis-python-libraries/libraries/arcgis-api-python
- https://developers.arcgis.com/python/latest/guide/using-the-map-widget/
- https://developers.arcgis.com/python-2-3/guide/install-and-set-up/docker/
- https://developers.arcgis.com/python/latest/guide/overview24/
- https://developers.arcgis.com/python/latest/guide/managing-your-content/
- Fonte Esri Community: https://share.google/TGhCCWPcIjEzohzFE
