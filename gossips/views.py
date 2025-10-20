from django.shortcuts import render, redirect, get_object_or_404
from django.db import IntegrityError
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q
from .models import Gossip, Comment, Reply
from .forms import GossipForm, UserUpdateForm, ProfileForm, CommentForm, ReplyForm
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from hitcount.utils import get_hitcount_model
from hitcount.views import HitCountMixin


# Create your views here.

def signup_user(request):
    if request.method == "GET":
        return render(request, "gossip/signup.html")
    else:
        if request.POST["password1"] == request.POST["password2"]:
            if len(request.POST["password1"]) < 8:
                return render(request, "gossip/signup.html", {"error_message": "Password is too short"})
            elif len(request.POST["password1"]) > 15:
                return render(request, "gossip/signup.html", {"error_message": "Password is too long"})
            try:
                user = User.objects.create_user(request.POST["username"], password=request.POST["password1"],
                                                email=request.POST["email"])
                user.save()
                messages.success(request, "Account created")
                return redirect("login")
            except IntegrityError:
                return render(request, "gossip/signup.html", {"error_message": "Username already taken"})
        else:
            return render(request, "gossip/signup.html", {"error_message": "Passwords doesn't match"})


def login_user(request):
    if request.method == "GET":
        return render(request, "gossip/login.html")
    else:
        user = authenticate(request, username=request.POST["username"], password=request.POST["password"])
        if user is None:
            return render(request, "gossip/login.html", {"error_message": "Username or "
                                                                          "password is "
                                                                          "incorrect"})
        else:
            login(request, user)
            return redirect("gossips")


@login_required
def logout_user(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")


@login_required
def gossips(request):
    old_gossips = Gossip.objects.order_by('-created').all()
    paginator = Paginator(old_gossips, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "gossip/gossips.html", {'page_obj': page_obj})


@login_required
def post(request):
    if request.method == "GET":
        return render(request, "gossip/post.html")
    else:
        form = GossipForm(request.POST)
        new_gossip = form.save(commit=False)
        new_gossip.gossiper = request.user
        new_gossip.save()
        return redirect("gossips")


@login_required
def view_gossip(request, gossip_pk):
    gossip = get_object_or_404(Gossip, pk=gossip_pk)
    comments = gossip.comments.order_by('-date').all()
    context = {"gossip": gossip,
               "comments": comments}
    # hit count logic
    hit_count = get_hitcount_model().objects.get_for_object(gossip)
    hits = hit_count.hits
    hitcontext = context['hitcount'] = {'pk': hit_count.pk}
    hit_count_response = HitCountMixin.hit_count(request, hit_count)
    if hit_count_response.hit_counted:
        hits = hits + 1
        hitcontext['hit_counted'] = hit_count_response.hit_counted
        hitcontext['hit_message'] = hit_count_response.hit_message
        hitcontext['total_hits'] = hits

    if request.method == 'GET':
        return render(request, "gossip/viewgossip.html", context)
    else:
        gossip.delete()
        return redirect("gossips")


@login_required
def profile(request, username):
    gossipss = Gossip.objects.order_by('-created').filter(gossiper__username=username)
    gossiper = get_object_or_404(User, username=username)
    return render(request, "gossip/profile.html", {"gossips": gossipss, "gossiper": gossiper})


@login_required
def search(request):
    query = request.GET.get("search", '')  # the empty string handles an empty request
    if query:
        queryset = (Q(username__icontains=query))
        user_result = User.objects.filter(queryset).distinct()
        gossip_result = Gossip.objects.filter((Q(gossip__icontains=query))).distinct()
    else:
        user_result = []
        gossip_result = []
    return render(request, "gossip/search.html", {'user_result': user_result, "query": query, "gossip_result": gossip_result})


@login_required
def settings(request):
    if request.method == "GET":
        return render(request, "gossip/settings.html")
    else:
        u_form = UserUpdateForm(request.POST, instance=request.user)  # updating input concerning user model
        p_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)  # updating input concerning
        # profile model
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Profile Updated")
            return redirect('settings')


@login_required
def save_comments(request, gossip_pk):
    if request.method == "POST":
        gossip = get_object_or_404(Gossip, pk=gossip_pk)
        c_form = CommentForm(request.POST)
        if c_form.is_valid():
            new_comment = c_form.save(commit=False)
            new_comment.user = request.user
            new_comment.gossip = gossip
            new_comment.save()
            return redirect("viewgossip", gossip_pk=gossip.id)


@login_required
def save_reply(request, comment_pk):
    if request.method == "POST":
        comment = get_object_or_404(Comment, pk=comment_pk)
        r_form = ReplyForm(request.POST)
        if r_form.is_valid():
            new_reply = r_form.save(commit=False)
            new_reply.comment = comment
            new_reply.reply_user = request.user
            new_reply.save()
            return redirect("viewgossip", gossip_pk=comment.gossip.id)


@login_required
def delete_comment(request, comment_pk):
    if request.method == "POST":
        comment = get_object_or_404(Comment, pk=comment_pk)
        gossip = comment.gossip
        comment.delete()
        return redirect("viewgossip", gossip_pk=gossip.pk)


@login_required
def delete_reply(request, reply_pk):
    if request.method == "POST":
        reply = get_object_or_404(Reply, pk=reply_pk)
        gossip = reply.comment.gossip
        reply.delete()
        return redirect("viewgossip", gossip_pk=gossip.pk)


@login_required
def most_viewed(request):
    top_gossips = Gossip.objects.order_by("-hit_count_generic__hits")[:20]
    return render(request, "gossip/most_viewed.html", {"top_gossips": top_gossips})


