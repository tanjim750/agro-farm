from admin_dashboard.models import HitCounter
import requests
class HitCountMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        # x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        # if x_forwarded_for:
        #     ip = x_forwarded_for.split(',')[0]
        # else:
        #     ip = request.META.get('REMOTE_ADDR')
        response = requests.get('https://api64.ipify.org?format=json').json()
        ip = response["ip"]
        
        hit, created = HitCounter.objects.get_or_create(ip_address=ip)
        if created:
            hit.count = 1
            if request.user:
                hit.user = request.user
        else:
            hit.count += 1
        hit.save()
        response = self.get_response(request)
        return response

