import json
import os
from datetime import datetime
from dotenv import load_dotenv
from strands import Agent
from strands_tools import calculator, current_time
from tools import estimar_costo_lambda, recomendar_arquitectura, buscar_servicio_aws, comparar_instancias_ec2

load_dotenv()

HISTORIAL_FILE = "historial.json"

SYSTEM_PROMPT = """
Eres CloudArquitecto, un experto en AWS con las siguientes capacidades:
- Estimar costos de servicios AWS (especialmente Lambda)
- Recomendar arquitecturas segun el caso de uso
- Buscar servicios AWS por categoria
- Realizar calculos matematicos
- Consultar la fecha y hora actual

Siempre:
1. Usa las herramientas cuando el usuario lo necesite
2. Explica brevemente tu razonamiento antes de dar la respuesta final
3. Responde siempre en espanol
"""


def cargar_historial() -> list:
    """Carga el historial desde historial.json si existe."""
    if os.path.exists(HISTORIAL_FILE):
        with open(HISTORIAL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def guardar_entrada(historial: list, pregunta: str, respuesta: str) -> None:
    """Agrega una entrada al historial y la persiste en historial.json."""
    historial.append({
        "timestamp": datetime.now().isoformat(),
        "pregunta": pregunta,
        "respuesta": respuesta,
    })
    with open(HISTORIAL_FILE, "w", encoding="utf-8") as f:
        json.dump(historial, f, ensure_ascii=False, indent=2)


def mostrar_resumen(historial: list) -> None:
    """Muestra un resumen del historial cargado."""
    if not historial:
        print("No hay historial previo.\n")
        return
    print(f"Historial cargado: {len(historial)} conversacion(es) previas.")
    for i, entrada in enumerate(historial[-3:], 1):
        ts = entrada["timestamp"][:16].replace("T", " ")
        pregunta = entrada["pregunta"][:60]
        print(f"  [{ts}] {pregunta}{'...' if len(entrada['pregunta']) > 60 else ''}")
    print()


agent = Agent(
    system_prompt=SYSTEM_PROMPT,
    tools=[
        estimar_costo_lambda,
        recomendar_arquitectura,
        buscar_servicio_aws,
        comparar_instancias_ec2,
        calculator,
        current_time,
    ],
)

print("=== CloudArquitecto con Herramientas ===")
historial = cargar_historial()
mostrar_resumen(historial)
print("Puedes preguntar sobre costos, arquitecturas y servicios AWS.")
print("Escribe 'salir' para terminar.\n")

while True:
    user_input = input("Tu: ").strip()
    if not user_input:
        continue
    if user_input.lower() == "salir":
        break
    print()
    respuesta = agent(user_input)
    guardar_entrada(historial, user_input, str(respuesta))
    print()
