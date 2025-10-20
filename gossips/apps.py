from django.apps import AppConfig


class GossipsConfig(AppConfig):
    name = 'gossips'

    def ready(self):
        import gossips.signals
