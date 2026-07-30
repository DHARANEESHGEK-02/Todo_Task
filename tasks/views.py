from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Project, Task, Comment, Activity
from .forms import ProjectForm, TaskForm, CommentForm
import json

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def dashboard(request):
    user = request.user
    projects = Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()
    tasks = Task.objects.filter(Q(project__owner=user) | Q(project__members=user)).distinct()
    
    total_count = tasks.count()
    done_count = tasks.filter(status='done').count()
    completion_percent = round((done_count / total_count) * 100) if total_count else 0

    context = {
        'project_count': projects.count(),
        'todo_count': tasks.filter(status='todo').count(),
        'in_progress_count': tasks.filter(status='in-progress').count(),
        'done_count': done_count,
        'completion_percent': completion_percent,
        'upcoming_tasks': tasks.filter(due_date__isnull=False).order_by('due_date')[:5],
        'recent_activities': Activity.objects.filter(Q(project__owner=user) | Q(project__members=user)).distinct()[:10],
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
def project_list(request):
    projects = Project.objects.filter(Q(owner=request.user) | Q(members=request.user)).distinct()
    return render(request, 'tasks/project_list.html', {'projects': projects})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user and request.user not in project.members.all():
        return redirect('dashboard')
    tasks = project.tasks.all()
    return render(request, 'tasks/project_detail.html', {'project': project, 'tasks': tasks})

@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            form.save_m2m()
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'tasks/project_form.html', {'form': form, 'title': 'Create Project'})

@login_required
def task_list(request):
    user = request.user
    tasks = Task.objects.filter(Q(project__owner=user) | Q(project__members=user)).distinct()
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        tasks = tasks.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))
    
    # Filters
    status_filter = request.GET.get('status')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
        
    priority_filter = request.GET.get('priority')
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
        
    project_filter = request.GET.get('project')
    if project_filter:
        tasks = tasks.filter(project_id=project_filter)
        
    context = {
        'tasks': tasks,
        'projects': Project.objects.filter(Q(owner=user) | Q(members=user)).distinct(),
        'status_choices': Task.STATUS_CHOICES,
        'priority_choices': Task.PRIORITY_CHOICES,
    }
    return render(request, 'tasks/task_list.html', context)

from .forms import AttachmentForm
from .models import Notification

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.project.owner != request.user and request.user not in task.project.members.all():
        return redirect('dashboard')
    
    if request.method == 'POST':
        if 'comment_submit' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.task = task
                comment.user = request.user
                comment.save()
                Activity.objects.create(user=request.user, action=f"Commented on task: {task.title}", task=task, project=task.project)
                
                # Notify assignee if someone else comments
                if task.assignee and task.assignee != request.user:
                    Notification.objects.create(
                        user=task.assignee,
                        message=f"{request.user.username} commented on your task: {task.title}",
                        link=f"/tasks/{task.pk}/"
                    )
                return redirect('task_detail', pk=task.pk)
        
        elif 'attachment_submit' in request.POST:
            attachment_form = AttachmentForm(request.POST, request.FILES)
            if attachment_form.is_valid():
                attachment = attachment_form.save(commit=False)
                attachment.task = task
                attachment.uploaded_by = request.user
                attachment.filename = request.FILES['file'].name
                attachment.save()
                Activity.objects.create(user=request.user, action=f"Attached file '{attachment.filename}' to task: {task.title}", task=task, project=task.project)
                return redirect('task_detail', pk=task.pk)

    comment_form = CommentForm()
    attachment_form = AttachmentForm()
        
    return render(request, 'tasks/task_detail.html', {
        'task': task, 
        'comments': task.comments.all().order_by('-created_at'),
        'comment_form': comment_form,
        'attachment_form': attachment_form,
        'attachments': task.attachments.all()
    })

@login_required
def task_create(request):
    project_id = request.GET.get('project')
    initial_data = {}
    if project_id:
        initial_data['project'] = project_id

    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            Activity.objects.create(user=request.user, action=f"Created task: {task.title}", task=task, project=task.project)
            
            # Notify assignee
            if task.assignee and task.assignee != request.user:
                Notification.objects.create(
                    user=task.assignee,
                    message=f"{request.user.username} assigned a new task to you: {task.title}",
                    link=f"/tasks/{task.pk}/"
                )
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm(user=request.user, initial=initial_data)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.project.owner != request.user and request.user not in task.project.members.all():
        return redirect('dashboard')

    if request.method == 'POST':
        title = task.title
        project = task.project
        task.delete()
        Activity.objects.create(user=request.user, action=f"Deleted task: {title}", project=project)
        next_url = request.POST.get('next') or 'task_list'
        return redirect(next_url)

    return redirect('task_detail', pk=task.pk)


@login_required
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.project.owner != request.user and request.user not in task.project.members.all():
        return redirect('dashboard')

    if request.method == 'POST':
        task.status = 'todo' if task.status == 'done' else 'done'
        task.save()
        Activity.objects.create(
            user=request.user,
            action=f"Marked task '{task.title}' as {task.get_status_display()}",
            task=task,
            project=task.project
        )
        next_url = request.POST.get('next') or 'task_list'
        return redirect(next_url)

    return redirect('task_detail', pk=task.pk)


@login_required
def analytics(request):
    user = request.user
    tasks = Task.objects.filter(Q(project__owner=user) | Q(project__members=user)).distinct()
    
    # Tasks per project
    projects_data = Project.objects.filter(Q(owner=user) | Q(members=user)).annotate(task_count=Count('tasks'))
    project_labels = [p.name for p in projects_data]
    project_counts = [p.task_count for p in projects_data]
    
    # Tasks per status
    status_counts = tasks.values('status').annotate(count=Count('id'))
    status_labels = [s['status'] for s in status_counts]
    status_values = [s['count'] for s in status_counts]
    
    context = {
        'project_labels': json.dumps(project_labels),
        'project_counts': json.dumps(project_counts),
        'status_labels': json.dumps(status_labels),
        'status_values': json.dumps(status_values),
    }
    return render(request, 'tasks/analytics.html', context)

@login_required
def kanban_board(request):
    user = request.user
    tasks = Task.objects.filter(Q(project__owner=user) | Q(project__members=user)).distinct()
    
    context = {
        'todo_tasks': tasks.filter(status='todo'),
        'in_progress_tasks': tasks.filter(status='in-progress'),
        'done_tasks': tasks.filter(status='done'),
    }
    return render(request, 'tasks/kanban.html', context)

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@login_required
def update_task_status(request, pk):
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk)
        data = json.loads(request.body)
        new_status = data.get('status')
        if new_status in ['todo', 'in-progress', 'done']:
            old_status = task.status
            task.status = new_status
            task.save()
            Activity.objects.create(
                user=request.user, 
                action=f"Changed status of task '{task.title}' from {old_status} to {new_status}",
                task=task,
                project=task.project
            )
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)
