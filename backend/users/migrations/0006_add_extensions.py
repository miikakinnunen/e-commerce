from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('users', '0005_remove_useraddress_is_default_and_more'),
    ]

    operations = [
        migrations.RunSQL("CREATE EXTENSION IF NOT EXISTS unaccent;"),
        migrations.RunSQL("CREATE EXTENSION IF NOT EXISTS pg_trgm;"),
    ]
