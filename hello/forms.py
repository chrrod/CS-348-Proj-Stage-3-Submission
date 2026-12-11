from django import forms
from .models import Pokedex, Pokemon, Region, SuperEffective, SuperUneffective, Type

class PokemonForm(forms.ModelForm):
    class Meta:
        model = Pokemon
        fields = ["name", "nature"]

class RegionForm(forms.ModelForm):
    class Meta:
        model = Region
        fields = ["name", "generation"]

class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ["name", "description"]

class SuperEffectiveForm(forms.ModelForm):
    class Meta:
        model = SuperEffective
        fields = ["type", "against"]
        widgets = {"against": forms.CheckboxSelectMultiple}

class SuperUneffectiveForm(forms.ModelForm):
    class Meta:
        model = SuperUneffective
        fields = ["type", "against"]
        widgets = {"against": forms.CheckboxSelectMultiple}

class PokedexForm(forms.ModelForm):
    class Meta:
        model = Pokedex
        fields = ["index", "pokemon", "types", "region", "description"]
        widgets = {"types": forms.CheckboxSelectMultiple}


class FilterForm(forms.Form):
    def filter(self, qs):
        return qs

class PokemonFilterForm(FilterForm):
    q = forms.CharField(label="Name contains", required=False, max_length=120)
    nature = forms.CharField(label="Nature contains", required=False, max_length=30)

    def filter(self, qs):
        d = self.cleaned_data
        if d["q"]:
            qs = qs.filter(name__icontains=d["q"])
        if d["nature"]:
            qs = qs.filter(nature__icontains=d["nature"])
        return qs

class RegionFilterForm(FilterForm):
    q = forms.CharField(label="Name contains", required=False, max_length=120)
    generation = forms.IntegerField(required=False, min_value=1)

    def filter(self, qs):
        d = self.cleaned_data
        if d["q"]:
            qs = qs.filter(name__icontains=d["q"])
        if d["generation"] is not None:
            qs = qs.filter(generation=d["generation"])
        return qs

class TypeFilterForm(FilterForm):
    q = forms.CharField(label="Name contains", required=False, max_length=60)

    def filter(self, qs):
        q = self.cleaned_data["q"]
        return qs.filter(name__icontains=q) if q else qs

class MatchupFilterForm(FilterForm):
    type = forms.ModelChoiceField(Type.objects.all(), required=False, label="Attacking type")
    against = forms.ModelChoiceField(Type.objects.all(), required=False, label="Against type")

    def filter(self, qs):
        d = self.cleaned_data
        if d["type"]:
            qs = qs.filter(type=d["type"])
        if d["against"]:
            qs = qs.filter(against=d["against"])
        return qs

class PokedexFilterForm(FilterForm):
    q = forms.CharField(label="Pokemon name contains", required=False, max_length=120)
    type = forms.ModelChoiceField(Type.objects.all(), required=False)
    region = forms.ModelChoiceField(Region.objects.all(), required=False)
    min_index = forms.IntegerField(required=False, min_value=0)
    max_index = forms.IntegerField(required=False, min_value=0)

    def filter(self, qs):
        d = self.cleaned_data
        if d["q"]:
            qs = qs.filter(pokemon__name__icontains=d["q"])
        if d["type"]:
            # subquery keeps one row per entry (no duplicates from the M2M join)
            qs = qs.filter(pk__in=d["type"].pokedex.values("pk"))
        if d["region"]:
            qs = qs.filter(region=d["region"])
        if d["min_index"] is not None:
            qs = qs.filter(index__gte=d["min_index"])
        if d["max_index"] is not None:
            qs = qs.filter(index__lte=d["max_index"])
        return qs