from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db.models import Q
import logging
from .models import User
from .forms import UserForm
from django.utils import timezone
import csv

# Logging setup
logger = logging.getLogger('userapp')

# -------------------------
# LIST USERS WITH SEARCH + PAGINATION
# -------------------------
@login_required
def user_list(request):
    search_query = request.GET.get('q', '')
    users = User.objects.all()

    if search_query:
        users = users.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    paginator = Paginator(users.order_by('-created_at'), 5)  # 5 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'userapp/user_list.html', {
        'page_obj': page_obj,
        'search_query': search_query
    })

# -------------------------
# CREATE USER
# -------------------------
@login_required
def user_create(request):
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.created_by = request.user
            user.updated_by = request.user
            user.save()
            logger.info(f"{request.user} created user {user.first_name} {user.last_name}")
            return redirect('user_list')
    else:
        form = UserForm()
    return render(request, 'userapp/user_form.html', {'form': form})

# -------------------------
# UPDATE USER
# -------------------------
@login_required
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            user = form.save(commit=False)
            user.updated_by = request.user
            user.save()
            logger.info(f"{request.user} updated user {user.first_name} {user.last_name}")
            return redirect('user_list')
    else:
        form = UserForm(instance=user)
    return render(request, 'userapp/user_form.html', {'form': form})

# -------------------------
# DELETE USER
# -------------------------
@login_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        logger.info(f"{request.user} deleted user {user.first_name} {user.last_name}")
        user.delete()
        return redirect('user_list')
    return render(request, 'userapp/user_confirm_delete.html', {'user': user})

# -------------------------
# EXPORT USERS TO CSV
# -------------------------
@login_required
def export_users_csv(request):
    search_query = request.GET.get('q', '')
    users = User.objects.all()

    if search_query:
        users = users.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'

    writer = csv.writer(response)
    writer.writerow(['First Name', 'Last Name', 'Email', 'Age', 'Created At', 'Updated At', 'Created By', 'Updated By'])

    for user in users:
        writer.writerow([
            user.first_name,
            user.last_name,
            user.email,
            user.age,
            user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            user.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
            user.created_by.username if user.created_by else '',
            user.updated_by.username if user.updated_by else ''
        ])

    logger.info(f"{request.user} exported users to CSV")
    return response
