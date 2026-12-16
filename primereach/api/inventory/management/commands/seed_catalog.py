from django.core.management.base import BaseCommand
from seed import seed_inventory


class Command(BaseCommand):
    help = 'Seed the 20 dummy SKUs defined in seed.py.'

    def handle(self, *args, **options):
        count = seed_inventory()
        self.stdout.write(self.style.SUCCESS(f'Created {count} dummy products. Existing stock history preserved.'))
