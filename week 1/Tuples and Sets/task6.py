admin_permissions = {"read", "write", "delete", "manage_users", "export_data"}
editor_permissions = {"read", "write", "export_data"}

user_role_permissions = editor_permissions
required_permission = "delete"

can_perform_action = required_permission in user_role_permissions
print("\n6. Can editor perform 'delete' action?:", can_perform_action)