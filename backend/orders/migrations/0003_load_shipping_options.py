# orders/migrations/0003_load_shipping_options.py

from django.db import migrations

def load_shipping_options(apps, schema_editor):
    from django.core.management import call_command
    # This assumes your fixture is named 'initial_shipping_options.json' 
    # and is located in the orders/fixtures/ directory.
    call_command("loaddata", "initial_shipping_options", verbosity=0)

class Migration(migrations.Migration):

    dependencies = [
        # CRITICAL: Depend on the migration that CREATED the ShippingOption model
        ('orders', '0002_shippingoption_order_shipping_option'), 
    ]

    operations = [
        # Run the Python function to load the data
        migrations.RunPython(load_shipping_options),
    ]