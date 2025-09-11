from django.urls import path
from . import  views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.dashboard, name= 'admin'),
    path('notification', views.notification, name= 'notification'),
    path('messages', views.display_messages, name= 'messages'),
    path('settings', views.settings, name= 'admin_settings'),
    path('product', views.upload_product, name= 'upload-product'),
    path('post', views.blog_post, name= 'upload-post'),
    path('image-gallery', views.gallery, name= 'image-gallery'),
    path('sign-up', views.signup, name='sign-up'),
    path('login', views.Login, name='login'),
    path('logout', views.logout_user, name='logout'),
    path('chat', views.chatApp, name='celler-chat'),
    path('conversation', views.get_conversation, name='conversation'),
    path('sales-history', views.SalesHistory.as_view(), name='sales-history'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)