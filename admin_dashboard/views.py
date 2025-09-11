from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from farm.models import *
from .models import HitCounter, notifications, image_gallery, chat, conversation
from .models import messages as msg
import uuid
import datetime as dt
from datetime import timedelta
from django.utils import timezone

from datetime import datetime, timedelta
from django.db.models import Count
from django.db.models.functions import Trunc
import django
from django.contrib.auth import login , logout , authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db.models import Q,Count, Min
from django.views import View

def signup(request):
    context = {}
    if request.method == 'POST':
        username = request.POST['username'].lower()
        email = request.POST['email']
        password1 = make_password(request.POST['password1'])



        username_border = ""
        email_border = ""
        password1_border = ""
        password2_border = ""
        username_error = ""
        email_error = ""
        password1_error = ""
        password2_error = ""

        try:
            User.objects.get(username=username)
            username_error = 'Username already exist! Try another one'
            username_border = "red"
        except:
            try:
                User.objects.get(email=email)
                email_error = 'Email already exist! Use another one'
                email_border = "red"
            except:
                valid_emails = open('farm/valid_emails.txt', 'r')
                email_domains = valid_emails.read().splitlines()
                for email_domain in email_domains:
                    if email_domain in email:
                        valid_email = True
                    else:
                        valid_email = False
                    if valid_email:
                        break
                if valid_email:
                    if len(request.POST['password1']) >= 6:
                        if (request.POST['password1'] == '123456' or request.POST['password1'] == '654321' or
                            request.POST['password1'] == '0987654321' or request.POST['password1'] == '1234567890' or
                            request.POST['password1'] == '0123456789' or request.POST['password1'] == '0123456789'or
                            request.POST['password1'] == 'abcdef'):

                            password1_error = 'This password is too common.'
                            password1_border = "red"
                        else:
                            if request.POST['password1'] == request.POST['password2']:
                                data = User(username = username,
                                            email = email,
                                            password = password1,
                                            is_staff = True)

                                data.save()

                                user = authenticate(request, username=username, password=request.POST['password1'])

                                login(request, user)
                                return redirect(request.GET['next'] if 'next' in request.GET else 'admin')

                            else:
                                password2_error  = 'The two password fields didn’t match.'
                                password2_border = "red"
                    else:
                        password1_error = 'Your password must contain at least 6 characters.'
                        password1_border = "red"
                else:
                    email_border = "red"
                    email_error = 'You are using spam email ! please use valid email.'

        context = {'ub':username_border, 'eb':email_border,
            'p1b':password1_border, 'p2b':password2_border,
            'ue':username_error, 'ee':email_error, 'p1e':password1_error,
            'p2e':password2_error, 'username':request.POST['username'],'email':email}
    return render(request, 'admin_/signup.html', context)
        
    return render(request, 'admin_/signup.html')

def Login(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.is_staff:
            return redirect(request.GET['next'] if 'next' in request.GET else 'admin')


    if request.method == 'POST':
        username = request.POST['username'].lower()
        password = request.POST['password']
        try:
            user = User.objects.get(username=username)
        except:
            pass
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_superuser or User.is_staff:
                login(request, user)
                return redirect(request.GET['next'] if 'next' in request.GET else 'admin')
            else:
                messages.error(request, 'Username or password is wrong')
                
        else:
            messages.error(request,'Username or password is wrong')
    return render(request, 'admin_/signin.html')

def logout_user(request):
    print(request.user,request.user.is_authenticated)
    if request.user.is_authenticated:
        logout(request)
        return redirect('login')
    else:
        return redirect('login')

def dashboard(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.is_staff:
            total_orders = addorderedProduct.objects.filter(product__author=request.user).order_by('-id')
            today_order = total_orders.filter(date__date = dt.date.today())
            pending_orders = total_orders.filter(complete= False)
            pending_orders_today = pending_orders.filter(date__date = dt.date.today())
            top_selling_products = addproducts.objects.filter(author=request.user).order_by('-sold')[:5]
            total_income = 0
            today_icome = 0
            unread_messages = msg.objects.filter(read = False).order_by('-id')
            unread_messgages_num = unread_messages.count()
            if unread_messages.count() == 0:
                unread_messages = msg.objects.all().order_by('-id')

            for item in total_orders:
                money = item.amount
                total_income += money
            for product in today_order:
                income = product.amount
                today_icome += income

            total_users = User.objects.all().count()
            new_user = User.objects.filter(date_joined__date=timezone.now().date())

            unique_hits = HitCounter.objects.filter(unique= True)
            total_hits = 0

            for hits in HitCounter.objects.all():
                total_hits += hits.count

            unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
            unread_notification_num = unread_notification.count()
            
            if unread_notification.count() == 0:
                unread_notification = notifications.objects.filter(order__product__author =request.user).order_by('-id')

            revenue_chart = (
                total_orders
                .annotate(day=Trunc('date', 'day'))
                .values('day')
                .annotate(money=django.db.models.Sum('amount'))
                .order_by('-day')[:15]
            )
            order_chart = (total_orders.annotate(day=Trunc('date', 'day')).values('day').annotate(orders=Count('id')))[::-1][:15]
            trafic_chart = (HitCounter.objects.values('date').annotate(day=Trunc('date', 'day'),hits=django.db.models.Sum('count')))
            unique_hits_chart = (unique_hits.annotate(day=Trunc('date', 'day')).values('day').annotate(hits=Count('id')))[::-1][:15]
            # users_chart = (User.objects.annotate(join_date=Trunc('date_joined', 'day')).values('join_date').annotate(user_count=Count('id')).order_by('-join_date'))[:15]
            pending_orders_chart = (pending_orders.annotate(join_date=Trunc('date', 'day')).values('join_date').annotate(user_count=Count('id')).order_by('-join_date'))[:15]

            dates_unique_hits_chart = []
            unique_hits_chart_value = []
            dates_trafic_chart = []
            for d_hit in trafic_chart:
                dates_trafic_chart.append(d_hit['day'])
                unique_hits_chart_value.append(0)
            for hit in unique_hits_chart:
                dates_unique_hits_chart.append(hit['day'])
                for date in dates_unique_hits_chart:
                    index_no = dates_trafic_chart.index(date)
                    if dates_trafic_chart[index_no] == hit['day']:
                        unique_hits_chart_value[index_no] = hit['hits']
                    

            unique_hits_chart = unique_hits_chart_value
            
            today = dt.datetime.today()
            yesterday = (today - timedelta(days=1)).strftime('%d %B')
            # print(yesterday)
            context = {
                'total_orders':total_orders,'today_order':today_order,'total_income':total_income,
                'today_icome':today_icome,'total_users':total_users,'new_user':new_user,
                'unique_hits':unique_hits,'total_hits':total_hits,'unread_notification':unread_notification,
                'unread_notification_num':unread_notification_num,'count_amount':revenue_chart,'today':today.strftime('%d %B'),
                'yesterday':yesterday,'order_chart':order_chart,'trafic_chart':trafic_chart[::-1][:15],
                'unique_hits_chart':unique_hits_chart,'dates_unique_hits_chart':dates_unique_hits_chart,
                'users_chart':pending_orders_chart,'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
                'pending_orders':pending_orders,'pending_orders_today':pending_orders_today,'top_selling_products':top_selling_products,

            }
            return render(request, 'admin_/index.html', context)
        else:
            return redirect('login')
    else:
        return redirect('login')


def notification(request):
    unread_messages = msg.objects.filter(read = False).order_by('-id')
    if request.GET.get('read_notification', None):
        mark_read = notifications.objects.get(id=request.GET.get('read_notification'))
        mark_read.read = True
        mark_read.save()

    if request.GET.get('unread_notification', None):
        mark_read = notifications.objects.get(id=request.GET.get('unread_notification'))
        mark_read.read = False
        mark_read.save()

    if request.GET.get('deleted', None):
        mark_read = notifications.objects.get(id=request.GET.get('deleted'))
        mark_read.delete()
    unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
    all_notifications = notifications.objects.filter(order__product__author =request.user).order_by('-id')
    unread_notification_num = unread_notification.count()
    if unread_notification.count() == 0:
        unread_notification = all_notifications
    
    messages = msg.objects.all().order_by('-id')
    unread_messages = msg.objects.filter(read = False).order_by('-id')
    unread_messgages_num = unread_messages.count()
    if unread_messages.count() == 0:
        unread_messages = messages
        
    context = {
        'unread_notification':unread_notification,
        'all_notifications':all_notifications,
        'unread_notification_num':unread_notification_num,'unread_message':unread_messages,
        'messages':messages,'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
    }
    return render(request, 'admin_/notification.html', context)

@login_required
def settings(request):
    user = request.user
    profile = user.profile

    unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
    unread_notification_num = unread_notification.count()
    
    if unread_notification.count() == 0:
        unread_notification = notifications.objects.filter(order__product__author =request.user).order_by('-id')

    unread_messages = msg.objects.filter(read = False).order_by('-id')
    unread_messgages_num = unread_messages.count()

    if unread_messages.count() == 0:
        unread_messages = msg.objects.all().order_by('-id')

    if request.method == "POST":
        username = request.POST.get('username',user.username)
        email = request.POST.get('email',user.email)
        password = request.POST.get('password')

        image = request.FILES.get('image',profile.image)
        name = request.POST.get('name',profile.name)
        number = request.POST.get('number',profile.number)
        nationality = request.POST.get('nationality',profile.nationality)
        dob = request.POST.get('dob',profile.date_of_birth)
        gender = request.POST.get('gender',profile.gender)
        address = request.POST.get('address',profile.address)

        user.username = username
        user.email = email
        if password:
            user.password = make_password(password)
        user.save()

        profile.name = name
        profile.image = image
        profile.number = number
        profile.nationality = nationality
        profile.date_of_birth = dob
        profile.gender = gender
        profile.address = address

        profile.save()

        
    return render(request, 'admin_/settings.html', context={
        'unread_notification':unread_notification,
        'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
        'unread_notification_num':unread_notification_num,
    })

@login_required
def upload_product(request):
    unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
    unread_notification_num = unread_notification.count()
    
    if unread_notification.count() == 0:
        unread_notification = notifications.objects.filter(order__product__author =request.user).order_by('-id')

    unread_messages = msg.objects.filter(read = False).order_by('-id')
    unread_messgages_num = unread_messages.count()

    if unread_messages.count() == 0:
        unread_messages = msg.objects.all().order_by('-id')

    action = request.GET.get('action',None)
    images = image_gallery.objects.all()
    all_products = addproducts.objects.filter(author=request.user).order_by('-time')
    render_page = 'products'
    if action and action == 'edit':
        render_page = 'edit-product'
        productId = request.GET.get('product')

        product =  addproducts.objects.get(productId=productId)
        all_products = product

        if request.method == "POST":
            
            Thumbnail = request.FILES.get("thumbnail",product.thumbnail)
            name = request.POST.get("title",product.name)
            category = request.POST.get("category",product.category)
            description = request.POST.get("description",product.description)
            price = int(request.POST.get("price",product.price))
            offerPrice = request.POST.get("discount", product.offerPrice)

            if offerPrice:
                discount = ((price-int(offerPrice))/price)*100
                offerPrice = int(offerPrice)
            else:
                discount= None
                offerPrice = None

            product.name = name
            product.thumbnail = Thumbnail
            product.category = category
            product.description = description
            product.price = price
            product.offerPrice = offerPrice

            product.save()


    if action and action == 'add':
        render_page = 'add-product'
    
        if request.method == "POST":
            productId = str(uuid.uuid4())
            Thumbnail = request.FILES["thumbnail"]
            name = request.POST.get("title")
            category = request.POST.get("category")
            price = int(request.POST.get("price"))
            offerPrice = request.POST.get("discount", None)
            description = request.POST.get("description",' ')

            if offerPrice:
                discount = ((price-int(offerPrice))/price)*100
                offerPrice = int(offerPrice)
            else:
                discount= None
                offerPrice = None
            productData = addproducts(thumbnail = Thumbnail,
                                    productId = productId,
                                    name=name,
                                    category = category,
                                    author=request.user,
                                    price=price,
                                    offerPrice=offerPrice,
                                    description=description
                            )
            productData.save()

            try:
                images = request.FILES.getlist("images")
                for img in images:
                    image = productimages(product_id = addproducts.objects.get(productId= productId),
                                        image = img)
                    image.save()
            except:
                pass
    
    if action and action == "delete":
        productId = request.GET.get('product')
        product = addproducts.objects.filter(productId = productId)

        # print(action,product)
        if product.exists():
            product.delete()
        
        return redirect('/admin/product')

    context = {
        'products':all_products,'render_page':render_page, 'images':images,
        'unread_notification':unread_notification,
        'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
        'unread_notification_num':unread_notification_num,
    }
    return render(request, 'admin_/add-product.html', context)


class SalesHistory(View):
    def get(self,request):
        total_orders = addorderedProduct.objects.filter(product__author=request.user)

        order_by = request.GET.get('sort')
        page_no = request.GET.get('p',1)

        if order_by == 'latest':
            total_orders.order_by('-id')
        elif order_by == 'old':
            total_orders.order_by('id')
        elif order_by == 'pending':
            total_orders = total_orders.filter(complete=False).exclude(status='Cancelled')
        elif order_by == 'complete':
            total_orders = total_orders.filter(complete=True).exclude(status='Cancelled')
        elif order_by == 'cancelled':
            total_orders = total_orders.filter(status='Cancelled')
        else:
            total_orders.order_by('-id')

        total_orders_count = total_orders.count()

        #pagination
        per_page = 20
        start_idx = (int(page_no)-1)*per_page
        end_idx = int(page_no)*per_page
        pages = [i for i in range(1,int(total_orders_count/per_page)+1)]
        total_orders = total_orders[start_idx:end_idx]
        

        unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
        unread_notification_num = unread_notification.count()
        
        if unread_notification.count() == 0:
            unread_notification = notifications.objects.filter(order__product__author =request.user).order_by('-id')

        unread_messages = msg.objects.filter(read = False).order_by('-id')
        unread_messgages_num = unread_messages.count()

        if unread_messages.count() == 0:
            unread_messages = msg.objects.all().order_by('-id')

        
        context = {
            'total_orders':total_orders,
            'unread_notification':unread_notification,
            'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
            'unread_notification_num':unread_notification_num,
            'pages':pages,
            'total_orders_count': total_orders_count
        }
        return render(request, 'admin_/sales_history.html', context)
    
    def post(self,request):
        order_id = request.POST.get('order')

        order = addorderedProduct.objects.filter(id=order_id)

        if order.exists():
            order = order.first()
            status = request.POST.get('status',order.status)


            order.status = status
            order.complete = status.lower() == 'placed'
            order.save()

        return redirect(request.build_absolute_uri())


@login_required
def blog_post(request):
    unread_notification = notifications.objects.filter(read=False, order__product__author =request.user).order_by('-id')
    unread_notification_num = unread_notification.count()
    
    if unread_notification.count() == 0:
        unread_notification = notifications.objects.filter(order__product__author =request.user).order_by('-id')

    unread_messages = msg.objects.filter(read = False).order_by('-id')
    unread_messgages_num = unread_messages.count()

    if unread_messages.count() == 0:
        unread_messages = msg.objects.all().order_by('-id')

    action = request.GET.get('action',None)
    images = image_gallery.objects.all()
    all_posts= posts.objects.all().order_by('-date')
    render_page = 'blog-post'
    if action and action == 'edit':
        render_page = 'edit-post'
        postId = request.GET.get('post',None)
        post = posts.objects.get(postId=postId)
        get_details = post.post_details
        all_posts = post
        if request.method == 'POST':
            details = request.POST['details']
            title = request.POST['title']
            button_1_name = request.POST['button_1_name']
            button_2_name = request.POST['button_2_name']
            button_1_link = request.POST['button_1_name']
            button_2_link = request.POST['button_1_name']
            thumbnail = request.FILES.get('post_image1', None)
            background = request.FILES.get('background', None)

            if thumbnail is not None:
                post.post_image1 = thumbnail
            if background is not None:
                post.post_image1 = background
            
            post.title = title
            post.button_1_link = button_1_link
            post.button_1_name = button_1_name
            post.button_2_link = button_2_link
            post.button_2_name = button_2_name
            get_details.details = details
            post.save()
            get_details.save()

    
    if action and action == 'add':
        render_page = 'add-post'
        if request.method == 'POST':
            details = request.POST['details']
            background = request.FILES.get('background')
            title = request.POST['title']
            button_1_name = request.POST['button_1_name']
            button_2_name = request.POST['button_2_name']
            button_1_link = request.POST['button_1_name']
            button_2_link = request.POST['button_1_name']
            thumbnail = request.FILES['post_image1']
            postId = uuid.uuid4()
            posts.objects.create(
                postId =postId,
                background = background,
                title = title,
                button_1_link = button_1_link,
                button_1_name = button_1_name,
                button_2_link = button_2_link,
                button_2_name = button_2_name,
                post_image1 = thumbnail
            )

            post_details.objects.create(
                post = posts.objects.get(postId = postId),
                details = details
            )

    if action and action == "delete":
        postId = request.GET.get('post')
        post = posts.objects.filter(postId = postId)

        # print(action,post)
        if post.exists():
            post.delete()
        
        return redirect('/admin/post')
    
    context = {
        'posts':all_posts,'render_page':render_page, 'images':images,
        'unread_notification':unread_notification,
        'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,
        'unread_notification_num':unread_notification_num,
    }

    return render(request, 'admin_/add-post.html', context)

@login_required
def gallery(request):
    if request.method == "POST":
        print('################\n')
        image = request.FILES['image']
        image_gallery.objects.create(
            image = image
        )
        images = image_gallery.objects.all()
        print('################\n',image)
    # return render(request, 'admin_/image-gallery.html', {'images':images})
    return render(request, 'admin_/image-gallery.html', {'images':images})

def display_messages(request):
    
    if request.GET.get('read_message', None):
        mark_read = msg.objects.get(id=request.GET.get('read_message'))
        mark_read.read = True
        mark_read.save()

    if request.GET.get('unread_message', None):
        mark_read = msg.objects.get(id=request.GET.get('unread_message'))
        mark_read.read = False
        mark_read.save()

    if request.GET.get('deleted', None):
        mark_read = msg.objects.get(id=request.GET.get('deleted'))
        mark_read.delete()
    

    unread_notification = notifications.objects.filter(read=False,order__product__author =request.user).order_by('-id')
    unread_notification_num = unread_notification.count()
    if unread_notification.count() == 0:
        unread_notification = notifications.objects.all(order__product__author =request.user).order_by('-id')

    
    messages = msg.objects.all().order_by('-id')
    unread_messages = msg.objects.filter(read = False).order_by('-id')
    unread_messgages_num = unread_messages.count()
    if unread_messages.count() == 0:
        unread_messages = messages
    

    context = {
        'unread_notification':unread_notification,'unread_notification_num':unread_notification_num,
        'messages':messages,'unread_messages':unread_messages,'unread_messgages_num':unread_messgages_num,

    }
    return render(request, 'admin_/messages.html', context)


def chatApp(request):
    messages = None
    discussions = chat.objects.filter(Q(receiver=request.user))
    user_id = request.GET.get('user', None)
    if user_id:
        receiver = User.objects.get(id=user_id)
        messages = chat.objects.filter(Q(receiver=request.user, sender=receiver) | Q(receiver=receiver, sender=request.user)).annotate(earliest_timestamp=Min('timestamp')).order_by('earliest_timestamp')
    if request.method == 'POST':
        message = request.POST['message']
        chat.objects.create(
            sender = request.user,
            receiver = receiver,
            message = message
        )
    context = {
        'messages':messages, 'discussions':discussions,
    }
    return render(request, 'admin_/chat.html', context)

def get_conversation(request):
    print('################\n')
    user = request.GET.get('username', None)
    print('################\n',user)
    if user is not None:
        user = User.objects.get(username=user)
        conversation_set = conversation.objects.filter(Q(person1=request.user, person2=user) | Q(person1=user, person2=request.user)).first()
    
    context= {
        'conversation':conversation_set
    }
    return render(request, 'admin_/get-conversation.html', context)