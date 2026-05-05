from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Branch, InterBranchTransfer
from .forms import BranchForm, TransferForm
from accounts.decorators import staff_required, admin_required, super_admin_required


def branch_list_view(request):
    """Public list of all active branches."""
    branches = Branch.objects.filter(is_active=True)
    return render(request, 'branches/branch_list.html', {'branches': branches})


def branch_detail_view(request, pk):
    """Branch detail with inventory stats."""
    branch = get_object_or_404(Branch, pk=pk)
    context = {
        'branch': branch,
        'total_books': branch.total_books,
        'available_books': branch.available_books,
    }
    return render(request, 'branches/branch_detail.html', context)


@super_admin_required
def branch_create_view(request):
    if request.method == 'POST':
        form = BranchForm(request.POST, request.FILES)
        if form.is_valid():
            branch = form.save()
            messages.success(request, f'Branch "{branch.name}" created!')
            return redirect('branches:branch_detail', pk=branch.pk)
    else:
        form = BranchForm()
    return render(request, 'branches/branch_form.html', {'form': form, 'action': 'Create'})


@admin_required
def branch_edit_view(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == 'POST':
        form = BranchForm(request.POST, request.FILES, instance=branch)
        if form.is_valid():
            form.save()
            messages.success(request, f'Branch "{branch.name}" updated!')
            return redirect('branches:branch_detail', pk=branch.pk)
    else:
        form = BranchForm(instance=branch)
    return render(request, 'branches/branch_form.html', {'form': form, 'branch': branch, 'action': 'Edit'})


@staff_required
def transfer_request_view(request):
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            transfer = form.save(commit=False)
            transfer.requested_by = request.user
            transfer.save()
            messages.success(request, f'Transfer request submitted!')
            return redirect('branches:transfer_list')
    else:
        form = TransferForm()
    return render(request, 'branches/transfer_form.html', {'form': form})


@staff_required
def transfer_list_view(request):
    transfers = InterBranchTransfer.objects.select_related(
        'from_branch', 'to_branch', 'book_copy__book', 'requested_by'
    ).order_by('-requested_at')
    return render(request, 'branches/transfer_list.html', {'transfers': transfers})
