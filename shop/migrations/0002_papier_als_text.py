"""Papier steht jetzt direkt in der Variante (Text) statt als eigenes Snippet."""

from django.db import migrations, models


def copy_paper(apps, schema_editor):
    ProductVariant = apps.get_model("shop", "ProductVariant")
    for variant in ProductVariant.objects.select_related("paper"):
        variant.paper_name = variant.paper.name
        variant.paper_description = variant.paper.description[:150]
        variant.save(update_fields=["paper_name", "paper_description"])


class Migration(migrations.Migration):
    dependencies = [("shop", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="productvariant",
            name="paper_name",
            field=models.CharField(default="", max_length=80),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="productvariant",
            name="paper_description",
            field=models.CharField(
                blank=True,
                help_text="Optional, z. B.: 308 g/m², matt, Baumwolle",
                max_length=150,
                verbose_name="Papier-Details",
            ),
        ),
        migrations.RunPython(copy_paper, migrations.RunPython.noop),
        migrations.RemoveField(model_name="productvariant", name="paper"),
        migrations.RenameField(model_name="productvariant", old_name="paper_name", new_name="paper"),
        migrations.AlterField(
            model_name="productvariant",
            name="paper",
            field=models.CharField(help_text="Zum Beispiel: Hahnemühle Photo Rag", max_length=80, verbose_name="Papier"),
        ),
        migrations.DeleteModel(name="Paper"),
    ]
