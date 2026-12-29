from app.models.user import User


def get_my_profile(current_user: User) -> dict:
    """
    Return only the authenticated user's public profile.
    """

    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role
    }


def execute_tool(
    tool_name: str,
    current_user: User,
    arguments: dict
) -> dict:

    allowed_tools = {
        "get_my_profile": get_my_profile
    }

    if tool_name not in allowed_tools:
        raise ValueError("Tool not allowed")

    if arguments:
        raise ValueError("Unexpected tool arguments")

    return allowed_tools[tool_name](current_user)
