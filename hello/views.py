from django.contrib import messages
from django.db.models import Count, ProtectedError
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from . import forms
from .models import Pokemon, Region, Type, SuperEffective, SuperUneffective, Pokedex


def hello_world(request):
    html = f"""
    <html>
        <head><title>Hello, World!</title></head>
        <body style="font-family: sans-serif; text-align: center; margin-top: 100px;">
            <h1>Hello, World!</h1>
            <p><a href="{reverse('pokedex_list')}">Open the Pokemon database &rarr;</a></p>
        </body>
    </html>
    """
    return HttpResponse(html)

class FilteredList(ListView):
    template_name = "hello/list.html"
    paginate_by = 10
    url_prefix = ""
    title = ""
    filter_form_class = forms.FilterForm
    columns = []
    sort_fields = {}           

    def get_filter_form(self):
        if not hasattr(self, "_ff"):
            self._ff = self.filter_form_class(self.request.GET or None)
        return self._ff

    def get_queryset(self):
        qs = super().get_queryset()
        form = self.get_filter_form()
        if form.is_bound and form.is_valid():
            qs = form.filter(qs)
        sort = self.request.GET.get("sort", "")
        field = self.sort_fields.get(sort.lstrip("-"))
        if field:
            qs = qs.order_by(("-" if sort.startswith("-") else "") + field, "pk")
        self.filtered_qs = qs
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        sort_params = params.copy()
        sort_params.pop("sort", None)
        current = self.request.GET.get("sort", "")
        headers = []
        for label, key, _ in self.columns:
            if key in self.sort_fields:
                nxt = "-" + key if current == key else key
                sort_params["sort"] = nxt
                headers.append((label, "?" + sort_params.urlencode()))
            else:
                headers.append((label, None))
        ctx.update(
            title=self.title,
            prefix=self.url_prefix,
            filter_form=self.get_filter_form(),
            headers=headers,
            querystring=params.urlencode(),
            rows=[
                (
                    [fn(obj) for _, _, fn in self.columns],
                    reverse(f"{self.url_prefix}_update", args=[obj.pk]),
                    reverse(f"{self.url_prefix}_delete", args=[obj.pk]),
                )
                for obj in ctx["object_list"]
            ],
            summary=self.get_summary(),
        )
        return ctx

    def get_summary(self):
        return None


def names(manager):
    return ", ".join(t.name for t in manager.all())


class PokemonList(FilteredList):
    model, url_prefix, title = Pokemon, "pokemon", "Pokemon"
    filter_form_class = forms.PokemonFilterForm
    sort_fields = {"name": "name", "nature": "nature"}
    columns = [
        ("Name", "name", lambda o: o.name),
        ("Nature", "nature", lambda o: o.nature),
    ]


class RegionList(FilteredList):
    model, url_prefix, title = Region, "region", "Regions"
    filter_form_class = forms.RegionFilterForm
    sort_fields = {"name": "name", "generation": "generation"}
    columns = [
        ("Name", "name", lambda o: o.name),
        ("Generation", "generation", lambda o: o.generation or ""),
    ]


class TypeList(FilteredList):
    model, url_prefix, title = Type, "type", "Types"
    filter_form_class = forms.TypeFilterForm
    sort_fields = {"name": "name"}
    columns = [
        ("Name", "name", lambda o: o.name),
        ("Description", None, lambda o: o.description),
    ]


class SuperEffectiveList(FilteredList):
    model, url_prefix, title = SuperEffective, "super_effective", "Super Effective"
    filter_form_class = forms.MatchupFilterForm
    sort_fields = {"type": "type__name"}
    columns = [
        ("Type", "type", lambda o: o.type.name),
        ("Super effective against", None, lambda o: names(o.against)),
    ]

    def get_queryset(self):
        self.queryset = SuperEffective.objects.select_related("type").prefetch_related("against")
        return super().get_queryset()


class SuperUneffectiveList(FilteredList):
    model, url_prefix, title = SuperUneffective, "super_uneffective", "Super Uneffective"
    filter_form_class = forms.MatchupFilterForm
    sort_fields = {"type": "type__name"}
    columns = [
        ("Type", "type", lambda o: o.type.name),
        ("Not very effective against", None, lambda o: names(o.against)),
    ]

    def get_queryset(self):
        self.queryset = SuperUneffective.objects.select_related("type").prefetch_related("against")
        return super().get_queryset()


class PokedexList(FilteredList):
    model, url_prefix, title = Pokedex, "pokedex", "Pokedex"
    filter_form_class = forms.PokedexFilterForm
    sort_fields = {
        "index": "index", "pokemon": "pokemon__name",
        "region": "region__name", "description": "description",
    }
    columns = [
        ("Index", "index", lambda o: o.index or ""),
        ("Pokemon", "pokemon", lambda o: o.pokemon.name),
        ("Types", None, lambda o: names(o.types)),
        ("Region", "region", lambda o: o.region.name),
        ("Description", "description", lambda o: o.description),
    ]

    def get_queryset(self):
        self.queryset = Pokedex.objects.select_related("pokemon", "region").prefetch_related("types")
        return super().get_queryset()

    def get_summary(self):
        """Statistics for the entries that match the current filters."""
        qs = self.filtered_qs.order_by()
        total = qs.count()
        if total == 0:
            return None

        type_counts = list(
            Pokedex.types.through.objects.filter(pokedex__in=qs.values("pk"))
            .values("type__name").annotate(n=Count("id")).order_by("-n", "type__name")
        )
        region_counts = list(
            qs.values("region__name").annotate(n=Count("id")).order_by("-n", "region__name")
        )

        def most_common(rows, key):
            top = rows[0]["n"]
            return " / ".join(r[key] for r in rows if r["n"] == top), top

        def breakdown(rows, key, limit=6):
            text = ", ".join(f"{r[key]} ({r['n']})" for r in rows[:limit])
            return text + (f", +{len(rows) - limit} more" if len(rows) > limit else "")

        stats = [("Entries matching filters", total)]
        if type_counts:
            name, n = most_common(type_counts, "type__name")
            stats.append(("Most common type", f"{name} ({n} entries)"))
            stats.append(("Type breakdown", breakdown(type_counts, "type__name")))
        name, n = most_common(region_counts, "region__name")
        stats.append(("Most common region", f"{name} ({n} entries)"))
        stats.append(("Region breakdown", breakdown(region_counts, "region__name")))
        return stats


class FormPage:
    template_name = "hello/form.html"
    url_prefix = ""
    label = ""

    def get_success_url(self):
        return reverse(f"{self.url_prefix}_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(prefix=self.url_prefix, label=self.label)
        return ctx

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"{self.label} saved.")
        return response


class PokemonCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = Pokemon, forms.PokemonForm, "pokemon", "Pokemon"


class PokemonUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = Pokemon, forms.PokemonForm, "pokemon", "Pokemon"


class RegionCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = Region, forms.RegionForm, "region", "Region"


class RegionUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = Region, forms.RegionForm, "region", "Region"


class TypeCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = Type, forms.TypeForm, "type", "Type"


class TypeUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = Type, forms.TypeForm, "type", "Type"


class SuperEffectiveCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = SuperEffective, forms.SuperEffectiveForm, "super_effective", "Super effective"


class SuperEffectiveUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = SuperEffective, forms.SuperEffectiveForm, "super_effective", "Super effective"


class SuperUneffectiveCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = SuperUneffective, forms.SuperUneffectiveForm, "super_uneffective", "Super uneffective"


class SuperUneffectiveUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = SuperUneffective, forms.SuperUneffectiveForm, "super_uneffective", "Super uneffective"


class PokedexCreate(FormPage, CreateView):
    model, form_class, url_prefix, label = Pokedex, forms.PokedexForm, "pokedex", "Pokedex entry"


class PokedexUpdate(FormPage, UpdateView):
    model, form_class, url_prefix, label = Pokedex, forms.PokedexForm, "pokedex", "Pokedex entry"


class ConfirmDelete(DeleteView):
    template_name = "hello/confirm_delete.html"
    url_prefix = ""
    label = ""

    def get_success_url(self):
        return reverse(f"{self.url_prefix}_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(prefix=self.url_prefix, label=self.label)
        return ctx

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                f"Can't delete this {self.label.lower()}: other records still reference it. "
                "Delete or reassign those first.",
            )
            return redirect(self.get_success_url())
        messages.success(self.request, f"{self.label} deleted.")
        return response


class PokemonDelete(ConfirmDelete):
    model, url_prefix, label = Pokemon, "pokemon", "Pokemon"


class RegionDelete(ConfirmDelete):
    model, url_prefix, label = Region, "region", "Region"


class TypeDelete(ConfirmDelete):
    model, url_prefix, label = Type, "type", "Type"


class SuperEffectiveDelete(ConfirmDelete):
    model, url_prefix, label = SuperEffective, "super_effective", "Super effective"


class SuperUneffectiveDelete(ConfirmDelete):
    model, url_prefix, label = SuperUneffective, "super_uneffective", "Super uneffective"


class PokedexDelete(ConfirmDelete):
    model, url_prefix, label = Pokedex, "pokedex", "Pokedex entry"
