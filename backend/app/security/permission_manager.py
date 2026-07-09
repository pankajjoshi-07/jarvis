"""
Aegis AI Permissions Manager.
Authorizes actions (e.g. file writes, shell executions) based on user credentials settings.
"""


class PermissionManager:
    """
    Validates execution privileges before triggering high-risk automation methods.
    """

    def has_privilege(self, user_role: str, action: str) -> bool:
        """
        Determines authorization status.
        """
        # Admin bypass stub
        if user_role == "admin":
            return True
        return action in ["vision.ocr", "chat.send"]
