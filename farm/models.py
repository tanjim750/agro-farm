from django.db import models
import uuid
from django.contrib.auth.models import User
import datetime
from datetime import timedelta
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField
from django.contrib.postgres.indexes import GinIndex
# Create your models here.

class sloganBody(models.Model):
    image = models.ImageField(upload_to='img')
    title = models.CharField(max_length=100)
    slogan = models.TextField()
    button1N = models.CharField(max_length=100)
    button2N = models.CharField(max_length=100)
    button1L = models.CharField(max_length=100)
    button2L = models.CharField(max_length=100)
    creation_date = models.DateTimeField(auto_now_add=True)

    def __repr__(self) -> str:
        return f"{self.title} {self.slogan} {self.image}"


class deletedSlogan(models.Model):
    image = models.ImageField(upload_to='img')
    title = models.CharField(max_length=100)
    slogan = models.TextField()
    button1N = models.CharField(max_length=100)
    button2N = models.CharField(max_length=100)
    button1L = models.CharField(max_length=100)
    button2L = models.CharField(max_length=100)
    creation_date = models.DateTimeField(auto_now_add=True)

    def __repr__(self) -> str:
        return f"{self.title} {self.slogan} {self.image}"


class home(models.Model):
    contact = models.CharField(max_length=100)
    brandName = models.CharField(max_length=100)
    twitter = models.CharField(max_length=100)
    facebook = models.CharField(max_length=100)
    linkedin = models.CharField(max_length=100)
    instagram = models.CharField(max_length=100)
    banner1T = models.CharField(max_length=100)
    banner1PD = models.CharField(max_length=100)
    banner2T = models.CharField(max_length=100)
    banner2PD = models.CharField(max_length=100)

    def __repr__(self) -> str:
        return f"{self.contact} {self.brandName}"


class aboutme(models.Model):
	bd_img = models.ImageField(upload_to='img')
	bd_title = models.CharField(max_length=100)
	button1N = models.CharField(max_length=100)
	button2N = models.CharField(max_length=100)
	button1L = models.CharField(max_length=100)
	button2L = models.CharField(max_length=100)
	AU_img = models.ImageField(upload_to='img')
	Au_text = models.TextField()
	aU_title = models.CharField(max_length=100)
	aU_details = models.TextField()
	banner1T = models.CharField(max_length=100)
	banner1PD = models.CharField(max_length=100)
	banner2T = models.CharField(max_length=100)
	banner2PD = models.CharField(max_length=100)


	def __repr__(self) -> str:
		return f"{self.bd_title} {self.aU_details}"


class services(models.Model):
	img = models.ImageField(upload_to='img')
	bd_title = models.CharField(max_length=100)
	button1N = models.CharField(max_length=100)
	button2N = models.CharField(max_length=100)
	button1L = models.CharField(max_length=100)
	button2L = models.CharField(max_length=100)
	sr_text = models.CharField(max_length=100)
	sr_title = models.CharField(max_length=100)
	sr_details = models.TextField()
	sr_btn = models.CharField(max_length=100)
	sr_btnL = models.CharField(max_length=100)
	banner1T = models.CharField(max_length=100)
	banner1PD = models.TextField()
	banner2T = models.CharField(max_length=100)
	banner2PD = models.TextField()
	banner3T = models.CharField(max_length=100)
	banner3PD = models.TextField()
	banner4T = models.CharField(max_length=100)
	banner4PD = models.TextField()
	banner5T = models.CharField(max_length=100)
	banner5PD = models.TextField()


	def __repr__(self) -> str:
		return f"{self.bd_title} {self.aU_details}"

class contactme(models.Model):
	bd_img = models.ImageField(upload_to='img')
	bd_title = models.CharField(max_length=100)
	button1N = models.CharField(max_length=100)
	button2N = models.CharField(max_length=100)
	button1L = models.CharField(max_length=100)
	button2L = models.CharField(max_length=100)
	topTx = models.CharField(max_length=100)
	topTi = models.CharField(max_length=100)
	conTi = models.CharField(max_length=100)
	locationT = models.CharField(max_length=100)
	location = models.CharField(max_length=100)
	emailT = models.CharField(max_length=100)
	email = models.CharField(max_length=100)
	numberT = models.CharField(max_length=100)
	number = models.CharField(max_length=100)


	def __repr__(self) -> str:
		return f"{self.bd_title} {self.bd_img}"


class features(models.Model):
	image = models.ImageField(upload_to='img')
	top_text = models.CharField(max_length=100)
	title = models.CharField(max_length=100)
	description = models.TextField()
	banner_1_title = models.CharField(max_length=100)
	banner_1_details = models.TextField()
	banner_2_title = models.CharField(max_length=100)
	banner_2_details = models.TextField()
	banner_3_title = models.CharField(max_length=100)
	banner_3_details = models.TextField()
	banner_4_title = models.CharField(max_length=100)
	banner_4_details = models.TextField()



	def __repr__(self) -> str:
		return f"{self.title} {self.description}"


class addproducts(models.Model):
	productId = models.UUIDField(primary_key=True ,editable=False)
	thumbnail = models.ImageField(upload_to='img' , null=True , blank=True)
	name = models.CharField(max_length=100)
	category = models.CharField(max_length=100)
	author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
	price = models.IntegerField()
	offerPrice = models.IntegerField(null=True)
	rating = models.FloatField(default=0)
	# offerParsentage = models.CharField(max_length=5,null=True)
	delivey_Time = models.IntegerField(default=7)
	certificate = models.TextField(default='Authoraised')
	description = models.TextField()
	url = models.TextField()
	star1 = models.IntegerField(default = 0)
	star2 = models.IntegerField(default = 0)
	star3 = models.IntegerField(default = 0)
	star4 = models.IntegerField(default = 0)
	star5 = models.IntegerField(default = 0)
	reviews = models.IntegerField(default = 0)
	sold = models.IntegerField(default=0)
	time = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.name} {self.price}"
	
	class Meta:
		indexes = [
			GinIndex(name='FarmGinIndex',fields=['name','description','category'])
		]
		
class visitedProduct(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(addproducts, on_delete=models.CASCADE)
    visited_on = models.DateTimeField(auto_now_add=True)
    
class Purchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(addproducts, on_delete=models.CASCADE)
    purchased_on = models.DateTimeField(auto_now_add=True)

class productimages(models.Model):
	product_id = models.ForeignKey(addproducts , on_delete=models.CASCADE , editable=False)
	image = models.ImageField(upload_to='img', null=True)
	url = models.TextField(null=True)

class contact_page(models.Model):
	id = models.AutoField(primary_key=True)
	image = models.ImageField(upload_to='img')
	top_title = models.CharField(max_length=100)
	button_1_name = models.CharField(max_length=100)
	button_2_name = models.CharField(max_length=100)
	button_1_link = models.CharField(max_length=100)
	button_2_link = models.CharField(max_length=100)
	contact_box_text = models.CharField(max_length=100)
	contact_box_title = models.CharField(max_length=100)
	conTi = models.CharField(max_length=100)
	location_title = models.CharField(max_length=100)
	location = models.CharField(max_length=100)
	email_title = models.CharField(max_length=100)
	email = models.CharField(max_length=100)
	number_title = models.CharField(max_length=100)
	number = models.CharField(max_length=100)


	def __repr__(self) -> str:
		return f"{self.top_title}"


class testimonial(models.Model):
	background_image = models.ImageField(upload_to='img', null=True, blank=True)
	profile_picture = models.ImageField(upload_to='img')
	description = models.TextField()
	claint_name = models.CharField(max_length=100)

	def __repr__(self) -> str:
		return f"{self.claint_name} "


class posts(models.Model):
	postId = models.UUIDField(default=uuid.uuid4(), primary_key=True, editable=False)
	background = models.ImageField(upload_to='img', null=True, blank=True)
	button_1_name = models.CharField(max_length=100, null=True, blank=True)
	button_2_name = models.CharField(max_length=100, null=True, blank=True)
	button_1_link = models.CharField(max_length=100, null=True, blank=True)
	button_2_link = models.CharField(max_length=100, null=True, blank=True)
	post_image1 = models.ImageField(upload_to='img', null=True, blank=True)
	post_image2 = models.ImageField(upload_to='img', null=True, blank=True)
	title = models.CharField(max_length=500)
	date = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.title} "
class post_details(models.Model):
	post = models.OneToOneField(posts, on_delete=models.CASCADE)
	details = RichTextField(null=True)

class post_comments(models.Model):
	commentId = models.UUIDField(unique=True, primary_key=True , editable=False)
	postId = models.ForeignKey(posts, on_delete=models.CASCADE)
	name = models.CharField(max_length=100)
	image = models.ImageField(upload_to='img', default='img/deafult.png')
	number = models.CharField(max_length=100)
	comment = models.TextField()
	date = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.name} "

	class Meta:
		ordering = ['-date']


class comments_reply(models.Model):
	replyId = models.AutoField(primary_key=True)
	parent = models.ForeignKey(post_comments, on_delete=models.CASCADE)
	postId = models.ForeignKey(posts, on_delete=models.CASCADE)
	childrens = models.IntegerField(null=True, blank=True)
	name = models.CharField(max_length=100)
	image = models.ImageField(upload_to='img', default='img/deafult.png')
	number = models.CharField(max_length=100)
	reply = models.TextField()
	date = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.name} "

class messageme(models.Model):
	id = models.AutoField(primary_key=True)
	name = models.CharField(max_length=100)
	email = models.CharField(max_length=100)
	number = models.CharField(max_length=100)
	message = models.TextField()
	sent_date = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.name} {self.message}"

class chat(models.Model):
	message = models.TextField()
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	type = models.IntegerField(null=True, blank=True)
	seen = models.IntegerField(default='0')
	sent_date = models.DateTimeField(auto_now_add=True)

	def __repr__(self) -> str:
		return f"{self.id}:{self.user}:{self.message}"

	# class Meta:
	# 	ordering = ['-sent_date']


class reply(models.Model):
	number_of_message = models.IntegerField(default=0)
	user = models.OneToOneField(User, on_delete=models.CASCADE)

	def __repr__(self) -> str:
		return f"{self.number_of_message}"

class profile(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	name = models.CharField(max_length=100, null=True , blank=True)
	number = models.CharField(max_length=20, null=True , blank=True)
	nationality = models.CharField(max_length=100, null=True , blank=True)
	date_of_birth = models.CharField(max_length=200,null=True , blank=True)
	gender = models.CharField(max_length=10, null=True , blank=True)
	address = models.CharField(max_length=5000,null=True , blank=True)
	image = models.ImageField(upload_to='img', default='/img/deafult.png')

	def __str__(self) -> str:
		return self.user.username
 

class address_book(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	name = models.CharField(max_length=100)
	number = models.IntegerField()
	division = models.ForeignKey('divisions', on_delete=models.DO_NOTHING)
	city = models.ForeignKey('citys', on_delete=models.DO_NOTHING)
	area = models.ForeignKey('areas', on_delete=models.DO_NOTHING)
	address = models.CharField(max_length=1000)
	label = models.CharField(max_length=100)
	default = models.BooleanField(default=False)

	def __repr__(self) -> str:
		return f'{self.user} {self.number}'

class addorderedProduct(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	product = models.ForeignKey(addproducts, on_delete=models.CASCADE, null=True)
	ordered_date = models.DateTimeField(auto_now_add=True)
	date = models.DateTimeField(auto_now_add=True)
	amount = models.IntegerField()
	items = models.IntegerField(default=1, null=True)
	qty = models.IntegerField(default=1, null=True)
	order_id = models.CharField(editable=False, max_length=100)
	status = models.CharField(max_length=100, default='Received', choices=[
		('Received','Received'),
		('In Progress','In Progress'),
		('Packaging','Packaging'),
		('On The Way','On The Way'),
		('Placed','Placed'),
	])
	willdeliver = models.DateTimeField(default=datetime.date.today()+datetime.timedelta(days=7), editable=False)
	address = models.ForeignKey(address_book, on_delete=models.CASCADE , blank=True, null=True)
	from_cart = models.BooleanField(default=False)
	did_review = models.BooleanField(default=False)
	payment = models.CharField(max_length=100, default='cod')
	complete = models.BooleanField(default=False)
	def __repr__(self) -> str:
		return f'{self.user} {self.product}'
	
	@property
	def timestamp(self):
		now = datetime.date.today()
		if self.date == now:
			return "today"
		elif self.date == (now - timedelta(days=1)):
			return "yesterday"
		else:
			return self.date.strftime("%d %m")


class divisions(models.Model):
	division = models.CharField(max_length=100)

	def __repr__(self) -> str:
		return f'{self.division}'

class citys(models.Model):
	city = models.CharField(max_length=200)
	connect_division = models.ForeignKey(divisions, on_delete=models.CASCADE)
	def __repr__(self) -> str:
		return f'{self.city}'

class areas(models.Model):
	area = models.CharField(max_length=300)
	connect_city = models.ForeignKey(citys, on_delete=models.CASCADE)
	def __repr__(self) -> str:
		return f'{self.area}'


class cartItem(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	qty = models.IntegerField()
	product = models.ForeignKey(addproducts, on_delete=models.SET_NULL , blank=True, null=True)
	place_for_order = models.BooleanField(default=False)

	def number_of_product(self):
		return cartItem.objects.filter(user = self.user).count()


class order_cart_products(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	qty = models.IntegerField()
	product = models.ForeignKey(addproducts, on_delete=models.SET_NULL, blank=True , null=True)
	order_id = models.ForeignKey(addorderedProduct, on_delete=models.CASCADE)
	subtotal = models.IntegerField()
	cancelled = models.BooleanField(default=False)

class product_review(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	product = models.ForeignKey(addproducts, on_delete=models.CASCADE)
	rating = models.IntegerField()
	opinion = models.TextField()
	date = models.DateTimeField(auto_now_add=True)


class LLMChatUser(models.Model):
	session_id = models.CharField(max_length=255,blank=True,null=True)
	user = models.OneToOneField(User,on_delete=models.SET_NULL,blank=True,null=True)

class LLMChatInbox(models.Model):
	user = models.ForeignKey(LLMChatUser,on_delete=models.CASCADE)
	query = models.TextField()
	answer = models.TextField()
	response = models.JSONField()
	received_at = models.DateTimeField(auto_now_add=True)

class GeminiAccessToken(models.Model):
    token = models.CharField(max_length=255)

    def __str__(self):
        return self.token
    
class LLMSystemPrompt(models.Model):
    prompt = models.TextField(default="You are a intelligent virtual assistant.")

    def __str__(self):
        return self.prompt[:20]