from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from apps.pages.models import Product
from django.contrib.auth.models import User # For potential future use if authentication is needed

# Helper function to create a product easily
def create_product(**kwargs):
    defaults = {
        "name": "Test Product",
        "info": "Some default info",
        "price": 100,
        "quantity": 10,
        "category": "Test Category",
        "supplier": "Test Supplier",
    }
    defaults.update(kwargs)
    return Product.objects.create(**defaults)

class ProductModelTests(TestCase):

    def test_product_creation_all_fields(self):
        """Test creating a Product instance with all specified fields."""
        now = timezone.now()
        product = Product.objects.create(
            name="Laptop Pro",
            info="High-end laptop",
            price=1200,
            quantity=50,
            category="Electronics",
            supplier="SupplierX"
        )
        self.assertEqual(product.name, "Laptop Pro")
        self.assertEqual(product.info, "High-end laptop")
        self.assertEqual(product.price, 1200)
        self.assertEqual(product.quantity, 50)
        self.assertEqual(product.category, "Electronics")
        self.assertEqual(product.supplier, "SupplierX")
        self.assertTrue(product.date_added is not None)
        self.assertTrue(product.last_updated is not None)
        # Check if date_added is reasonably close to now
        self.assertTrue((now - product.date_added).total_seconds() < 5)

    def test_product_default_values(self):
        """Test default values for quantity, date_added, and last_updated."""
        product = Product.objects.create(name="Minimal Product", price=50)
        self.assertEqual(product.quantity, 0) # Default for quantity
        self.assertIsNotNone(product.date_added)
        self.assertIsNotNone(product.last_updated)
        self.assertEqual(product.info, '') # Default for info
        self.assertEqual(product.category, '') # Default for category (blank=True)
        self.assertEqual(product.supplier, '') # Default for supplier (blank=True)


    def test_product_str_method(self):
        """Test the __str__ method of the Product model."""
        product = Product.objects.create(name="String Test Product")
        self.assertEqual(str(product), "String Test Product")

class InventoryViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        # Create a user for potential login needs (though not strictly used yet)
        cls.user = User.objects.create_user(username='testuser', password='password123')
        
        # Create some products for testing
        cls.product1 = create_product(name="Product Alpha", price=10, quantity=5)
        cls.product2 = create_product(name="Product Beta", price=20, quantity=15, category="Cat1")
        cls.product_for_delete = create_product(name="Product Gamma", price=30)

    def setUp(self):
        # Client instance for making requests
        self.client = Client()
        # Optionally log in the user if your views require authentication
        # self.client.login(username='testuser', password='password123')

    # ProductListView Tests
    def test_product_list_view_status_code_and_template(self):
        """Test ProductListView loads, returns 200, and uses correct template."""
        response = self.client.get(reverse('inventory:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/product_list.html')

    def test_product_list_view_displays_products(self):
        """Test ProductListView displays products created in setup."""
        response = self.client.get(reverse('inventory:product_list'))
        self.assertContains(response, self.product1.name)
        self.assertContains(response, self.product2.name)
        self.assertContains(response, self.product1.price) # Check for price as well
        self.assertContains(response, self.product2.quantity) # Check for quantity

    def test_product_list_view_no_products(self):
        """Test ProductListView shows a message if there are no products."""
        Product.objects.all().delete() # Delete all products
        response = self.client.get(reverse('inventory:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No products found.") # As per product_list.html

    # ProductCreateView Tests
    def test_product_create_view_get(self):
        """Test GET request for ProductCreateView."""
        response = self.client.get(reverse('inventory:product_add'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/product_form.html')

    def test_product_create_view_post_valid(self):
        """Test POST request with valid data to ProductCreateView."""
        initial_product_count = Product.objects.count()
        product_data = {
            "name": "New Gadget",
            "info": "Shiny new gadget",
            "price": 199,
            "quantity": 25,
            "category": "Gadgets",
            "supplier": "GadgetFactory"
        }
        response = self.client.post(reverse('inventory:product_add'), data=product_data)
        self.assertEqual(Product.objects.count(), initial_product_count + 1)
        self.assertRedirects(response, reverse('inventory:product_list'))
        new_product = Product.objects.latest('id')
        self.assertEqual(new_product.name, "New Gadget")
        self.assertEqual(new_product.quantity, 25)

    def test_product_create_view_post_invalid_missing_name(self):
        """Test POST with invalid data (missing name) to ProductCreateView."""
        initial_product_count = Product.objects.count()
        product_data = {
            "info": "Info without a name",
            "price": 50, # Name is required
        }
        response = self.client.post(reverse('inventory:product_add'), data=product_data)
        self.assertEqual(response.status_code, 200) # Should re-render form with errors
        self.assertEqual(Product.objects.count(), initial_product_count) # No product created
        self.assertFormError(response, 'form', 'name', 'This field is required.')

    # ProductUpdateView Tests
    def test_product_update_view_get(self):
        """Test GET request for ProductUpdateView."""
        response = self.client.get(reverse('inventory:product_edit', args=[self.product1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/product_form.html')
        self.assertContains(response, self.product1.name) # Check if form is pre-filled

    def test_product_update_view_post_valid(self):
        """Test POST with valid data to ProductUpdateView."""
        updated_name = "Updated Product Alpha"
        updated_quantity = self.product1.quantity + 5
        product_data = {
            "name": updated_name,
            "info": self.product1.info,
            "price": self.product1.price,
            "quantity": updated_quantity,
            "category": self.product1.category,
            "supplier": self.product1.supplier,
        }
        response = self.client.post(reverse('inventory:product_edit', args=[self.product1.pk]), data=product_data)
        self.assertRedirects(response, reverse('inventory:product_list'))
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, updated_name)
        self.assertEqual(self.product1.quantity, updated_quantity)

    def test_product_update_view_post_invalid_clear_name(self):
        """Test POST with invalid data (cleared name) to ProductUpdateView."""
        original_name = self.product1.name
        product_data = {
            "name": "", # Invalid: name cannot be empty
            "info": self.product1.info,
            "price": self.product1.price,
            "quantity": self.product1.quantity,
        }
        response = self.client.post(reverse('inventory:product_edit', args=[self.product1.pk]), data=product_data)
        self.assertEqual(response.status_code, 200) # Re-renders form with errors
        self.assertFormError(response, 'form', 'name', 'This field is required.')
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, original_name) # Name should not have changed

    # ProductDeleteView Tests
    def test_product_delete_view_get(self):
        """Test GET request for ProductDeleteView."""
        response = self.client.get(reverse('inventory:product_delete', args=[self.product_for_delete.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inventory/product_confirm_delete.html')
        self.assertContains(response, self.product_for_delete.name) # Check for product name in confirmation

    def test_product_delete_view_post(self):
        """Test POST request to ProductDeleteView."""
        initial_product_count = Product.objects.count()
        pk_to_delete = self.product_for_delete.pk
        
        response = self.client.post(reverse('inventory:product_delete', args=[pk_to_delete]))
        self.assertRedirects(response, reverse('inventory:product_list'))
        self.assertEqual(Product.objects.count(), initial_product_count - 1)
        with self.assertRaises(Product.DoesNotExist):
            Product.objects.get(pk=pk_to_delete)

    def test_product_delete_non_existent(self):
        """Test POST request to ProductDeleteView for a non-existent product."""
        non_existent_pk = self.product_for_delete.pk + 1000 # Assumed non-existent
        # Ensure it's actually gone if it was deleted in a previous test run within the class
        Product.objects.filter(pk=non_existent_pk).delete()

        response = self.client.post(reverse('inventory:product_delete', args=[non_existent_pk]))
        self.assertEqual(response.status_code, 404) # Should return 404
      
    def test_update_non_existent_product_get(self):
        """Test GET request for ProductUpdateView with a non-existent product."""
        non_existent_pk = self.product1.pk + 1000
        Product.objects.filter(pk=non_existent_pk).delete()
        response = self.client.get(reverse('inventory:product_edit', args=[non_existent_pk]))
        self.assertEqual(response.status_code, 404)

    def test_update_non_existent_product_post(self):
        """Test POST request for ProductUpdateView with a non-existent product."""
        non_existent_pk = self.product1.pk + 1000
        Product.objects.filter(pk=non_existent_pk).delete()
        product_data = {"name": "Trying to update non-existent"}
        response = self.client.post(reverse('inventory:product_edit', args=[non_existent_pk]), data=product_data)
        self.assertEqual(response.status_code, 404)

```
