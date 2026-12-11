import random

from django.core.management.base import BaseCommand

from hello.models import Pokedex, Pokemon, Region, SuperEffective, SuperUneffective, Type

TYPES = ["Normal", "Fire", "Water", "Electric", "Grass", "Ice", "Fighting", "Poison", "Ground",
         "Flying", "Psychic", "Bug", "Rock", "Ghost", "Dragon", "Dark", "Steel", "Fairy"]

SUPER_EFFECTIVE = {
    "Fire": ["Grass", "Ice", "Bug", "Steel"],
    "Water": ["Fire", "Ground", "Rock"],
    "Electric": ["Water", "Flying"],
    "Grass": ["Water", "Ground", "Rock"],
    "Ice": ["Grass", "Ground", "Flying", "Dragon"],
    "Fighting": ["Normal", "Ice", "Rock", "Dark", "Steel"],
    "Poison": ["Grass", "Fairy"],
    "Ground": ["Fire", "Electric", "Poison", "Rock", "Steel"],
    "Flying": ["Grass", "Fighting", "Bug"],
    "Psychic": ["Fighting", "Poison"],
    "Bug": ["Grass", "Psychic", "Dark"],
    "Rock": ["Fire", "Ice", "Flying", "Bug"],
    "Ghost": ["Psychic", "Ghost"],
    "Dragon": ["Dragon"],
    "Dark": ["Psychic", "Ghost"],
    "Steel": ["Ice", "Rock", "Fairy"],
    "Fairy": ["Fighting", "Dragon", "Dark"],
}

NOT_VERY_EFFECTIVE = {
    "Normal": ["Rock", "Steel"],
    "Fire": ["Fire", "Water", "Rock", "Dragon"],
    "Water": ["Water", "Grass", "Dragon"],
    "Electric": ["Electric", "Grass", "Dragon"],
    "Grass": ["Fire", "Grass", "Poison", "Flying", "Bug", "Dragon", "Steel"],
    "Ice": ["Fire", "Water", "Ice", "Steel"],
    "Fighting": ["Poison", "Flying", "Psychic", "Bug", "Fairy"],
    "Poison": ["Poison", "Ground", "Rock", "Ghost"],
    "Ground": ["Grass", "Bug"],
    "Flying": ["Electric", "Rock", "Steel"],
    "Psychic": ["Psychic", "Steel"],
    "Bug": ["Fire", "Fighting", "Poison", "Flying", "Ghost", "Steel", "Fairy"],
    "Rock": ["Fighting", "Ground", "Steel"],
    "Ghost": ["Dark"],
    "Dragon": ["Steel"],
    "Dark": ["Fighting", "Dark", "Fairy"],
    "Steel": ["Fire", "Water", "Electric", "Steel"],
    "Fairy": ["Fire", "Poison", "Steel"],
}

REGIONS = [("Kanto", 1), ("Johto", 2), ("Hoenn", 3)]

POKEMON = [
    ("Bulbasaur", "Kanto", 1, ["Grass", "Poison"], "Carries a plant bulb on its back from birth."),
    ("Charmander", "Kanto", 4, ["Fire"], "The flame on its tail shows how healthy it is."),
    ("Squirtle", "Kanto", 7, ["Water"], "Withdraws into its shell and sprays water."),
    ("Pikachu", "Kanto", 25, ["Electric"], "Stores electricity in its cheek pouches."),
    ("Eevee", "Kanto", 133, ["Normal"], "Unstable genes let it evolve in many ways."),
    ("Mewtwo", "Kanto", 150, ["Psychic"], "Created through genetic engineering."),
    ("Chikorita", "Johto", 152, ["Grass"], "Uses the leaf on its head to sense moisture."),
    ("Cyndaquil", "Johto", 155, ["Fire"], "Ignites the flames on its back when angry."),
    ("Totodile", "Johto", 158, ["Water"], "Strong jaws that bite anything nearby."),
    ("Treecko", "Hoenn", 252, ["Grass"], "Tiny hooks on its feet let it climb walls."),
    ("Torchic", "Hoenn", 255, ["Fire"], "Keeps a small fire burning inside its body."),
    ("Mudkip", "Hoenn", 258, ["Water"], "The fin on its head senses water currents."),
]

NATURES = ["Adamant", "Bold", "Brave", "Calm", "Jolly", "Modest", "Timid", "Hardy"]


class Command(BaseCommand):
    help = "Insert sample types, matchups, regions, pokemon and pokedex entries (safe to re-run)."

    def handle(self, *args, **opts):
        random.seed(1)
        types = {n: Type.objects.get_or_create(name=n)[0] for n in TYPES}

        for model, table in ((SuperEffective, SUPER_EFFECTIVE), (SuperUneffective, NOT_VERY_EFFECTIVE)):
            for attacker, defenders in table.items():
                row, _ = model.objects.get_or_create(type=types[attacker])
                row.against.set([types[d] for d in defenders])

        regions = {n: Region.objects.get_or_create(name=n, defaults={"generation": g})[0]
                   for n, g in REGIONS}

        for name, region, index, type_names, desc in POKEMON:
            pokemon, _ = Pokemon.objects.get_or_create(
                name=name, defaults={"nature": random.choice(NATURES)})
            entry, _ = Pokedex.objects.get_or_create(
                pokemon=pokemon, region=regions[region],
                defaults={"index": index, "description": desc})
            entry.types.set([types[t] for t in type_names])

        self.stdout.write(self.style.SUCCESS("Pokemon sample data loaded."))
