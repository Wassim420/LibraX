import os
import sys
import django

# Set up Django environment
sys.path.append('C:/Users/pc/Desktop/python/ÆTHERIA/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from branches.models import Branch
from memberships.models import MembershipPlan

def seed():
    # 1. Create Branches
    branches_data = [
        {
            'name': 'Aetheria Central',
            'code': 'CASA-01',
            'city': 'Casablanca',
            'address': '123 Boulevard Anfa, Casablanca 20000',
            'description': 'Our flagship library located in the heart of Casablanca, offering the largest collection of physical and digital media.',
            'opening_hours': {"Mon-Fri": "08:00-20:00", "Sat-Sun": "10:00-18:00"}
        },
        {
            'name': 'Aetheria Capital',
            'code': 'RBA-01',
            'city': 'Rabat',
            'address': '45 Avenue Mohammed V, Rabat 10000',
            'description': 'A beautiful historical building featuring extensive archives and a quiet reading atmosphere.',
            'opening_hours': {"Mon-Fri": "09:00-19:00", "Sat-Sun": "10:00-16:00"}
        },
        {
            'name': 'Aetheria North',
            'code': 'TNG-01',
            'city': 'Tangier',
            'address': '8 Rue de la Liberté, Tangier 90000',
            'description': 'A modern branch overlooking the strait, specialized in multilingual literature and arts.',
            'opening_hours': {"Mon-Fri": "09:00-18:00", "Sat": "09:00-14:00", "Sun": "Closed"}
        },
        {
            'name': 'Aetheria South',
            'code': 'RAK-01',
            'city': 'Marrakech',
            'address': 'Gueliz Plaza, Marrakech 40000',
            'description': 'A vibrant community hub with dedicated spaces for book clubs, authors, and events.',
            'opening_hours': {"Mon-Sun": "10:00-22:00"}
        }
    ]

    print("Creating branches...")
    for data in branches_data:
        Branch.objects.update_or_create(code=data['code'], defaults=data)
        print(f" - {data['name']} created.")

    # 2. Create Membership Plans
    plans_data = [
        {
            'name': 'Explorer',
            'tier': MembershipPlan.Tier.FREE,
            'price_monthly': 0.00,
            'price_yearly': 0.00,
            'max_physical_rentals': 1,
            'max_digital_reads': 3,
            'max_downloads_per_month': 1,
            'can_reserve': False,
            'priority_reservation': False,
            'description': 'Perfect for casual readers looking to explore our vast digital and physical catalog.',
            'features': ['Standard checkout periods', 'Access to public reading rooms', 'Community forum access'],
            'color': '#0f172a',
            'is_popular': False,
            'sort_order': 1
        },
        {
            'name': 'Avid Reader',
            'tier': MembershipPlan.Tier.SILVER,
            'price_monthly': 49.00,
            'price_yearly': 490.00,
            'max_physical_rentals': 3,
            'max_digital_reads': 10,
            'max_downloads_per_month': 5,
            'can_reserve': True,
            'priority_reservation': False,
            'description': 'For those who read regularly and want more flexibility with their borrowing.',
            'features': ['Reserve up to 2 books', 'Access to quiet study rooms', 'Weekly newsletter'],
            'color': '#475569',
            'is_popular': False,
            'sort_order': 2
        },
        {
            'name': 'Bibliophile',
            'tier': MembershipPlan.Tier.GOLD,
            'price_monthly': 99.00,
            'price_yearly': 990.00,
            'max_physical_rentals': 5,
            'max_digital_reads': 0, # Unlimited
            'max_downloads_per_month': 15,
            'can_reserve': True,
            'priority_reservation': True,
            'description': 'Our most popular plan. Unlimited digital reading and generous physical borrowing limits.',
            'features': ['Unlimited digital reading', 'Priority on waiting lists', 'Free delivery on inter-branch transfers'],
            'color': '#6366f1',
            'is_popular': True,
            'sort_order': 3
        },
        {
            'name': 'Scholar',
            'tier': MembershipPlan.Tier.PREMIUM,
            'price_monthly': 199.00,
            'price_yearly': 1990.00,
            'max_physical_rentals': 10,
            'max_digital_reads': 0, # Unlimited
            'max_downloads_per_month': 50,
            'can_reserve': True,
            'priority_reservation': True,
            'description': 'The ultimate library experience with maximum limits and VIP services.',
            'features': ['Extended borrowing periods', 'Home delivery service', 'VIP access to author events and book clubs'],
            'color': '#0f172a',
            'is_popular': False,
            'sort_order': 4
        }
    ]

    print("Creating membership plans...")
    for data in plans_data:
        tier = data.pop('tier')
        MembershipPlan.objects.update_or_create(tier=tier, defaults=data)
        print(f" - {data['name']} created.")

    print("Done!")

if __name__ == '__main__':
    seed()
