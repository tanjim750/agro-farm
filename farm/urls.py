from django.urls import path
from . import  views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name= 'index'),
    path('admin-add-products' , views.addproduct, name='p'),
    path('about' , views.about),
    path('services' , views.service),
    path('product' , views.products),
    path('contact' , views.contact),
    path('blog-posts' , views.blogposts),
    path('product/details/<id>/<value>' , views.viewproduct),
    path('shopping/product=<id>' , views.shopping),
    path('confirm/shopping/<pd_id>/<amount>/<quantity>/' , views.order_product),
    path('make-payment' , views.make_payment),
    path('success-payment' , views.success_payment),
    path('fail-payment' , views.fail_payment),
    path('cencel-payment' , views.cencel_payment),
    path('blog-post/<id>/<value>' , views.viewblogposts),
    path('comments/<id>' , views.displayComments),
    path('comment-replay' , views.comment_replay),
    path('get-message/' , views.getMessages),
    path('get-message/<user>/' , views.AdmingetMessages),
    path('save-message/' , views.saveMessage),
    path('accounts/login/' , views.login_signup, name="auth"),
    path('accounts/logout/' , views.logout_user),
    path('messages/' , views.showMyMessages),
    path('user_messages/' , views.user_messages),
    path('messages/<user>' , views.showUserMessages),
    path('setup-profile-information' , views.profile_info),
    path('accounts/setting/' , views.account_setting, name='setting'),
    path('account/orders/' , views.order_history, name='order_history'),
    path('account/track-order/<value>' , views.track_order, name='track_order'),
    path('account/address/' , views.myaddress_book, name='address_book'),
    path('register-address' , views.registerAddress),
    path('account/cart/' , views.cart_products, name='cart'),
    path('account/cart/place-order' , views.place_cart_products, name='place_cart_product'),
    path('chat', views.chatApp, name='User-chat'),
    path('chat-agent/',views.LLMChatView.as_view(),name='llm-chat')
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)