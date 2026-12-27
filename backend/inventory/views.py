from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator

from .models import BookCopy, InventoryAudit
from .forms import BookCopyForm
from accounts.decorators import staff_required, admin_required


@staff_required
def inventory_list_view(request):
    copies = BookCopy.objects.select_related('book', 'branch').all()

    q = request.GET.get('q', '')
    branch = request.GET.get('branch', '')
    status = request.GET.get('status', '')
    condition = request.GET.get('condition', '')

    if q:
        copies = copies.filter(
            Q(book__title__icontains=q) |
            Q(barcode__icontains=q) |
            Q(shelf_location__icontains=q)
        )
    if branch.isdecimal():
        copies = copies.filter(branch_id=branch)
    if status:
        copies = copies.filter(status=status)
    if condition:
        copies = copies.filter(condition=condition)

    paginator = Paginator(copies, 25)
    page = request.GET.get('page', 1)
    copies_page = paginator.get_page(page)

    from branches.models import Branch
    context = {
        'copies': copies_page,
        'branches': Branch.objects.filter(is_active=True),
        'status_choices': BookCopy.Status.choices,
        'condition_choices': BookCopy.Condition.choices,
    }
    return render(request, 'inventory/inventory_list.html', context)


@staff_required
def copy_add_view(request):
    if request.method == 'POST':
        form = BookCopyForm(request.POST)
        if form.is_valid():
            copy = form.save()
            InventoryAudit.objects.create(
                book_copy=copy,
                action=InventoryAudit.ActionType.ADDED,
                performed_by=request.user,
                new_value=f'Added to {copy.branch.name}',
            )
            messages.success(request, f'Book copy added: {copy}')
            return redirect('inventory:list')
    else:
        form = BookCopyForm()
    return render(request, 'inventory/copy_form.html', {'form': form, 'action': 'Add'})


@staff_required
def copy_edit_view(request, pk):
    copy = get_object_or_404(BookCopy, pk=pk)
    old_status = copy.status
    old_condition = copy.condition
    if request.method == 'POST':
        form = BookCopyForm(request.POST, instance=copy)
        if form.is_valid():
            copy = form.save()
            if old_status != copy.status:
                InventoryAudit.objects.create(
                    book_copy=copy,
                    action=InventoryAudit.ActionType.STATUS_CHANGE,
                    performed_by=request.user,
                    old_value=old_status,
                    new_value=copy.status,
                )
            if old_condition != copy.condition:
                InventoryAudit.objects.create(
                    book_copy=copy,
                    action=InventoryAudit.ActionType.CONDITION_CHANGE,
                    performed_by=request.user,
                    old_value=old_condition,
                    new_value=copy.condition,
                )
            messages.success(request, f'Book copy updated: {copy}')
            return redirect('inventory:list')
    else:
        form = BookCopyForm(instance=copy)
    return render(request, 'inventory/copy_form.html', {'form': form, 'copy': copy, 'action': 'Edit'})


@staff_required
def copy_detail_view(request, pk):
    copy = get_object_or_404(BookCopy.objects.select_related('book', 'branch'), pk=pk)
    audits = InventoryAudit.objects.filter(book_copy=copy).select_related('performed_by')[:20]
    return render(request, 'inventory/copy_detail.html', {'copy': copy, 'audits': audits})


@admin_required
def inventory_dashboard_view(request):
    from branches.models import Branch
    branches = Branch.objects.filter(is_active=True).annotate(
        total_copies=Count('book_copies'),
        available_count=Count('book_copies', filter=Q(book_copies__status='available')),
        rented_count=Count('book_copies', filter=Q(book_copies__status='rented')),
    )
    low_stock = BookCopy.objects.values('book__title', 'branch__name').annotate(
        available=Count('id', filter=Q(status='available'))
    ).filter(available__lte=2).order_by('available')[:20]

    context = {
        'branches': branches,
        'low_stock': low_stock,
        'total_copies': BookCopy.objects.count(),
        'available_copies': BookCopy.objects.filter(status='available').count(),
    }
    return render(request, 'inventory/dashboard.html', context)
