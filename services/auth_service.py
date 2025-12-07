class AuthService:
    def __init__(self, auth_repo):
        self.auth_repo = auth_repo
        self.current_user = None

    def login(self, username, password):
        """
        Authenticates user.
        Returns: (success, user_obj_or_error_msg)
        """
        user = self.auth_repo.login_user(username, password)
        if user:
            self.current_user = user
            return True, user
        else:
            return False, "اسم المستخدم أو كلمة المرور غير صحيحة"

    def has_permission(self, user_perms, required_perm):
        if not required_perm:
            return True
        if not user_perms:
            return False

        # If user_perms is a string, split it
        if isinstance(user_perms, str):
            perms = [p.strip() for p in user_perms.split(",")]
        else:
            perms = user_perms

        if "all" in perms or "admin" in perms:
            return True

        return required_perm in perms

    def get_user_by_id(self, uid):
        return self.auth_repo.get_user_by_id(uid)

    def get_system_users(self):
        return self.auth_repo.get_system_users()

    def create_system_user(self, username, password, perms):
        return self.auth_repo.create_system_user(username, password, perms)

    def delete_system_user(self, user_id):
        return self.auth_repo.delete_system_user(user_id)

    def update_system_user(self, uid, pwd, perms):
        return self.auth_repo.update_system_user(uid, pwd, perms)

    def update_user_profile(self, uid, pwd, avatar_path):
        return self.auth_repo.update_user_profile(uid, pwd, avatar_path)

    def verify_password(self, uid, pwd):
        return self.auth_repo.verify_password(uid, pwd)
