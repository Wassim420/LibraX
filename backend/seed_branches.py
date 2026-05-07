import os
import sys
import django

sys.path.append('C:/Users/pc/Desktop/python/ÆTHERIA/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from branches.models import Branch

def seed():
    Branch.objects.all().delete()
    
    branches_data = [
        {'name': 'Tideview', 'code': 'TIDE', 'city': 'Tideview', 'address': '14 Pier Lane'},
        {'name': 'Lowell Hill', 'code': 'LOWL', 'city': 'Lowell Hill', 'address': '2 Park Crescent'},
        {'name': 'Northgate', 'code': 'NRTH', 'city': 'Northgate', 'address': '88 Gable Road'},
        {'name': 'Riverbend', 'code': 'RIVR', 'city': 'Riverbend', 'address': '21 Mill Stair'},
        {'name': 'Old Square', 'code': 'OLDS', 'city': 'Old Square', 'address': '5 Founders Sq.'},
    ]

    for data in branches_data:
        Branch.objects.create(**data)
        print(f"Created {data['name']}")

if __name__ == '__main__':
    seed()
