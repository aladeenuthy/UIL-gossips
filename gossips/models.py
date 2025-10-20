from django.db import models
from django.contrib.auth.models import User
from PIL import Image
from hitcount.models import HitCountMixin, HitCount
from django.contrib.contenttypes.fields import GenericRelation


class Gossip(models.Model, HitCountMixin):
    gossiper = models.ForeignKey(User, on_delete=models.CASCADE)
    gossip = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    hit_count_generic = GenericRelation(HitCount, object_id_field='object_pk',
                                        related_query_name='hit_count_generic_relation')

    def _str__(self):
        return f"{self.gossiper} gossip"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to="profile_pics", default="profilePhoto.png")

    def __str__(self):
        return f"{self.user} profile"

    # resizing the image uploaded by user
    def save(self, *args, **kwargs):
        super(Profile, self).save(*args, **kwargs)

        img = Image.open(self.profile_pic.path)

        if img.height > 400 or img.width > 400:
            output_size = (400, 400)
            img.thumbnail(output_size)
            img.save(self.profile_pic.path)


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    gossip = models.ForeignKey(Gossip, on_delete=models.CASCADE, related_name="comments")
    comment = models.TextField(max_length=500)
    date = models.DateTimeField(auto_now=True, blank=True)

    def __str__(self):
        return f"{self.user} comment"


class Reply(models.Model):
    reply_user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="replies")
    reply = models.TextField(max_length=500)
    date = models.DateTimeField(auto_now=True, blank=True)

    def __str__(self):
        return f'{self.comment} reply'
