from django.db import models

class Produto(models.Model):
    name        = models.CharField(max_length=255)
    price       = models.CharField(max_length=50)
    url         = models.URLField(max_length=500, blank=True)
    brand       = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        app_label = 'produtos'
        ordering = ['name']