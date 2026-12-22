from django.apps import AppConfig


class FreelanceConfig(AppConfig):
    name = 'freelance'

    def ready(self):
        import freelance.signals