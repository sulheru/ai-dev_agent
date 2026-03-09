def create_plan(goal: str) -> str:
    return (
        "1. Listar el directorio raíz del workspace.\n"
        "2. Verificar si existe README.md.\n"
        "3. Si no existe, crearlo con contenido mínimo.\n"
        "4. Validar el contenido de README.md.\n"
        "5. Registrar observaciones.\n"
        "6. Finalizar run con resumen."
    )
