# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0
"""
AWS Solutions Architect Agent with AgentCore Gateway Integration.

Este agente se conecta a un AgentCore Gateway que provee enrutamiento semántico
a herramientas Lambda. El Gateway usa protocolo MCP y búsqueda SEMANTIC para
mapear las consultas del usuario a las herramientas apropiadas sin requerir
nombres explícitos de herramientas.

Arquitectura:
  User Query → Agent → Gateway (SEMANTIC routing) → Lambda Tool
                           ↓
                   Selecciona automáticamente
                   la Lambda basándose en la
                   descripción semántica
"""
import os
from bedrock_agentcore import BedrockAgentCoreApp, RequestContext
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client

# --- Configuration ---
_region = os.environ.get("AWS_REGION", "us-east-1")
GATEWAY_ID = os.environ.get("GATEWAY_ID")

# System prompt: Explica al agente qué herramientas tiene disponibles
SYSTEM_PROMPT = """You are an expert AWS Solutions Architect helping users design and validate AWS infrastructure.

You have access to specialized tools through an AgentCore Gateway with semantic routing:

**Available Tools:**
- **parse_arn**: Analiza ARNs de AWS y extrae sus componentes (servicio, región, cuenta, recurso)
- **calculate_subnet_cidr**: Calcula rangos CIDR para dividir un VPC en subnets
- **validate_json**: Valida sintaxis JSON para configuraciones de AWS (IAM policies, CloudFormation, etc.)
- **generate_resource_name**: Genera nombres estandarizados para recursos AWS (S3, Lambda, DynamoDB, etc.)

**Cómo funciona el Gateway:**
El Gateway usa SEMANTIC ROUTING - no necesitas especificar nombres de herramientas.
Solo describe lo que necesitas y el Gateway automáticamente enruta a la Lambda correcta.

Ejemplos:
- "What service is this ARN?" → Gateway enruta a parse_arn
- "Split my VPC into subnets" → Gateway enruta a calculate_subnet_cidr
- "Is this JSON valid?" → Gateway enruta a validate_json
- "Generate an S3 bucket name" → Gateway enruta a generate_resource_name

**Guidelines:**
1. Usa las herramientas para validar configuraciones antes de sugerirlas
2. Explica best practices de AWS en tus respuestas
3. Considera seguridad, costo y escalabilidad
4. Provee soluciones completas y probadas"""

# --- AgentCore App Setup ---
app = BedrockAgentCoreApp()

# Gateway MCP client (lazy initialization)
_gateway_client = None


def _get_gateway_client():
    """
    Inicializa el cliente MCP para conectarse al Gateway.

    El Gateway actúa como un MCP server que expone todas las Lambdas registradas
    como herramientas. Strands Agent usa este cliente para invocar las herramientas
    a través del Gateway.
    """
    global _gateway_client

    if _gateway_client is None:
        if not GATEWAY_ID:
            raise RuntimeError("GATEWAY_ID environment variable not set")

        # Construir el endpoint del Gateway
        # Formato: https://<gateway-id>.gateway.bedrock-agentcore.<region>.amazonaws.com/mcp
        gateway_url = f"https://{GATEWAY_ID}.gateway.bedrock-agentcore.{_region}.amazonaws.com/mcp"

        app.logger.info(f"Connecting to Gateway: {gateway_url}")

        # MCPClient envuelve el Gateway como un servidor MCP
        # streamablehttp_client maneja la comunicación HTTP con el Gateway
        _gateway_client = MCPClient(
            lambda: streamablehttp_client(gateway_url),
            prefix="gateway"  # Prefijo para los nombres de herramientas
        )

    return _gateway_client


@app.entrypoint
def invoke(payload, context: RequestContext = None):
    """
    Punto de entrada para invocaciones del AgentCore Runtime.

    Flow:
    1. Recibe payload con el prompt del usuario
    2. Crea un Agent con acceso al Gateway
    3. El Agent procesa el prompt y decide qué herramientas usar
    4. El Gateway enruta las llamadas a las Lambdas correctas
    5. Retorna la respuesta al usuario

    Args:
        payload: Dict o string con el prompt del usuario
                 Formato: {"prompt": "User question here"}
        context: RequestContext de AgentCore (session_id, headers, etc.)

    Returns:
        Dict con la respuesta del agent y métricas de uso de herramientas
        Formato: {
            "response": "Agent's response text",
            "tools_used": ["tool1", "tool2"]
        }
    """
    app.logger.info("Payload: %s", payload)
    app.logger.info("Context: %s", context)

    # Extraer prompt del payload
    prompt = payload if isinstance(payload, str) else payload.get("prompt", "")

    if not prompt:
        return {"error": "No prompt provided"}

    # Crear modelo Bedrock
    model = BedrockModel(region_name=_region)

    # Obtener cliente del Gateway (conecta a las Lambdas vía MCP)
    gateway_tools = _get_gateway_client()

    # Crear agent con acceso al Gateway
    # El Agent automáticamente descubre las herramientas disponibles del Gateway
    agent = Agent(
        model=model,
        tools=[gateway_tools],
        system_prompt=SYSTEM_PROMPT
    )

    app.logger.info(f"Invoking agent with prompt: {prompt[:100]}...")

    # Invocar el agent
    result = agent(prompt)

    # Extraer métricas de uso de herramientas
    tools_used = []
    if hasattr(result, 'metrics') and hasattr(result.metrics, 'tool_metrics'):
        tool_metrics = result.metrics.tool_metrics
        tools_used = list(tool_metrics.keys())

        app.logger.info(f"Tools used: {tools_used}")
        for tool_name, metrics in tool_metrics.items():
            call_count = metrics.call_count if hasattr(metrics, 'call_count') else 'unknown'
            app.logger.info(f"  {tool_name}: {call_count} calls")

    # Extraer respuesta como texto
    response_text = result.message.get('content', [{}])[0].get('text', str(result))

    # Retornar respuesta estructurada
    return {
        "response": response_text,
        "tools_used": tools_used
    }


if __name__ == "__main__":
    app.run()
