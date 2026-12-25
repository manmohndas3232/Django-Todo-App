from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Task
from datetime import date
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash


# Display all tasks

@login_required
def task_list(request):

    tasks = Task.objects.filter(
        user=request.user
    ).order_by('-created_at')

    # Search by task title
    search_query = request.GET.get('search', '')
    if search_query:
        tasks = tasks.filter(title__icontains=search_query)

    # Filter by priority
    priority = request.GET.get('priority', '')
    if priority:
        tasks = tasks.filter(priority=priority)

    # Filter by status
    status = request.GET.get('status', '')
    if status == 'completed':
        tasks = tasks.filter(completed=True)
    elif status == 'pending':
        tasks = tasks.filter(completed=False)

    # Get today's date
    today = date.today()

    # Filter overdue tasks
    overdue = request.GET.get('overdue', '')
    if overdue == 'yes':
        tasks = tasks.filter(
            due_date__lt=today,
            completed=False
        )

    # Calculate overdue status for displayed tasks
    for item in tasks:
        item.is_overdue = (
            item.due_date is not None
            and item.due_date < today
            and not item.completed
        )

    return render(request, 'todo/task_list.html', {
        'task': tasks,
        'today': today,
        'search_query': search_query,
        'selected_priority': priority,
        'selected_status': status,
        'selected_overdue': overdue,
    })


# Create a new task
@login_required
def task_create(request):
    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'Medium')
        due_date = request.POST.get('due_date') or None

        if title:
            Task.objects.create(
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                user=request.user
            )

            return redirect('todo:task_list')

        return render(request, 'todo/task_form.html', {
            'error': 'Title cannot be empty'
        })

    return render(request, 'todo/task_form.html')


# Update an existing task
@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'Medium')
        due_date = request.POST.get('due_date') or None

        if title:
            task.title = title
            task.description = description
            task.priority = priority
            task.due_date = due_date

            # Preserve the existing completion status
            task.save()

            return redirect('todo:task_list')

        return render(request, 'todo/task_form.html', {
            'task': task,
            'error': 'Title cannot be empty'
        })

    return render(request, 'todo/task_form.html', {
        'task': task
    })


# Delete a task
@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        task.delete()
        return redirect(reverse('todo:task_list'))

    return render(request, 'todo/task_confirm_delete.html', {
        'task': task
    })


# Change task completion status
@login_required
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        task.completed = not task.completed
        task.save()

    return redirect('todo:task_list')


@login_required
def dashboard(request):

    tasks = Task.objects.filter(user=request.user)

    total_tasks = tasks.count()

    completed_tasks = tasks.filter(completed=True).count()

    pending_tasks = tasks.filter(completed=False).count()

    today = date.today()

    overdue_tasks = tasks.filter(
        due_date__lt=today,
        completed=False
    ).count()

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'overdue_tasks': overdue_tasks,
    }

    return render(request, 'todo/dashboard.html', context)


def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('todo:register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('todo:register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration successful. Please login.")
        return redirect('todo:login')

    return render(request, 'todo/register.html')


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('todo:dashboard')

        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'todo/login.html')

def user_logout(request):
    logout(request)
    return redirect('todo:login')



@login_required
def change_password(request):

    if request.method == 'POST':

        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not request.user.check_password(old_password):
            messages.error(request, "Current password is incorrect.")

        elif new_password != confirm_password:
            messages.error(request, "New passwords do not match.")

        elif len(new_password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")

        else:
            request.user.set_password(new_password)
            request.user.save()

            update_session_auth_hash(request, request.user)

            messages.success(request, "Password changed successfully.")
            return redirect('todo:dashboard')

    return render(request, 'todo/change_password.html')

