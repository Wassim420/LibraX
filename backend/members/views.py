from django.shortcuts import render



def members_list_view(request):
    context = {
        'members': [
            {'id': 1, 'library_id': 'ML-001', 'name': 'Ahmed Rami', 'email': 'ahmed@example.com', 'phone': '+212 600-123456', 'status': 'Active', 'active_loans': 2, 'join_date': 'Oct 12, 2025'},
            {'id': 2, 'library_id': 'ML-002', 'name': 'Sara Benali', 'email': 'sara@example.com', 'phone': '+212 600-654321', 'status': 'Active', 'active_loans': 0, 'join_date': 'Nov 05, 2025'},
            {'id': 3, 'library_id': 'ML-003', 'name': 'Karim Idrissi', 'email': 'karim@example.com', 'phone': '+212 600-987654', 'status': 'Suspended', 'active_loans': 1, 'join_date': 'Jan 20, 2026'},
        ]
    }
    return render(request, 'members.html', context)
