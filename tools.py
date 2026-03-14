from strands import tool


@tool
def estimar_costo_lambda(
    invocaciones_mes: int,
    duracion_ms: float,
    memoria_mb: int
) -> dict:
    """
    Estima el costo mensual de AWS Lambda.

    Args:
        invocaciones_mes: Número total de invocaciones por mes.
        duracion_ms: Duración promedio de cada invocación en milisegundos.
        memoria_mb: Memoria asignada a la función en MB (128 a 10240).

    Returns:
        Diccionario con el desglose de costos en USD.
    """
    # Precios AWS Lambda (us-east-1)
    PRECIO_POR_SOLICITUD = 0.20 / 1_000_000       # $0.20 por millón
    PRECIO_GB_SEGUNDO = 0.0000166667               # $0.0000166667 por GB-segundo
    SOLICITUDES_GRATIS = 1_000_000
    GB_SEGUNDOS_GRATIS = 400_000

    gb = memoria_mb / 1024
    segundos = duracion_ms / 1000
    gb_segundos = invocaciones_mes * gb * segundos

    inv_facturables = max(0, invocaciones_mes - SOLICITUDES_GRATIS)
    gbs_facturables = max(0, gb_segundos - GB_SEGUNDOS_GRATIS)

    costo_solicitudes = inv_facturables * PRECIO_POR_SOLICITUD
    costo_computo = gbs_facturables * PRECIO_GB_SEGUNDO
    total = costo_solicitudes + costo_computo

    return {
        "invocaciones": invocaciones_mes,
        "gb_segundos": round(gb_segundos, 2),
        "costo_solicitudes_usd": round(costo_solicitudes, 4),
        "costo_computo_usd": round(costo_computo, 4),
        "total_estimado_usd": round(total, 4),
    }


@tool
def recomendar_arquitectura(caso_de_uso: str) -> dict:
    """
    Devuelve una arquitectura AWS recomendada según el caso de uso.

    Args:
        caso_de_uso: Tipo de aplicación. Valores válidos:
                     api_rest, streaming, ml_inference, static_web, batch.

    Returns:
        Diccionario con los servicios recomendados y una descripción.
    """
    arquitecturas = {
        "api_rest": {
            "servicios": ["API Gateway", "Lambda", "DynamoDB", "Cognito"],
            "descripcion": "API serverless escalable con autenticación y base de datos NoSQL.",
        },
        "streaming": {
            "servicios": ["Kinesis Data Streams", "Lambda", "S3", "Glue"],
            "descripcion": "Ingesta y procesamiento de datos en tiempo real con almacenamiento en data lake.",
        },
        "ml_inference": {
            "servicios": ["SageMaker Endpoints", "API Gateway", "Lambda", "S3"],
            "descripcion": "Inferencia de modelos ML con endpoint administrado y acceso vía API.",
        },
        "static_web": {
            "servicios": ["S3", "CloudFront", "Route 53", "ACM"],
            "descripcion": "Sitio web estático con CDN global, dominio personalizado y HTTPS.",
        },
        "batch": {
            "servicios": ["AWS Batch", "ECR", "S3", "CloudWatch"],
            "descripcion": "Procesamiento por lotes con contenedores administrados y monitoreo.",
        },
    }

    caso = caso_de_uso.lower().strip()
    if caso not in arquitecturas:
        return {
            "error": f"Caso de uso '{caso_de_uso}' no reconocido.",
            "opciones_validas": list(arquitecturas.keys()),
        }

    return {"caso_de_uso": caso, **arquitecturas[caso]}


@tool
def buscar_servicio_aws(categoria: str) -> dict:
    """
    Lista los principales servicios AWS por categoría.

    Args:
        categoria: Categoría de servicios. Valores válidos:
                   compute, storage, database, ai, networking.

    Returns:
        Diccionario con la lista de servicios y sus descripciones.
    """
    catalogo: dict[str, dict] = {
        "compute": {
            "EC2": "Máquinas virtuales escalables en la nube.",
            "Lambda": "Ejecución de código serverless sin gestionar servidores.",
            "ECS": "Orquestación de contenedores Docker administrada.",
            "EKS": "Kubernetes administrado en AWS.",
            "Fargate": "Cómputo serverless para contenedores.",
        },
        "storage": {
            "S3": "Almacenamiento de objetos escalable y duradero.",
            "EBS": "Volúmenes de bloque para instancias EC2.",
            "EFS": "Sistema de archivos elástico compartido (NFS).",
            "Glacier": "Almacenamiento de archivos de bajo costo para backups.",
        },
        "database": {
            "RDS": "Bases de datos relacionales administradas (MySQL, PostgreSQL, etc.).",
            "DynamoDB": "Base de datos NoSQL serverless de alta performance.",
            "Aurora": "Base de datos relacional compatible con MySQL/PostgreSQL, alta disponibilidad.",
            "ElastiCache": "Caché en memoria con Redis o Memcached.",
            "Redshift": "Data warehouse para análisis a gran escala.",
        },
        "ai": {
            "Bedrock": "Modelos fundacionales de IA generativa como API.",
            "SageMaker": "Plataforma completa para entrenar y desplegar modelos ML.",
            "Rekognition": "Análisis de imágenes y video con IA.",
            "Comprehend": "Procesamiento de lenguaje natural (NLP).",
            "Textract": "Extracción de texto y datos de documentos.",
        },
        "networking": {
            "VPC": "Red privada virtual aislada en AWS.",
            "CloudFront": "CDN global para entrega de contenido.",
            "Route 53": "DNS escalable y registro de dominios.",
            "ELB": "Balanceador de carga administrado.",
            "Direct Connect": "Conexión dedicada entre on-premise y AWS.",
        },
    }

    cat = categoria.lower().strip()
    if cat not in catalogo:
        return {
            "error": f"Categoría '{categoria}' no reconocida.",
            "categorias_validas": list(catalogo.keys()),
        }

    return {"categoria": cat, "servicios": catalogo[cat]}


@tool
def comparar_instancias_ec2(instancia_1: str, instancia_2: str) -> dict:
    """
    Compara dos tipos de instancias EC2 por vCPUs, RAM y precio por hora.

    Args:
        instancia_1: Primer tipo de instancia EC2 (ej: t3.micro).
        instancia_2: Segundo tipo de instancia EC2 (ej: t3.small).

    Returns:
        Diccionario con la comparación de características y recomendación.
    """
    # Catálogo simplificado: (vCPUs, RAM GB, precio_hora USD us-east-1 Linux)
    catalogo: dict[str, dict] = {
        "t3.micro":    {"vcpus": 2,  "ram_gb": 1,    "precio_hora": 0.0104},
        "t3.small":    {"vcpus": 2,  "ram_gb": 2,    "precio_hora": 0.0208},
        "t3.medium":   {"vcpus": 2,  "ram_gb": 4,    "precio_hora": 0.0416},
        "t3.large":    {"vcpus": 2,  "ram_gb": 8,    "precio_hora": 0.0832},
        "t3.xlarge":   {"vcpus": 4,  "ram_gb": 16,   "precio_hora": 0.1664},
        "t3.2xlarge":  {"vcpus": 8,  "ram_gb": 32,   "precio_hora": 0.3328},
        "m5.large":    {"vcpus": 2,  "ram_gb": 8,    "precio_hora": 0.096},
        "m5.xlarge":   {"vcpus": 4,  "ram_gb": 16,   "precio_hora": 0.192},
        "m5.2xlarge":  {"vcpus": 8,  "ram_gb": 32,   "precio_hora": 0.384},
        "c5.large":    {"vcpus": 2,  "ram_gb": 4,    "precio_hora": 0.085},
        "c5.xlarge":   {"vcpus": 4,  "ram_gb": 8,    "precio_hora": 0.17},
        "c5.2xlarge":  {"vcpus": 8,  "ram_gb": 16,   "precio_hora": 0.34},
        "r5.large":    {"vcpus": 2,  "ram_gb": 16,   "precio_hora": 0.126},
        "r5.xlarge":   {"vcpus": 4,  "ram_gb": 32,   "precio_hora": 0.252},
    }

    i1 = instancia_1.lower().strip()
    i2 = instancia_2.lower().strip()
    no_encontradas = [i for i in [i1, i2] if i not in catalogo]

    if no_encontradas:
        return {
            "error": f"Instancia(s) no encontrada(s): {', '.join(no_encontradas)}",
            "instancias_disponibles": list(catalogo.keys()),
        }

    datos_1 = catalogo[i1]
    datos_2 = catalogo[i2]
    costo_mensual_1 = round(datos_1["precio_hora"] * 24 * 30, 2)
    costo_mensual_2 = round(datos_2["precio_hora"] * 24 * 30, 2)

    mas_economica = i1 if datos_1["precio_hora"] <= datos_2["precio_hora"] else i2
    mas_ram = i1 if datos_1["ram_gb"] >= datos_2["ram_gb"] else i2

    return {
        "comparacion": {
            i1: {**datos_1, "costo_mensual_usd": costo_mensual_1},
            i2: {**datos_2, "costo_mensual_usd": costo_mensual_2},
        },
        "resumen": {
            "mas_economica": mas_economica,
            "mas_ram": mas_ram,
            "diferencia_precio_hora_usd": round(
                abs(datos_1["precio_hora"] - datos_2["precio_hora"]), 4
            ),
            "diferencia_ram_gb": abs(datos_1["ram_gb"] - datos_2["ram_gb"]),
        },
    }
