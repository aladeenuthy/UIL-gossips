from django.contrib import admin
from .models import Profile, Gossip, Comment, Reply
# Register your models here.
admin.site.register(Profile)
admin.site.register(Gossip)
admin.site.register(Comment)
admin.site.register(Reply)