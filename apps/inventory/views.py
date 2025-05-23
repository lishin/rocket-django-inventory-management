from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from apps.pages.models import Product

class ProductListView(ListView):
    model = Product
    template_name = 'inventory/product_list.html'  # Or your desired template path
    context_object_name = 'products'

class ProductCreateView(CreateView):
    model = Product
    fields = ['name', 'info', 'price', 'quantity', 'category', 'supplier']  # Specify fields from Product model
    template_name = 'inventory/product_form.html'  # Or your desired template path
    success_url = reverse_lazy('inventory:product_list') # Assuming you'll have a URL named 'product_list' in 'inventory' namespace

class ProductUpdateView(UpdateView):
    model = Product
    fields = ['name', 'info', 'price', 'quantity', 'category', 'supplier']  # Specify fields from Product model
    template_name = 'inventory/product_form.html'  # Or your desired template path
    success_url = reverse_lazy('inventory:product_list')

class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'inventory/product_confirm_delete.html'  # Or your desired template path
    success_url = reverse_lazy('inventory:product_list')
