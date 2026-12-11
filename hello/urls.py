from django.urls import path
from . import views

urlpatterns = [
    path('', views.hello_world, name='hello_world'),
]

for prefix, plural, name in [
    ("pokedex", "pokedex", "Pokedex"),
    ("pokemon", "pokemon", "Pokemon"),
    ("type", "types", "Type"),
    ("region", "regions", "Region"),
    ("super_effective", "super-effective", "SuperEffective"),
    ("super_uneffective", "super-uneffective", "SuperUneffective"),
]:
    urlpatterns += [
        path(f"{plural}/", getattr(views, f"{name}List").as_view(), name=f"{prefix}_list"),
        path(f"{plural}/new/", getattr(views, f"{name}Create").as_view(), name=f"{prefix}_create"),
        path(f"{plural}/<int:pk>/edit/", getattr(views, f"{name}Update").as_view(), name=f"{prefix}_update"),
        path(f"{plural}/<int:pk>/delete/", getattr(views, f"{name}Delete").as_view(), name=f"{prefix}_delete"),
    ]
