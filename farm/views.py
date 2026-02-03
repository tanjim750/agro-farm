from django.shortcuts import render , redirect
import requests
from django.http import JsonResponse , HttpResponse , HttpResponseRedirect
from .models import *
from admin_dashboard.models import HitCounter, notifications
from admin_dashboard.models import messages as admin_messages
from django.contrib.auth import login , logout , authenticate
from django.contrib.auth.models import User
from .forms import register_form
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.hashers import make_password
import uuid
import datetime
from django.core.paginator import Paginator
from collections import OrderedDict
from operator import getitem
from django.views.decorators.csrf import csrf_exempt
import json
from django.db.models import Q, Count, Min
from admin_dashboard.models import chat as chat_
from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector, TrigramSimilarity


from django.shortcuts import render
from django.views import View
from django.core.paginator import Paginator
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
import pandas as pd
import scipy.sparse as sp
from implicit.als import AlternatingLeastSquares

from farm.gemini_rag import GeminiRAG
import uuid
import traceback


# from decimal import Decimal

# Create your views here.
def hitcounter(request):
    try:
        response = requests.get('https://api64.ipify.org?format=json').json()
        ip = response["ip"]

        hit, created = HitCounter.objects.get_or_create(date=datetime.date.today(),ip_address=ip)
        # print('#########\n',type(request.user),'\n#########')
        if created:
                hit.count = 1
                hit.unique = True
                if request.user.is_authenticated:
                    hit.user = request.user
                hit.save()
        else:
            hit.count += 1
            if request.user.is_authenticated:
                hit.user = request.user
            hit.save()
    except:
        pass

def index(request):
    hitcounter(request)

    footer = home.objects.get(id = 1)
    carousel = sloganBody.objects.all()
    about = aboutme.objects.get(id = 1)
    service = services.objects.get(id = 1)
    feature = features.objects.get(id = 1)
    products = addproducts.objects.all()
    condt = contact_page.objects.get(id=1)
    testimonia_image = testimonial.objects.get(id=1)
    testimonia_data = testimonial.objects.all()
    info = ''
    if request.user.is_authenticated:
        info = profile.objects.get(user = request.user)

    context = {'footer':footer , 'main':carousel ,
               'about':about , 'service':service ,
               'feature':feature , 'products': products,
               'condt':condt , 'testimonia_data':testimonia_data,
               'testimonia_image':testimonia_image,'info': info}
    return render(request, 'index.html', context)


def addproduct(request):
    if request.method == "POST":
        productId = str(uuid.uuid4())
        images = request.FILES.getlist("images")
        Thumbnail = request.FILES["thumbnail"]
        name = request.POST.get("name")
        author = request.POST.get("author")
        price = request.POST.get("price")
        offerPrice = request.POST.get("offerPrice")
        offerParsentage = request.POST.get("offerParsentage")
        rating = request.POST.get("rating")
        dvTime = request.POST.get("dvTime")
        certificate = request.POST.get("certificate")
        description = request.POST.get("description")
        efectiveness = request.POST.get("efectiveness")



        productData = addproducts(thumbnail = Thumbnail,
                                  productId = productId,
                                  name=name,
                                  author=author,
                                  price=price,
                                  offerPrice=offerPrice,
                                  offerParsentage=offerParsentage,
                                  rating=rating,
                                  delivey_Time=dvTime,
                                  certificate=certificate,
                                  description=description,
                                  efectiveness=efectiveness)

        productData.save()
        id = addproducts.objects.get(productId= productId)
        for img in images:
            image = productimages(product_id = id,
                                  image = img)
            image.save()



    return  render(request, 'adminproduct.html')

# @login_required(login_url="auth")
def about(request):
    hitcounter(request)

    footer = home.objects.get(id=1)
    condt = contact_page.objects.get(id=1)
    aboutdt = aboutme.objects.get(id = 1)
    info = profile.objects.get(user = request.user) if request.user.is_authenticated else None
    context = {'aboutdt':aboutdt , 'footer':footer, 'info':info,'condt':condt}
    return render(request , 'about.html' , context)

def service(request):
    # hitcounter(request)
    footer = home.objects.get(id=1)
    data = services.objects.get(id = 1)
    condt = contact_page.objects.get(id=1)
    testimonia_image = testimonial.objects.get(id=1)
    testimonia_data = testimonial.objects.all()
    info = profile.objects.get(user = request.user) if request.user.is_authenticated else None
    context = {'footer':footer ,"data" :data ,
               'testimonia_image':testimonia_image, 'testimonia_data':testimonia_data,
               'info':info,'condt':condt}
    return render(request, 'service.html', context)

def products(request):
    author = User.objects.filter(is_staff=True)
    footer = home.objects.get(id=1)
    feature = features.objects.get(id=1)
    condt = contact_page.objects.get(id=1)
    info = None
    user = request.user
    if request.user.is_authenticated:
        info = profile.objects.get(user=user)

    # ---------------------------------------
    # Step 1: Prepare implicit user-product interactions
    # ---------------------------------------
    visited = visitedProduct.objects.values_list('user_id', 'product_id')
    purchased = Purchase.objects.values_list('user_id', 'product_id')
    all_interactions = set(list(visited) + list(purchased))

    if not all_interactions:
        product = addproducts.objects.all().order_by('-time')
        pages = Paginator(product, 52)
        product = pages.page(1)
        return render(request, 'product.html', {
            'footer': footer,
            'product': product,
            'feature': feature,
            'info': info,
            'displayPage': 1,
            'author': author,
            'condt':condt
        })

    df = pd.DataFrame(list(all_interactions), columns=['user_id', 'product_id'])
    df['rating'] = 1  # implicit feedback

    user_map = {u: i for i, u in enumerate(df['user_id'].unique())}
    product_map = {p: i for i, p in enumerate(df['product_id'].unique())}
    df['user_idx'] = df['user_id'].map(user_map)
    df['product_idx'] = df['product_id'].map(product_map)

    rows = df['user_idx'].values
    cols = df['product_idx'].values
    data = df['rating'].values

    user_item_matrix = sp.coo_matrix(
        (data, (rows, cols)),
        shape=(len(user_map), len(product_map))
    )

    # Train ALS model
    model = AlternatingLeastSquares(factors=50, regularization=0.1, iterations=20)
    model.fit(user_item_matrix)

    # Generate recommendations
    if request.user.is_authenticated and user.id in user_map:
        user_idx = user_map[user.id]
        user_interactions = user_item_matrix.tocsr()[user_idx]  # ek user row

        recommendations = model.recommend(
            userid=user_idx,
            user_items=user_interactions,
            N=500
        )

        recommended_product_indices = [int(r[0]) for r in recommendations]
        reverse_product_map = {v: k for k, v in product_map.items()}
        recommended_product_ids = [reverse_product_map[i] for i in recommended_product_indices]

        recommended_product = addproducts.objects.filter(productId__in=recommended_product_ids)
        all_product = addproducts.objects.exclude(productId__in=recommended_product_ids).order_by('-time')
        product = list(recommended_product) + list(all_product)
    else:
        product = addproducts.objects.all().order_by('-time')


    # ---------------------------------------
    # Step 4: Handle search queries
    # ---------------------------------------
    query = request.GET.get('q', None)
    total_result = None
    if query:
        # vector search 
        # vector = SearchVector('name', 'description', 'category')
        # sqs = addproducts.objects.annotate(rank=SearchRank(vector, SearchQuery(query))).filter(rank__gte=0.00001).order_by('-rank')
        # product = sqs
        # total_result = sqs.count()

        # normal search 
        product = addproducts.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__icontains=query)
        ).order_by('-time')
        total_result = product.count()

    # ---------------------------------------
    # Step 5: Pagination
    # ---------------------------------------
    pages = Paginator(product, 52)
    displayPage = int(request.GET.get('page', 1))
    product = pages.page(displayPage)

    context = {
        'footer': footer,
        'product': product,
        'feature': feature,
        'info': info,
        'displayPage': displayPage,
        'author': author,
        'query': query,
        'total_result': total_result,
        'condt':condt
    }

    return render(request, 'product.html', context)

def make_payment(request, total_amount,pid,quantity,sad):

    post_data = {
        "store_id": "agroc63da627d96fe5",
        "store_passwd": "agroc63da627d96fe5@ssl",
        "total_amount": total_amount,
        "currency": "BDT",
        "tran_id": "SSLCZ_TEST_" + str(uuid.uuid4())[-12:],
        "success_url": f"http://agroconsultancy.farm/success-payment?pid={pid}&qty={quantity}&sad={sad}&uid={request.user.id}",
        "fail_url": f"http://agroconsultancy.farm/fail-payment?pid={pid}",
        "cancel_url": f"http://agroconsultancy.farm/cencel-payment?pid={pid}",
        "emi_option": "1",
        "emi_max_inst_option": "9",
        "emi_selected_inst": "9",
        "cus_name": "Test Customer",
        "cus_email": "test@test.com",
        "cus_add1": "Dhaka",
        "cus_add2": "Dhaka",
        "cus_city": "Dhaka",
        "cus_state": "Dhaka",
        "cus_postcode": "1000",
        "cus_country": "Bangladesh",
        "cus_phone": "01711111111",
        "cus_fax": "01711111111",
        "ship_name": "testagrocg2l7",
        "ship_add1": "Dhaka",
        "ship_add2": "Dhaka",
        "ship_city": "Dhaka",
        "ship_state": "Dhaka",
        "ship_postcode": "1000",
        "ship_country": "Bangladesh",
        "value_a": "ref001",
        "value_b": "ref002",
        "value_c": "ref003",
        "value_d": "ref004",
        "cart": json.dumps([
            {"product": "DHK TO BRS AC A1", "amount": "200.00"},
            {"product": "DHK TO BRS AC A2", "amount": "200.00"},
            {"product": "DHK TO BRS AC A3", "amount": "200.00"},
            {"product": "DHK TO BRS AC A4", "amount": "200.00"},
        ]),
        "product_amount": "100",
        "vat": "5",
        "discount_amount": "5",
        "convenience_fee": "3",
    }

    direct_api_url = "https://sandbox.sslcommerz.com/gwprocess/v3/api.php"
    response = requests.post(direct_api_url, data=post_data)

    if response.status_code == 200:
        sslcommerz_response = response.text
    else:
        print("FAILED TO CONNECT WITH SSLCOMMERZ API")
        exit()

    sslcz = json.loads(sslcommerz_response)


    if "GatewayPageURL" in sslcz:
        gateway_page_url = sslcz["GatewayPageURL"]
        # redirect the customer to the payment
        return redirect(gateway_page_url)


@csrf_exempt
def success_payment(request):
    # Your code here
    import urllib
    if request.method != 'POST':
        return redirect('/')
    
    val_id = request.POST.get('val_id')
    store_id = "agroc63da627d96fe5"
    store_passwd = "agroc63da627d96fe5@ssl"
    product_id = request.GET.get('pid')
    quantity = request.GET.get('qty')
    shipping_address = request.GET.get('sad')
    user_id = request.GET.get('uid')

    product = addproducts.objects.get(productId=product_id)
 
    
    requested_url = "https://sandbox.sslcommerz.com/validator/api/validationserverAPI.php?val_id={}&store_id={}&store_passwd={}&v=1&format=json".format(urllib.parse.quote(val_id), urllib.parse.quote(store_id), urllib.parse.quote(store_passwd))
    
    response = requests.get(requested_url)
    result = response.json()
    print('request',result)
    
    if response.status_code == 200:
        # Transaction Info
        status = result.get('status')
        tran_date = result.get('tran_date')
        tran_id = result.get('tran_id')
        val_id = result.get('val_id')
        amount = result.get('amount')
        store_amount = result.get('store_amount')
        bank_tran_id = result.get('bank_tran_id')
        card_type = result.get('card_type')

        # EMI Info
        emi_instalment = result.get('emi_instalment')
        emi_amount = result.get('emi_amount')
        emi_description = result.get('emi_description')
        emi_issuer = result.get('emi_issuer')

        # Issuer Info
        card_no = result.get('card_no')
        card_issuer = result.get('card_issuer')
        card_brand = result.get('card_brand')
        card_issuer_country = result.get('card_issuer_country')
        card_issuer_country_code = result.get('card_issuer_country_code')

        # API Authentication
        APIConnect = result.get('APIConnect')
        validated_on = result.get('validated_on')
        gw_version = result.get('gw_version')


        order_id = str(uuid.uuid4())[-12:]
        add = addorderedProduct(
            user = User.objects.get(id=user_id),
            product = product,
            amount = float(amount),
            qty = int(quantity),
            items = 1,
            order_id = order_id,
            address = address_book.objects.get(id = shipping_address)
        )
        add.save()
        notifications.objects.create(
            user = User.objects.get(id=user_id),
            order = addorderedProduct.objects.get(order_id = order_id)
        )

        return redirect('/account/orders/')
    else:
        return JsonResponse(result)

@csrf_exempt
def fail_payment(request):
    import urllib

    # val_id = str(request.POST.get('val_id')).encode()
    # store_id = ("agroc63da627d96fe5").encode()
    # store_passwd = ("agroc63da627d96fe5@ssl").encode()
    
    product_id = request.GET.get('pid')
    product = addproducts.objects.get(productId=product_id)
    
    
    # requested_url = "https://sandbox.sslcommerz.com/validator/api/validationserverAPI.php?val_id={}&store_id={}&store_passwd={}&v=1&format=json".format(urllib.parse.quote(val_id), urllib.parse.quote(store_id), urllib.parse.quote(store_passwd))
    
    # response = requests.get(requested_url)
    # result = response.json()
    return redirect(f'/product/details/{product_id}/{product.name}')

@csrf_exempt
def cencel_payment(request):
    # val_id = str(request.POST.get('val_id')).encode()
    # store_id = ("agroc63da627d96fe5").encode()
    # store_passwd = ("agroc63da627d96fe5@ssl").encode()

    product_id = request.GET.get('pid')
    product = addproducts.objects.get(productId=product_id)
    
    # requested_url = "https://sandbox.sslcommerz.com/validator/api/validationserverAPI.php?val_id={}&store_id={}&store_passwd={}&v=1&format=json".format(urllib.parse.quote(val_id), urllib.parse.quote(store_id), urllib.parse.quote(store_passwd))
    
    # response = requests.get(requested_url)
    # result = response.json()

    return redirect(f'/product/details/{product_id}/{product.name}')


def viewproduct(request, id , value):
    details = addproducts.objects.get(productId = id)
    img = details.productimages_set.all()
    request.session['pd_quantity'] = 1
    info = ''
    if request.user.is_authenticated:
        info = profile.objects.get(user=request.user)

    vector = SearchVector('name','category','description')
    products = addproducts.objects.exclude(productId = id)[:10]
    # products = exclude.annotate(rank=SearchRank(vector,SearchQuery(details.name))).filter(rank__gte=0.00001).order_by('-rank').order_by('-reviews')[:12]

    if request.method == 'POST':
        if request.POST['pd_quantity']:

            pd_quantity = request.POST['pd_quantity']

            request.session['pd_quantity'] = pd_quantity

        return redirect(f'/shopping/product={details.productId}')
    quantity = request.session['pd_quantity']

    # hitcounter(request)
    context = {'details':details , 'img':img, 'info':info,
               'quantity':quantity, 'products':products}
    return render(request, 'produtsdtl.html',context)


@login_required()
def shopping(request, id):
    details = addproducts.objects.get(productId=id)
    img = details.productimages_set.all()
    quantity = request.session['pd_quantity']
    default_page = True
    if details.offerPrice:
        price = details.offerPrice
    else:
        price = details.price
    total_cost = int(int(price) * int(quantity)) + 50 #50 is delivery fee
    shipping_address = address_book.objects.filter(user = request.user)
    is_default = request.session.get('default_address')
    if is_default:
        is_default = int(is_default)
        del request.session['default_address']

    if request.method == 'POST':
        order_shipping_address = request.POST['shipping_address']
        if request.POST['what_i_do'] == 'confirm_my_order' and request.POST['payment_method'] == 'Cash_on_dv':
            order_id = str(uuid.uuid4())[-12:]
            add = addorderedProduct(
                user = request.user,
                product = details,
                amount = total_cost,
                qty = quantity,
                items = 1,
                order_id = order_id,
                address = address_book.objects.get(id = order_shipping_address)
            )
            add.save()
            notifications.objects.create(
                user = request.user,
                order = addorderedProduct.objects.get(order_id = order_id)
            )
            
            return redirect('/account/orders/')
        elif request.POST['what_i_do'] == 'confirm_my_order' and request.POST['payment_method'] == 'banking':
            return make_payment(request, total_cost,id,quantity,order_shipping_address)
        
    display_division = divisions.objects.all().order_by('division')
    context = {'details': details, 'img': img, 'quantity':quantity,
               'tk_total':total_cost, 'price':price, 
               'address':shipping_address, 'range':shipping_address.count,
               'is_default':is_default, 'divisions':display_division,
               'default_page':default_page}
    return render(request, 'order_product.html', context)



@login_required
def cart_products(request):
    product_id = request.GET.get('product_id', None)
    delete_product_form_cart = request.GET.get('delete_product', None)
    if delete_product_form_cart:
        get_product = cartItem.objects.get(id= delete_product_form_cart)
        get_product.delete()
        
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


    if product_id:
        get_product = addproducts.objects.get(productId = product_id)
        already_exist = cartItem.objects.filter(user = request.user, product = get_product)
        print('product added',already_exist)
        if len(already_exist) == 0:
            cartItem.objects.create(
                user = request.user,
                product = get_product,
                qty = 1
            
            )
            messages.success(request, 'Product have been added to cart')

        else:
            messages.success(request, 'Product is already added to cart')

        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    checked_product = []
    subtotal = 0
    if request.method == 'POST':
        checked_product = request.POST.getlist('checkbox[]')
        print(request.POST)
        for cart_item in cartItem.objects.filter(user = request.user):
                qty = request.POST[f'product_qty{cart_item.id}']
                item = cartItem.objects.get(id = cart_item.id)
                item.qty = int(qty)
                item.place_for_order = False
                item.save()
            
        for id in checked_product:
            item = cartItem.objects.get(id = int(id))
            item.place_for_order = True
            item.save()
            if item.product.offerPrice:
                subtotal += int(item.product.offerPrice) * item.qty
            else:
                subtotal += int(item.product.price) * item.qty
        data = {
            'subtotal':subtotal,
            'items':len(checked_product)
        }
        return JsonResponse(data)
        
    
    page= 'setting'
    header = home.objects.get(id=1)
    # print('done')
    info = profile.objects.get(user=request.user)
    title = f'Your({request.user}) cart products '

    orders = addorderedProduct.objects.filter(user=request.user).order_by('-ordered_date')
    products = addproducts.objects.all()[0:5]
    product_in_cart = cartItem.objects.filter(user = request.user).order_by('-id')

    hitcounter(request)
    context = {
        'footer': header, 'info': info, 'page':page, 'title':title,
        'orders':orders,'products':products, 'cart_products':product_in_cart,
        'checked_product':checked_product, 'subtotal':subtotal,
        'condt':contact_page.objects.get(id=1)
    }
    return render(request, 'cart_products.html', context)

def place_cart_products(request):
    hitcounter(request)
    default_page = False
    shipping_address = address_book.objects.filter(user = request.user)
    products = cartItem.objects.filter(user = request.user , place_for_order = True).order_by('-id')
    total = 0
    for item in products:
        if item.product.offerPrice:
            total += int(item.product.offerPrice) * item.qty
        else:
            total += int(item.product.price) * item.qty
    is_default = request.session.get('default_address')
    if is_default:
        is_default = int(is_default)
        del request.session['default_address']

    if request.method == 'POST':
        if request.POST['what_i_do'] == 'confirm_my_order' and request.POST['payment_method'] == 'Cash_on_dv':
            order_shipping_address = request.POST['shipping_address']
            if len(products) == 1:              #add as single product
                for product in products:
                    order_id = str(uuid.uuid4())[-12:]
                    add = addorderedProduct(
                        user = request.user,
                        product = addproducts.objects.get(productId = product.product.productId),
                        amount = total,
                        qty = product.qty,
                        order_id = order_id,
                        address = address_book.objects.get(id = order_shipping_address)
                        )
                    add.save()
                    notifications.objects.create(
                        user = request.user,
                        order = addorderedProduct.objects.get(order_id = order_id)
                    )
                    product.delete()

            else:               #add as cart products
                order_id = str(uuid.uuid4())[-12:]
                add_order = addorderedProduct(
                    user = request.user,
                    amount = total,
                    items = products.count(),
                    order_id = order_id,
                    address = address_book.objects.get(id = order_shipping_address),
                    from_cart = True
                )
                
                add_order.save()
                notifications.objects.create(
                        user = request.user,
                        order = addorderedProduct.objects.get(order_id = order_id)
                    )
                for product in products:
                    if product.product.offerPrice:
                        subtotal = int(product.product.offerPrice) * product.qty
                    else:
                        subtotal = int(product.product.price) * product.qty
                    add_to_cart_order = order_cart_products(
                        user = request.user,
                        product = addproducts.objects.get(productId = product.product.productId),
                        qty = product.qty,
                        order_id = addorderedProduct.objects.get(order_id = order_id),
                        subtotal = subtotal
                    )
                    add_to_cart_order.save()
                    product.delete()
            
            return redirect('/account/orders/')
        elif request.POST['what_i_do'] == 'confirm_my_order' and request.POST['payment_method'] == 'banking':
            return make_payment(request, total+50)
    display_division = divisions.objects.all().order_by('division')
    
    context = { 'products':products, 'total':total,
               'address':shipping_address, 'range':shipping_address.count,
               'is_default':is_default, 'divisions':display_division,
               'default_page':default_page}
    return render(request, 'order_product.html', context)


def order_product(request, pd_id, amount, quantity):
    if request.method == 'POST':
        address = request.POST['address']
        add = addorderedProduct(
            user = request.user,
            product = addproducts.objects.get(productId = pd_id),
            amount = amount,
            qty = quantity,
            items = 1,
            order_id = str(uuid.uuid4())[-12:]
        )
        add.save()
        print(address)
    return redirect('/')

def contact(request):
    hitcounter(request)
    footer = home.objects.get(id=1)
    condt = contact_page.objects.get(id= 1)
    if request.method == 'POST':
        name = request.POST["name"]
        number = request.POST["number"]
        email = request.POST["email"]
        message = request.POST["message"]

        msg = messageme(name=name,
                         email=email,
                         number=number,
                         message=message)
        msg.save()
        if request.user.is_authenticated:
            admin_messages.objects.create(
                user = request.user,
                name = name,
                number = number,
                message = message,
                email = email
            )
        else:
            admin_messages.objects.create(
                name = name,
                number = number,
                message = message,
                email = email
            )
    info = profile.objects.get(user = request.user) if request.user.is_authenticated else None
    context = {'footer':footer, 'condt':condt, 'info':info }
    return render(request, 'contact.html', context)


def blogposts(request):
    hitcounter(request)
    footer = home.objects.get(id=1)
    condt = contact_page.objects.get(id= 1)
    post = posts.objects.all()
    # img = posts.objects.get(id=1)
    info = profile.objects.get(user = request.user) if request.user.is_authenticated else None

    context = {'footer':footer, 'condt':condt, 'post':post, 'info':info }

    return render(request, 'blog.html', context)

def viewblogposts(request,id,value):
    footer = home.objects.get(id=1)
    condt = contact_page.objects.get(id= 1)
    post = posts.objects.get(postId= id)
    comments = post.post_comments_set.all()
    number_of_comments = comments.count() + post.comments_reply_set.all().count()
    if request.method == 'POST':
        if request.POST.get('type') == 'rtc':
            if 'name' in request.session and 'number' in request.session:
                name = request.session['name']
                number = request.session['number']
                reply = request.POST['reply']
                get_parent = request.POST['parent']
            else:
                reply = request.POST['reply']
                get_parent = request.POST['parent']
                name = request.POST['name']
                number = request.POST['number']
                request.session['name'] = name
                request.session['number'] = number
            parent = post_comments.objects.get(commentId = get_parent)
            comments_reply.objects.create(parent = parent,
                                              reply = reply,
                                              postId = post,
                                              name = name,
                                              number = number,
                                              )
        elif request.POST.get('type') == 'rtr':
            if 'name' in request.session and 'number' in request.session:
                name = request.session['name']
                number = request.session['number']
                reply = request.POST['replyto']
                get_parent = request.POST['parent']
                get_childrens = request.POST['childrens']
            else:
                reply = request.POST['replyto']
                get_parent = request.POST['parent']
                get_childrens = request.POST['childrens']
                name = request.POST['name']
                number = request.POST['number']
                request.session['name'] = name
                request.session['number'] = number
            parent = post_comments.objects.get(commentId = get_parent)
            # childrens = comments_reply.objects.get(replyId = get_childrens)
            comments_reply.objects.create(parent = parent,
                                              reply = reply,
                                              childrens = get_childrens,
                                              postId = post,
                                              name = name,
                                              number = number,
                                              )
        elif request.POST.get('type') == 'cmnt':
            if 'name' in request.session and 'number' in request.session:
                name = request.session['name']
                number = request.session['number']
                comment = request.POST['comment']
            else:
                name = request.POST['name']
                number = request.POST['number']
                request.session['name'] = name
                request.session['number'] = number
                comment = request.POST['comment']
            commentId = uuid.uuid4()
            post_comments.objects.create(postId = post,
                                     commentId= commentId,
                                    name = name,
                                    number = number,
                                    comment = comment)
            if request.user.is_authenticated:
                notifications.objects.create(
                    user = request.user,
                    comment = post_comments.objects.get(commentId = commentId),
                    post = post
                )
    info = profile.objects.get(user = request.user) if request.user.is_authenticated else None
    hitcounter(request)
    context = {'footer':footer, 'condt':condt, 'post':post , 'comments':comments,
               'number_of_comments':number_of_comments, 'info':info }

    return render(request, 'detail.html', context)

def displayComments(request, id):
    post = posts.objects.get(postId=id)
    comments = post.post_comments_set.all()

    return JsonResponse({'comments':list(comments.values())})



def comment_replay(request, ):


    return render(request, 'replay.html')


def getMessages(request):
    user = User.objects.get(username=request.user)
    messages = user.chat_set.all()
    try:
        number_msg= reply.objects.get(user = user)
        if messages.count() == number_msg.number_of_message:
            numberOfmsg = number_msg.number_of_message - 1
        else:
            number_msg.number_of_message = messages.count()
            number_msg.save()
            numberOfmsg = number_msg.number_of_message
    except:
        data = reply(user = user,
                     number_of_message = messages.count())
        data.save()
        numberOfmsg = number_msg.number_of_message
    count = messages.count()
    return JsonResponse({"messages":list(messages.values()) , "numberOfmsg":numberOfmsg, "count":count})


def AdmingetMessages(request, user):
    user_msg = User.objects.get(username=user)
    messages = user_msg.chat_set.all()
    # numbersOfMsg = messages.count
    return JsonResponse({"messages":list(messages.values())})

def saveMessage(request):
    if request.method == 'POST':
        message = request.POST['message']
        type = request.POST['type']
        user = User.objects.get(username=request.user)
        msg = chat(message = message,
                   user= user,
                   type = type)
        msg.save()

    return HttpResponse('Message sent successfully')

def chatApp(request):
    discussions = chat_.objects.filter(Q(recipient=request.user))
    user_id = request.GET.get('celler', None)
    recipient = User.objects.get(id=user_id)
    messages = chat_.objects.filter(Q(recipient=request.user, sender=recipient) | Q(recipient=recipient, sender=request.user)).annotate(earliest_timestamp=Min('timestamp')).order_by('earliest_timestamp')
    if request.method == 'POST':
        message = request.POST['message']
        chat_.objects.create(
            sender = request.user,
            recipient = recipient,
            message = message
        )
    context = {
        'messages':messages, 'discussions':discussions
    }
    return render(request, 'admin_/chat.html', context)


class LLMChatView(View):
    def __init__(self, **kwargs):
        self.gemini_rag = GeminiRAG()

    def get(self, request):
        session_id = self.get_or_set_session(request, 'user_uqids', str(uuid.uuid4()))

        chat_user = (
            LLMChatUser.objects
            .filter(Q(session_id=session_id) | Q(user=request.user))
            .first()
        )

        # print(session_id,chat_user.user,chat_user.session_id)

        if chat_user:
            messages = list(LLMChatInbox.objects.filter(user=chat_user).values())
        else:
            messages = []

        return JsonResponse({
            'success': True,
            'messages': messages
        }, status=200)

        

    def post(self,request):
        try:
            session_id = self.get_or_set_session(request,'user_uqids',uuid.uuid4())
            user = None
            message = request.POST.get('message')
            chat_user,created = LLMChatUser.objects.get_or_create(session_id=session_id)

            if chat_user.user and request.user.is_authenticated :
                user = request.user
                chat_user.user = request.user
                chat_user.save()

            if not message:
                return JsonResponse({
                    'success':False
                },status=400)
            
            response = self.gemini_rag.generate_answer_native(message,user,session_id)
            LLMChatInbox.objects.create(
                user= chat_user,
                query = message,
                answer = response,
                response = response
            )
            
            return JsonResponse({
                    'success':True,
                    'answer': response
                },status=200)
        except Exception as e:
            traceback.print_exc()
            print(e)
            return JsonResponse({
                    'success':False
                },status=400)
    

    def get_or_set_session(self,request,key,value=None):
        session = request.session.get(key,None)
        
        if not session:
            request.session[key] = value
            session = value
        
        return session
        


def login_signup(request):
    if request.user.is_authenticated:
        return redirect('index')
    register = register_form
    if request.method == 'POST':
        #####Login logic start
        if request.POST['formtype'] == 'login':
            username = request.POST['username']
            password = request.POST['password']  
            try:
                User.objects.get(username=username)
            except:
                messages.error(request,'Username or password is wrong')


            user = authenticate(request, username=username, password=password)


            if user is not None:
                if user.is_superuser:
                    messages.error(request, 'Username or password is wrong')
                else:
                    login(request, user)
                    return redirect(request.GET['next'] if 'next' in request.GET else 'index')
            else:
                messages.error(request,'Username or password is wrong')
    
        #####Login logic end
        
        #####Register logic start

        if request.POST['formtype'] == 'register':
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
                                                password = password1)

                                    data.save()

                                    user = authenticate(request, username=username, password=request.POST['password1'])

                                    login(request, user)
                                    return redirect(request.GET['next'] if 'next' in request.GET else '/setup-profile-information')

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
                    'p2e':password2_error}
            return render(request, 'login_singup.html', context)

        #####Register logic end
    hitcounter(request)
    return render(request , 'login_singup.html')

@login_required()
def logout_user(request):
    logout(request)
    return redirect('index')


def showMyMessages(request):
    if request.user.is_superuser:
        users = {}
        message = chat.objects.all().order_by('-sent_date')
        print(message)
        for u in message:
            if users.get(str(u.user)) is None and u.type == 1:
                users[str(u.user)]={'profile':str(u.user), 'message':u.message, 'date':u.sent_date, 'unseen':chat.objects.filter(user =u.user, type = 1, seen= 0).count()}
        anyUser = None
        context = {'users':users, 'anyUser':anyUser}
        return render(request, 'my_messages.html', context)
        # return JsonResponse(users)
    else:
        return HttpResponse('Invalid Url')

def user_messages(request):
    if request.user.is_superuser:
        users = {}
        message = chat.objects.all().order_by('-sent_date')
        print(message)
        for u in message:
            if users.get(str(u.user)) is None and u.type == 1:
                users[str(u.user)] = {'profile': str(u.user), 'message': u.message, 'date': u.sent_date,
                                      'unseen': chat.objects.filter(user=u.user, type=1, seen=0).count()}

    return JsonResponse(users)

def showUserMessages(request, user):
    if request.user.is_superuser:
        unseen = chat.objects.filter(user =User.objects.get(username=user) , seen= 0)
        for s in unseen:
            s.seen = 1
            s.save()
        users = {}
        message = chat.objects.all().order_by('-sent_date')
        for u in message:
            if users.get(str(u.user)) is None and u.type == 1:
                users[str(u.user)]={'profile':str(u.user), 'message':u.message, 'date':u.sent_date, 'unseen':chat.objects.filter(user =u.user, type=1, seen= 0).count()}
        if request.method == 'POST':
            message = request.POST['message']
            type = request.POST['type']
            save_msg = User.objects.get(username=user)
            msg = chat(message = message,
                       user= save_msg,
                       type = type)
            msg.save()
        anyUser = user
        context = {'users':users, 'anyUser':anyUser}
    else:
        return HttpResponse('Invalid Url')
    return render(request, 'my_messages.html', context)


@login_required()
def profile_info(request):
    hitcounter(request)
    page = 'setup_profile'
    header = home.objects.get(id=1)
    condt = contact_page.objects.get(id=1)
    #print('done')
    info = profile.objects.get(user=request.user)
    title = f'Your({request.user}) account infomation '
    if request.method == 'POST':
        if request.POST['type'] == 'info':
            name = request.POST['name']
            number = request.POST['number']
            date_of_birth = request.POST['date_of_birth']
            gender = request.POST['gender']
            address = request.POST['address']
            nationality = request.POST['nationality']

            info.name = name
            info.number = number
            info.date_of_birth = date_of_birth
            info.gender = gender
            info.address = address
            info.nationality = nationality
            info.save()

            messages.success(request, 'Your Profile has been successfully saved')

        elif request.POST['type'] == 'image':
            image = request.FILES['image']
            info.image = image
            info.save()

    cotext = {'footer':header, 'info':info, 'page':page, 'title':title,'condt':condt}
    return render(request, 'profile_info.html', cotext)


@login_required()
def account_setting(request):
    hitcounter(request)
    page= 'setting'
    header = home.objects.get(id=1)
    # print('done')
    info = profile.objects.get(user=request.user)
    title = f'Your({request.user}) account setting '
    wrong_pass = ''
    wrong_pass2 = ''
    wrong_pass3 = ''
    common_pass = ''
    match_error = ''
    len_error = ''
    email_error = ''
    name_error = ''
    type = 'pass'
    if request.method == 'POST':
        if request.POST['request'] == 'change_password':
            old_pass = request.POST['old_pass']
            new_pass = request.POST['new_pass']
            confirm_pass = request.POST['confirm_pass']


            user_authenticate = authenticate(request, username= request.user , password = old_pass)

            if user_authenticate is not None:
                if len(new_pass) >= 6:
                    if new_pass == confirm_pass:
                        if (new_pass == '123456' or new_pass == '654321' or
                                    new_pass == '0987654321' or new_pass == '1234567890' or
                                    new_pass == '0123456789' or new_pass == '0123456789'or
                                    new_pass == 'abcdef'):


                            common_pass = 'Password is too common'

                        else:
                            user_pass = User.objects.get(username=request.user)
                            user_pass.password = make_password(new_pass)
                            user_pass.save()
                            messages.success(request, 'Your password has been successfully changed')
                            logout(request)
                            return redirect('/accounts/login/')
                    else:
                        match_error = 'The two password fields didn’t match.'
                else:
                    len_error = 'Password must contain at least 6 characters.'
            else:
                wrong_pass = 'Invalid password'

        if request.POST['request'] == 'change_email':
            type = 'email'
            password = request.POST['password']
            email = request.POST['email']

            user_authenticate = authenticate(request, username=request.user, password=password)

            if user_authenticate is not None:
                exist_email = User.objects.filter(email=email).first()
                if exist_email is None:
                    valid_emails = open('farm/valid_emails.txt', 'r')
                    read_emails = valid_emails.read().splitlines()
                    for valid_email in read_emails:
                        if valid_email in email:
                            user = User.objects.get(username=request.user)
                            user.email = email
                            user.save()
                            messages.success(request, 'Your email has been successfully changed')
                        else:
                            email_error = 'You are using spam email ! please use valid email.'
                else:
                    email_error = 'Email already exist! Use another one'
            else:
                wrong_pass2 = 'Invalid password'

        if request.POST['request'] == 'change_username':
            type = 'username'
            password = request.POST['password']
            username = request.POST['name']

            user_authenticate = authenticate(request, username=request.user, password=password)

            if user_authenticate is not None:
                exist_user = User.objects.filter(username= username).first()
                if exist_user is None:
                    user = User.objects.get(username=request.user)
                    user.username = username
                    post_cmnt = post_comments.objects.filter(name=request.user.username)
                    reply_of_cmnt = comments_reply.objects.filter(name=request.user.username)
                    user.save()

                    for cmnt in post_cmnt:
                        cmnt.name = username
                        cmnt.save()

                    for reply in reply_of_cmnt:
                        reply.name = username
                        reply.save()

                    messages.success(request, 'Your username has been successfully changed')

                else:
                    name_error = 'Username already exist! Use another one'
            else:
                wrong_pass3 = 'Invalid password'

    context = {'footer': header, 'info': info, 'page':page, 'title':title,
              'wrong_pass': wrong_pass,'wrong_pass2': wrong_pass2, 'wrong_pass3': wrong_pass3,
              'common_pass':common_pass, 'match_error':match_error,
              'len_error':len_error , 'type':type, 'email_error':email_error, 'name_error':name_error}
    return render(request, 'profile_info.html', context)

@login_required
def order_history(request):
    hitcounter(request)
    page= 'setting'
    header = home.objects.get(id=1)
    condt = contact_page.objects.get(id=1)
    # print('done')
    info = profile.objects.get(user=request.user)
    title = f'Your({request.user}) recent orders '

    orders = addorderedProduct.objects.filter(user=request.user).order_by('-ordered_date')
    products = addproducts.objects.all()[0:5]

    delete_order = request.GET.get('order_id', None)
    cancel_product = request.GET.get('cart_order_id', None)
    if delete_order:
        get_order = addorderedProduct.objects.get(order_id = delete_order)
        get_order.status = 'Cancelled'
        get_order.save()
        messages.success(request, 'Order has been successfully cancelled')
        return redirect('/account/orders/')
    if cancel_product:
        get_order = order_cart_products.objects.get(id = cancel_product)
        get_order.cancelled = True
        get_order.save()
        messages.success(request, 'Product has been successfully cancelled')

        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    context = {
        'footer': header, 'info': info, 'page':page, 'title':title,
        'orders':orders,'products':products,'condt':condt
    }
    return render(request, 'order_history.html', context)

@login_required
def track_order(request, value):
    header = home.objects.get(id=1)
    condt = contact_page.objects.get(id=1)
    # print('done')
    info = profile.objects.get(user=request.user)
    title = f'Your({request.user}) recent orders '
    product = addorderedProduct.objects.get(order_id=value)
    products = addproducts.objects.all()[0:5]
    # subtotal = int(product.product.price) * int(product.qty)
    # discount = subtotal - int(int(product.amount) - 50)
    if request.method == 'POST':
        rating = int(request.POST['star'])
        opinion = request.POST['opinion']
        product_id = request.POST['productId']
        
        add_review = product_review(
                user = request.user,
                product = addproducts.objects.get(productId = product_id),
                rating = rating,
                opinion = opinion
        )
        add_review.save()
        product.did_review = True
        product.save()
        if rating == 1:
            product.product.star1 += 1
        elif rating == 2:
            product.product.star2 += 1
        elif rating == 3:
            product.product.star3 += 1
        elif rating == 4:
            product.product.star4 += 1
        elif rating == 5:
            product.product.star5 += 1
        product.product.reviews += 1
        product.product.save()
        pd_rating = product.product.star1+product.product.star2+product.product.star3+product.product.star4+product.product.star5 / product.product.reviews
        product.product.rating = pd_rating
        product.product.save()

        notifications.objects.create(
                user = request.user,
                review = product_review.objects.all().last(),
                order = product
            )
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    hitcounter(request)
        
    context = {
        'footer': header, 'info': info, 'title':title,
        'product':product,'products':products,'condt':condt
    }
    return render(request, 'track_order.html', context)

@login_required
def myaddress_book(request):
    header = home.objects.get(id=1)
    # print('done')
    info = profile.objects.get(user=request.user)

    display_address = address_book.objects.filter(user = request.user)
    
    # chain dropdown address

    get_division = request.GET.get('division', None)

    get_city = request.GET.get('city', None)

    display_city = None
    display_area = None

    if get_division:
        getDivision = divisions.objects.get(id = get_division)
        display_city = citys.objects.filter(connect_division = getDivision)
        
        return render(request, 'load_city.html', {"citys":display_city, 'data':'division'})

    if get_city:
        getCity = citys.objects.get(id = get_city)
        display_area = areas.objects.filter(connect_city = getCity)

        return render(request, 'load_city.html', {"areas":display_area, 'data':'city'})

    display_division = divisions.objects.all().order_by('division')

    if request.method == 'POST':
        if request.POST['action_type'] == 'add_address':
            redirectTo = request.POST['redirectTo']
            name = request.POST['name']
            number = request.POST['number']
            division = request.POST['division']
            city = request.POST['city']
            area = request.POST['area']
            address = request.POST['address']
            label = request.POST['address_label']
            try:
                if request.POST['default_shipping'] == 'True':
                    for item in display_address:
                        if item.default:
                            item.default = False
                            item.save()
                    default = True
            except:
                if len(display_address) == 0:
                    default = True
                else:
                    default= False
            data = address_book(user= request.user,
                                name = name,
                                number = number,
                                division = divisions.objects.get(id = division),
                                city = citys.objects.get(id = city),
                                area = areas.objects.get(id = area),
                                address = address,
                                label =label,
                                default = default

            )

            data.save()
            if redirectTo == 'confirm_order':
                productId = request.POST['productId']
                default_address = request.POST['default_address']
                request.session['default_address'] = default_address
                return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

            else:
                return redirect('/account/address/')


        elif request.POST['action_type'] == 'edit_address':
            redirectTo = request.POST['redirectTo']
            name = request.POST['name']
            id = request.POST['id']
            number = request.POST['number']
            division = request.POST['division']
            city = request.POST['city']
            area = request.POST['area']
            address = request.POST['address']
            label = request.POST['address_label']
            try:
                if request.POST['default_shipping'] == 'True':
                    for item in display_address:
                        if item.default:
                            item.default = False
                            item.save()
                    default = True
            except:
                default= False
            data = address_book.objects.get(id = id)

            data.name = name
            data.number = number
            data.division = divisions.objects.get(id = division)
            data.city = citys.objects.get(id = city)
            data.area = areas.objects.get(id = area)
            data.address = address
            data.label = label
            data.default = default
            
            data.save()
            if redirectTo == 'confirm_order':
                productId = request.POST['productId']
                default_address = request.POST['default_address']
                request.session['default_address'] = default_address
                return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

            else:
                return redirect('/account/address/')

        elif request.POST['action_type'] == 'delete_address':
            delete_address_id = request.POST['delete_address_id']
            delete_address = address_book.objects.get(id = delete_address_id)
            if delete_address.default:
                for make_default in display_address:
                    make_default.default = True
                    make_default.save()
                    break
            delete_address.delete()
            return redirect('/account/address/')

    hitcounter(request)

    context = {
        'footer': header, 'info': info, 'display_address':display_address,
        'divisions':display_division, 'citys':display_city, 'areas':display_area,
        'condt':contact_page.objects.get(id=1)
    }
    return render(request, 'address_book.html', context)

def registerAddress(request):
    address_list = ['Bhani','Bara Shalghar','Elahabad','Barkamta','Dhamti','Sultanpur','Fatehabad','Gunaighar','Bankot''Mohonpur','Jaforganj','Rajmehar','Rasulpur','Subil','Yusufpur']
    get_distric = citys.objects.get(id=24)
    for address in address_list:
        register = areas(area= address,
                        connect_city = get_distric
        )
        register.save()
    return HttpResponse(address_list)



