from django.db import models

class Nosology(models.Model):
    """Модель нозологии (заболевания)"""
    kod = models.CharField(max_length=10, unique=True, verbose_name="Код по МКБ")
    nazvanie = models.CharField(max_length=255, verbose_name="Название нозологии")
    opisanie = models.TextField(blank=True, verbose_name="Описание")
    
    class Meta:
        verbose_name = "Нозология"
        verbose_name_plural = "Нозологии"
        db_table = 'nosology'
    
    def __str__(self):
        return f"{self.kod} - {self.nazvanie}"