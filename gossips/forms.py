from django.forms import ModelForm
from .models import Gossip, Profile, Comment, Reply
from django.contrib.auth.models import User


class GossipForm(ModelForm):
    class Meta:
        model = Gossip
        fields = ["gossip"]


class UserUpdateForm(ModelForm):
    class Meta:
        model = User
        fields = ["email"]


class ProfileForm(ModelForm):
    class Meta:
        model = Profile
        fields = ["profile_pic"]


class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ["comment"]


class ReplyForm(ModelForm):
    class Meta:
        model = Reply
        fields = ["reply"]
