from django.db import migrations


def seed_super_admin(apps, schema_editor):
    apps.get_model('products', 'UserRole').objects.using(schema_editor.connection.alias).get_or_create(
        email='jorenlee.luna@lsu.edu.ph',
        defaults={'name': 'Jo Renlee S. Luna', 'role': 'Super Admin'},
    )


class Migration(migrations.Migration):
    dependencies = [('products', '0002_userrole')]
    operations = [migrations.RunPython(seed_super_admin, migrations.RunPython.noop)]
