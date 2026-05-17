# OpenClaw Auto-Correcting Terminal Assistant Skill

Este proyecto proporciona un skill de ejecución de terminal y consola interactiva diseñado específicamente para el agente de IA **OpenClaw**. Permite al LLM ejecutar tareas de compilación, control de repositorios Git, verificación de logs o ejecución de scripts en el sistema local de forma segura, con una capacidad nativa de diagnóstico y auto-corrección de errores de consola.

## Características Destacadas

*   **Sandbox y Validación de Seguridad (`is_command_safe`)**: Protege la integridad del sistema operativo local bloqueando activamente operadores de encadenamiento e inyección de datos (`>`, `>>`, `|`) para prevenir la sobreescritura maliciosa de archivos.
    *   Contiene una lista negra estricta de comandos administrativos y potencialmente destructivos: `rm`, `sudo`, `su`, `mkfs`, `reboot`, `shutdown`, `chmod`, `chown` y `dd`.
    *   Usa expresiones regulares con límites de palabras exactos (`\bword\b`) para no bloquear falsos positivos (por ejemplo, permite el comando `format` aunque contenga las letras `rm`).
*   **Prevención de Bloqueos (Timeout de 10s)**: Todos los procesos se lanzan con un límite estricto de **10 segundos** mediante `subprocess.run()`. Si una tarea entra en bucle o requiere interacción humana, el proceso se termina inmediatamente y se notifica de forma limpia en JSON.
*   **Flujo de Autocorrección Dirigido**: Al capturar y separar el `stdout` y el `stderr` en un diccionario estructurado, se le permite al LLM comprender exactamente el origen de un error. La descripción del skill programa al LLM para que, en caso de fallar el `returncode` (distinto de 0), analice el error de consola, arregle la sintaxis defectuosa del comando y ofrezca la versión corregida al usuario.
*   **Auto-Registro en OpenClaw**: Al iniciar en el puerto `5005`, la aplicación FastAPI `POSTea` automáticamente la definición y la lógica de la herramienta al Gateway de OpenClaw (`http://127.0.0.1:18789/api/tools/register`).

## Estructura del Proyecto

```text
openclaw_terminal_assistant_skill/
├── README.md
├── requirements.txt
├── terminal_tools.py
└── main.py
```

## Guía de Configuración e Inicio Rápido

1. Instala las dependencias necesarias:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecuta el microservicio local:
   ```bash
   python main.py
   ```

El servidor local se iniciará en `http://127.0.0.1:5005` y enlazará las habilidades de manera transparente en el OpenClaw Gateway.
