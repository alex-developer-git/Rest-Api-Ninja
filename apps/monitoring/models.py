from django.conf import settings
from django.db import models


class Server(models.Model):
    class Status(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="servers")
    name = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(unique=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ONLINE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class ServerMetric(models.Model):
    server = models.ForeignKey(Server, on_delete=models.CASCADE, related_name="metrics")
    cpu_usage = models.FloatField()
    memory_usage = models.FloatField()
    load = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.server.name} metrics"


class Alert(models.Model):
    server = models.ForeignKey(Server, on_delete=models.CASCADE, related_name="alerts")
    message = models.CharField(max_length=255)
    is_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.message
