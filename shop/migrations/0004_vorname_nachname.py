"""Name im Bestellformular aufteilen in Vor- und Nachname.

Bestehende Bestellungen: alles bis zum letzten Leerzeichen wird Vorname, der Rest
Nachname ("Erika Muster" -> "Erika" / "Muster"). Ohne Leerzeichen landet der ganze
Name im Nachnamen.
"""

from django.db import migrations, models


def split_name(apps, schema_editor):
    Order = apps.get_model("shop", "Order")
    for order in Order.objects.all():
        first, _space, last = order.name.strip().rpartition(" ")
        order.first_name = first.strip()[:60]
        order.last_name = last.strip()[:60]
        order.save(update_fields=["first_name", "last_name"])


def join_name(apps, schema_editor):
    Order = apps.get_model("shop", "Order")
    for order in Order.objects.all():
        order.name = f"{order.first_name} {order.last_name}".strip()
        order.save(update_fields=["name"])


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0003_bestellungen"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="first_name",
            field=models.CharField(default="", max_length=60, verbose_name="Vorname"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="order",
            name="last_name",
            field=models.CharField(default="", max_length=60, verbose_name="Nachname"),
            preserve_default=False,
        ),
        migrations.RunPython(split_name, join_name),
        # Default nur, damit sich die Migration auch zurückdrehen lässt.
        migrations.AlterField(
            model_name="order",
            name="name",
            field=models.CharField(default="", max_length=120, verbose_name="Name"),
        ),
        migrations.RemoveField(
            model_name="order",
            name="name",
        ),
    ]
