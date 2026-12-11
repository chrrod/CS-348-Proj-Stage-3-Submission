from django.db import models

class Pokemon(models.Model):
    name = models.CharField(max_length=120)
    nature = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Region(models.Model):
    name = models.CharField(max_length=120, unique=True)
    generation = models.PositiveSmallIntegerField(null=True, blank=True)
    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Type(models.Model):
    name = models.CharField(max_length=60, unique=True)
    description = models.CharField(max_length=255, blank=True)
    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
    
class SuperEffective(models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name="super_effective")
    against = models.ManyToManyField(Type, related_name="hit_super_effectively_by", blank=True)
    class Meta:
        ordering = ["type__name"]
        verbose_name_plural = "super effective"

    def __str__(self):
        return f"{self.type} (super effective)"

class SuperUneffective(models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT, related_name="super_uneffective")
    against = models.ManyToManyField(Type, related_name="resists_not_very_effectively", blank=True)
    class Meta:
        ordering = ["type__name"]
        verbose_name_plural = "super uneffective"

    def __str__(self):
        return f"{self.type} (not very effective)"

class Pokedex(models.Model):
    index = models.PositiveSmallIntegerField(null=True, blank=True)
    pokemon = models.ForeignKey(Pokemon, on_delete=models.PROTECT, related_name="pokedex")
    types = models.ManyToManyField(Type, related_name="pokedex", blank=True)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name="pokedex")
    description = models.CharField(max_length=255, blank=True)
    class Meta:
        ordering = ["index", "pokemon__name"]
        verbose_name_plural = "pokedex entries"

    def __str__(self):
        return f"#{self.index or '?'} {self.pokemon}"
