import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hello', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Pokedex',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('index', models.PositiveSmallIntegerField(blank=True, null=True)),
                ('description', models.CharField(blank=True, max_length=255)),
            ],
            options={
                'verbose_name_plural': 'pokedex entries',
                'ordering': ['index', 'pokemon__name'],
            },
        ),
        migrations.CreateModel(
            name='Pokemon',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120)),
                ('nature', models.CharField(blank=True, max_length=30)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Region',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, unique=True)),
                ('generation', models.PositiveSmallIntegerField(blank=True, null=True)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='SuperEffective',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ],
            options={
                'verbose_name_plural': 'super effective',
                'ordering': ['type__name'],
            },
        ),
        migrations.CreateModel(
            name='SuperUneffective',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ],
            options={
                'verbose_name_plural': 'super uneffective',
                'ordering': ['type__name'],
            },
        ),
        migrations.CreateModel(
            name='Type',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=60, unique=True)),
                ('description', models.CharField(blank=True, max_length=255)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.DeleteModel(
            name='Visit',
        ),
        migrations.AddField(
            model_name='pokedex',
            name='pokemon',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='pokedex', to='hello.pokemon'),
        ),
        migrations.AddField(
            model_name='pokedex',
            name='region',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='pokedex', to='hello.region'),
        ),
        migrations.AddField(
            model_name='superuneffective',
            name='against',
            field=models.ManyToManyField(blank=True, related_name='resists_not_very_effectively', to='hello.type'),
        ),
        migrations.AddField(
            model_name='superuneffective',
            name='type',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='super_uneffective', to='hello.type'),
        ),
        migrations.AddField(
            model_name='supereffective',
            name='against',
            field=models.ManyToManyField(blank=True, related_name='hit_super_effectively_by', to='hello.type'),
        ),
        migrations.AddField(
            model_name='supereffective',
            name='type',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='super_effective', to='hello.type'),
        ),
        migrations.AddField(
            model_name='pokedex',
            name='types',
            field=models.ManyToManyField(blank=True, related_name='pokedex', to='hello.type'),
        ),
    ]
