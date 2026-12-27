
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Post, Like, Comment, Follow, Profile


def feed(request):
    search_query = request.GET.get('q', '').strip()

    posts = Post.objects.all().order_by('-created_at')
    users = User.objects.all()

    following_ids = []

    if request.user.is_authenticated:
        users = users.exclude(id=request.user.id)

        following_ids = Follow.objects.filter(
            follower=request.user
        ).values_list('following_id', flat=True)

    if search_query:
        users = users.filter(username__icontains=search_query)

    return render(request, 'social/feed.html', {
        'posts': posts,
        'users': users,
        'search_query': search_query,
        'following_ids': following_ids,
    })


def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return redirect('feed')
    else:
        form = UserCreationForm()

    return render(request, 'social/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('feed')
    else:
        form = AuthenticationForm()

    return render(request, 'social/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('feed')


@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Post.objects.create(user=request.user, content=content)

    return redirect('feed')


@login_required
def like_post(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        like, created = Like.objects.get_or_create(
            post=post,
            user=request.user
        )
        if not created:
            like.delete()

    return redirect('feed')


@login_required
def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        content = request.POST.get('content', '').strip()

        if content:
            Comment.objects.create(
                post=post,
                user=request.user,
                content=content
            )

    return redirect('feed')


@login_required
def follow_user(request, user_id):
    if request.method == 'POST':
        target_user = get_object_or_404(User, id=user_id)

        if target_user != request.user:
            follow, created = Follow.objects.get_or_create(
                follower=request.user,
                following=target_user
            )
            if not created:
                follow.delete()

    return redirect('feed')


@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=profile_user)

    user_posts = Post.objects.filter(
        user=profile_user
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    return render(request, 'social/profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'user_posts': user_posts,
        'followers_count': followers_count,
        'following_count': following_count,
    })


@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        profile.bio = request.POST.get('bio', '').strip()
        profile.profile_picture = request.POST.get('profile_picture', '').strip()
        profile.save()
        return redirect('profile', username=request.user.username)

    return render(request, 'social/edit_profile.html', {
        'profile': profile
    })
