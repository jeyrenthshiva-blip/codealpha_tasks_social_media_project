from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.http import JsonResponse
from .models import Post, Like, Comment, Profile


def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        Profile.objects.create(user=user)
        login(request, user)
        return redirect('home')
    return render(request, 'core/signup.html', {'form': form})


@login_required
def home(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')
        Post.objects.create(user=request.user, content=content, image=image)
        return redirect('home')

    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'core/home.html', {'posts': posts})


@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(user=request.user, post=post)

    if not created:
        like.delete()

    return JsonResponse({
        'likes': Like.objects.filter(post=post).count()
    })


@login_required
def comment_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    content = request.POST.get('comment')
    if content:
        Comment.objects.create(user=request.user, post=post, content=content)
    return redirect('home')


@login_required
def profile(request, username):
    user = get_object_or_404(User, username=username)

    # ✅ FIX: Auto-create profile if missing
    profile, created = Profile.objects.get_or_create(user=user)

    posts = Post.objects.filter(user=user)

    return render(request, 'core/profile.html', {
        'profile_user': user,
        'profile': profile,
        'posts': posts
    })


@login_required
def follow_user(request, username):
    user = get_object_or_404(User, username=username)

    # ✅ FIX: Ensure profile exists
    profile, created = Profile.objects.get_or_create(user=user)

    if request.user in profile.followers.all():
        profile.followers.remove(request.user)
    else:
        profile.followers.add(request.user)

    return redirect('profile', username=username)