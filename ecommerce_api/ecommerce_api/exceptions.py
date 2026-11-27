from rest_framework.views import exception_handler


def manejador_errores(exc, context):
    """Todos los errores de la API salen con el mismo formato."""
    response = exception_handler(exc, context)
    if response is None:  # errores inesperados (500): los maneja Django
        return None

    if isinstance(response.data, dict) and "detail" in response.data:
        mensaje = str(response.data["detail"])
        detalles = None
    else:
        mensaje = "Los datos enviados no son válidos."
        detalles = response.data

    response.data = {
        "error": {
            "codigo": response.status_code,
            "mensaje": mensaje,
            "detalles": detalles,
        }
    }
    return response