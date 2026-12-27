from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Review
from .forms import ReviewForm
from catalog.models import Book
from accounts.decorators import staff_required


@login_required
def add_review_view(request, book_slug):
    book = get_object_or_404(Book, slug=book_slug)

    existing = Review.objects.filter(user=request.user, book=book).first()
    if existing:
        messages.info(request, 'You have already reviewed this book. You can edit your review.')
        return redirect('reviews:edit', pk=existing.pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.book = book
            review.save()
            messages.success(request, 'Review submitted!')
            return redirect('catalog:book_detail', slug=book.slug)
    else:
        form = ReviewForm()
    return render(request, 'reviews/review_form.html', {'form': form, 'book': book})


@login_required
def edit_review_view(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated!')
            return redirect('catalog:book_detail', slug=review.book.slug)
    else:
        form = ReviewForm(instance=review)
    return render(request, 'reviews/review_form.html', {'form': form, 'book': review.book, 'editing': True})


@login_required
def delete_review_view(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    if request.method == 'POST':
        book_slug = review.book.slug
        review.delete()
        messages.info(request, 'Review deleted.')
        return redirect('catalog:book_detail', slug=book_slug)
    return render(request, 'reviews/review_confirm_delete.html', {'review': review})


@login_required
def my_reviews_view(request):
    reviews = Review.objects.filter(user=request.user).select_related('book')
    return render(request, 'reviews/my_reviews.html', {'reviews': reviews})


@staff_required
def review_moderation_view(request):
    reviews = Review.objects.select_related('user', 'book').order_by('-created_at')
    return render(request, 'reviews/moderation.html', {'reviews': reviews})


@require_POST
@staff_required
def toggle_review_approval(request, pk):
    review = get_object_or_404(Review, pk=pk)
    review.is_approved = not review.is_approved
    review.save()
    return redirect('reviews:moderation')
