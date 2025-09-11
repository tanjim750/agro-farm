from django.db import models
from django.contrib.auth.models import User
from farm.models import *
import datetime
from datetime import timedelta
import pytz
import uuid


# Create your models here.

class HitCounter(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    count = models.IntegerField(default=0)
    unique = models.BooleanField(default=False)

class notifications(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(addorderedProduct, on_delete=models.SET_NULL, null=True, blank=True)
    # comment = models.ForeignKey(post_comments, on_delete=models.SET_NULL, null=True, blank=True)
    review = models.ForeignKey(product_review, on_delete=models.SET_NULL, null=True, blank=True)
    # post = models.ForeignKey(posts, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    cancel = models.BooleanField(default=False)
    read = models.BooleanField(default=False)
    
    @property
    def show_timestamp(self):
        now = datetime.datetime.now(pytz.timezone("UTC"))
        if (now - self.date) < timedelta(minutes=1):
            return 'now'
        elif (now  - self.date ) < timedelta(hours=1):
            return str((now  - self.date ).seconds // 60) + " mins ago"
        elif (now  - self.date) >= timedelta(hours=1) and (now  - self.date) < timedelta(days=1):
            return str((now - self.date).seconds // 3600) + " hours ago"
        elif self.date.date() == now.date():
            return "today"
        elif self.date.date() == (now - timedelta(days=1)).date():
            return "yesterday"
        
        else:
            return self.date.date()
    
    @property
    def unread_messages(self):
        return messages.objects.filter(read = False).order_by('-id')
    
class image_gallery(models.Model):
    image = models.ImageField(upload_to='img')
    date = models.DateField(auto_now_add=True)

class messages(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    number = models.CharField(max_length=100)
    message = models.TextField(null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    @property
    def show_timestamp(self):
        now = datetime.datetime.now(pytz.timezone("UTC"))
        if (now - self.date) < timedelta(minutes=1):
            return 'now'
        elif (now  - self.date ) < timedelta(hours=1):
            return str((now  - self.date ).seconds // 60) + " mins ago"
        elif (now  - self.date) >= timedelta(hours=1) and (now  - self.date) < timedelta(days=1):
            return str((now - self.date).seconds // 3600) + " hours ago"
        elif self.date.date() == now.date():
            return "today"
        elif self.date.date() == (now - timedelta(days=1)).date():
            return "yesterday"
        
        else:
            return self.date.date()

def make_conversation_id():
    con_id = uuid.uuid4()
    con_id = str(con_id)[-7:]
    return con_id

class conversation(models.Model):
    person1 = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='person1')
    person2 = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='person2')
    conversation_id = models.CharField(default=make_conversation_id, max_length=10)
    started_at = models.DateTimeField(auto_now_add=True)

    # class Meta:
    #     unique_together = ['person1','person2']

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['person1', 'person2'], name='unique_person')
        ]

class chat(models.Model):
    _conversation = models.ForeignKey(conversation, on_delete=models.CASCADE) 
    receiver = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='receiver')
    sender = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='sender')
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add= True)

    class meta:
        constraints = [
            models.UniqueConstraint(fields=['receiver', 'sender'], name='unique_user')
        ]


# class chat(models.Model):
#     sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sender')
#     recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipient')
#     message = models.TextField()
#     timestamp = models.DateTimeField(auto_now_add=True)
    

