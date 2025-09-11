
import haystack
from haystack import indexes
from .models import addproducts

class addproductsIndex(indexes.SearchIndex, indexes.Indexable):
    text = indexes.CharField(document=True, use_template=True)
    author = indexes.CharField(model_attr='author')
    name = indexes.CharField(model_attr='name')
    description = indexes.CharField(model_attr='description')
    
    def get_model(self):
        return addproducts
    
    def index_queryset(self, using=None):
        return self.get_model().objects.all()