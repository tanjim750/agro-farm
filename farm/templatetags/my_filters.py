from django import template
from datetime import timedelta, datetime
# register filter for template

register=template.Library()

@register.filter(name='range')
def filter_range(start, end):
    return range(start, end+1)

@register.filter(name='times') 
def times(number):
    return range(number)

@register.filter()
def str_to_int(value):
    return int(value)

@register.filter()
def multiply(number, value):
    return int(number)*int(value)

@register.filter()
def timestamp(date):
    now = datetime.now()
    if date.date() == now.date():
        return "today"
    elif date.date() == (now - timedelta(days=1)).date():
        return "yesterday"
    elif (now - date) < timedelta(minutes=1):
        return "now"
    elif (now - date) < timedelta(hours=1):
        return str((now - date).seconds // 60) + " mins ago"
    else:
        return str((now - date).seconds // 3600) + " hours ago"

@register.filter()
def cap(num,add):
    return num+add

@register.filter()
def tracking_status(status):
    if status == 'Recevied':
        return 1
    elif status == 'In Progress':
        return 2
    elif status == 'Packaging':
        return 3
    elif status == 'On The Way':
        return 4
    elif status == 'Placed':
        return 5
    else:
        return 1