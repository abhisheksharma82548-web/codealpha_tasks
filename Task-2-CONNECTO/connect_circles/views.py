from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Circle


@login_required
def circle_list(request):
    circles = Circle.objects.all().order_by('-created_at')

    return render(request, 'connect_circles/circle_list.html', {
        'circles': circles,
    })


@login_required
def create_circle(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name:
            circle = Circle.objects.create(
                name=name,
                description=description,
                created_by=request.user
            )
            circle.members.add(request.user)

        return redirect('circle_list')

    return render(request, 'connect_circles/create_circle.html')


@login_required
def join_circle(request, circle_id):
    if request.method == 'POST':
        circle = get_object_or_404(Circle, id=circle_id)
        circle.members.add(request.user)

    return redirect('circle_list')


@login_required
def leave_circle(request, circle_id):
    if request.method == 'POST':
        circle = get_object_or_404(Circle, id=circle_id)
        circle.members.remove(request.user)

    return redirect('circle_list')
