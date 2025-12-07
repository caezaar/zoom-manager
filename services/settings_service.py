class SettingsService:
    def __init__(self, settings_repo):
        self.settings_repo = settings_repo

    def get_shortcuts(self):
        return self.settings_repo.get_shortcuts()

    def get_activity_logs(self, limit=100):
        return self.settings_repo.get_activity_logs(limit)

    def log_activity(self, user_name, action_type, details):
        self.settings_repo.log_activity(user_name, action_type, details)

    def clear_activity_logs(self):
        return self.settings_repo.clear_activity_logs()

    def update_shortcut(self, action, key_bind):
        return self.settings_repo.update_shortcut(action, key_bind)

    def get_setting(self, key, default=None):
        return self.settings_repo.get_setting(key, default)

    def update_setting(self, key, value):
        return self.settings_repo.update_setting(key, value)

    @property
    def time_travel_enabled(self) -> bool:
        return self.get_setting("time_travel_enabled", "false").lower() == "true"

    @time_travel_enabled.setter
    def time_travel_enabled(self, value: bool):
        self.update_setting("time_travel_enabled", str(value).lower())
