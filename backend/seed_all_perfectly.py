import os
import sys
import django

sys.path.append('C:/Users/pc/Desktop/python/ÆTHERIA/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from branches.models import Branch
from memberships.models import MembershipPlan

def seed():
    # 1. Clear branches and deactivate old memberships
    Branch.objects.all().delete()
    MembershipPlan.objects.update(is_active=False)
    
    # 2. Recreate branches exactly as in home.html
    branches_data = [
        {'name': 'Tideview', 'code': 'TIDE', 'city': 'Tideview', 'address': '14 Pier Lane'},
        {'name': 'Lowell Hill', 'code': 'LOWL', 'city': 'Lowell Hill', 'address': '2 Park Crescent'},
        {'name': 'Northgate', 'code': 'NRTH', 'city': 'Northgate', 'address': '88 Gable Road'},
        {'name': 'Riverbend', 'code': 'RIVR', 'city': 'Riverbend', 'address': '21 Mill Stair'},
        {'name': 'Old Square', 'code': 'OLDS', 'city': 'Old Square', 'address': '5 Founders Sq.'},
    ]

    print("Creating branches...")
    for data in branches_data:
        Branch.objects.create(**data)
        print(f" - {data['name']} created.")

    # 3. Create exactly 4 membership plans as in home.html
    plans_data = [
        {
            'name': 'Free',
            'tier': MembershipPlan.Tier.FREE,
            'price_monthly': 0.00,
            'price_yearly': 0.00,
            'max_physical_rentals': 1,
            'max_digital_reads': 2,
            'max_downloads_per_month': 0,
            'can_reserve': True,
            'priority_reservation': False,
            'description': 'For the curious browser.',
            'features': ['1 physical rental at a time', '2 digital loans / month', '7-day rental period', 'Branch reservations', 'Standard fine schedule'],
            'color': '#0f172a',
            'is_popular': False,
            'sort_order': 1
        },
        {
            'name': 'Silver',
            'tier': MembershipPlan.Tier.SILVER,
            'price_monthly': 6.00,
            'price_yearly': 60.00,
            'max_physical_rentals': 3,
            'max_digital_reads': 6,
            'max_downloads_per_month': 5,
            'can_reserve': True,
            'priority_reservation': False,
            'description': 'For the regular reader.',
            'features': ['3 physical rentals at a time', '6 digital loans / month', '14-day rental period', 'One free renewal', '25% off late fees', 'Inter-branch holds'],
            'color': '#475569',
            'is_popular': False,
            'sort_order': 2
        },
        {
            'name': 'Gold',
            'tier': MembershipPlan.Tier.GOLD,
            'price_monthly': 12.00,
            'price_yearly': 120.00,
            'max_physical_rentals': 6,
            'max_digital_reads': 0, # Unlimited
            'max_downloads_per_month': 15,
            'can_reserve': True,
            'priority_reservation': True,
            'description': 'For the working library.',
            'features': ['6 physical rentals at a time', 'Unlimited digital loans', '21-day rental period', 'Two free renewals', '50% off late fees', 'Priority holds & reservations', 'Curated monthly recommendations'],
            'color': '#6366f1',
            'is_popular': True,
            'sort_order': 3
        },
        {
            'name': 'Premium',
            'tier': MembershipPlan.Tier.PREMIUM,
            'price_monthly': 24.00,
            'price_yearly': 240.00,
            'max_physical_rentals': 12,
            'max_digital_reads': 0, # Unlimited
            'max_downloads_per_month': 50,
            'can_reserve': True,
            'priority_reservation': True,
            'description': 'For the serious collector.',
            'features': ['12 physical rentals at a time', 'Unlimited digital loans', '30-day rental period', 'Unlimited renewals', 'Late fees waived', 'First-access to new acquisitions', 'Personal librarian consultation', 'Inter-branch courier delivery'],
            'color': '#0f172a',
            'is_popular': False,
            'sort_order': 4
        }
    ]

    print("Creating membership plans...")
    for data in plans_data:
        tier = data.pop('tier')
        data['is_active'] = True
        MembershipPlan.objects.update_or_create(tier=tier, defaults=data)
        print(f" - {data['name']} created.")

    print("Done!")

if __name__ == '__main__':
    seed()
