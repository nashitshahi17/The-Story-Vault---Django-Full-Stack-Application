from django.shortcuts import *
from django.contrib import messages
from main.models import User, Book, Order, ContactMessage

# Create your views here.
def admin_required(view_func):
    """Decorator to check if admin is logged in"""
    def wrapper(request, *args, **kwargs):
        if request.session.get('user_role') == 'admin':
            return view_func(request, *args, **kwargs)
        messages.error(request, "You must be logged in as admin to access this page.")
        return redirect('admin_login')
    return wrapper

def admin_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            u = User.objects.get(email=email, role='admin')  # only admin allowed
        except User.DoesNotExist:
            messages.error(request, "Invalid credentials or not an admin")
            return redirect('admin_login')

        if u.password == password:
            request.session['user_id'] = u.id
            request.session['user_name'] = u.name
            request.session['user_role'] = u.role
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid password")
            return redirect('admin_login')
    return render(request, "adminapp/admin_login.html")

@admin_required
def dashboard(request):
    user_name = request.session.get('user_name')
    return render(request, 'adminapp/dashboard.html', {'user_name': user_name})

def admin_logout(request):
    request.session.flush()
    messages.success(request, "Logged out successfully!",extra_tags="logout")
    return redirect('home')

@admin_required
def books(request):
    books = Book.objects.all().order_by('-created_at')
    return render(request,'adminapp/books.html',{'books': books})

@admin_required
def customers(request):
    customers = User.objects.filter(role='user').order_by('-id')
    return render(request, 'adminapp/customers.html', {
        'customers': customers
    })

@admin_required
def edit_customer(request, user_id):
    user = get_object_or_404(User, id=user_id, role='user')

    if request.method == 'POST':
        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.save()

        messages.success(request, "Customer updated successfully")
        return redirect('admin_customers')

    return render(request, 'adminapp/edit_customer.html', {
        'customer': user
    })

@admin_required
def delete_customer(request, user_id):
    user = get_object_or_404(User, id=user_id, role='user')
    user.delete()

    messages.success(request, "Customer deleted successfully")
    return redirect('admin_customers')

@admin_required
def orders(request):
    orders = Order.objects.select_related('user').all().order_by('-id')
    return render(request, 'adminapp/orders.html', {'orders': orders})

@admin_required
def delete_order(request, order_id):
    Order.objects.filter(id=order_id).delete()
    messages.success(request, "Order deleted successfully")
    return redirect('admin_orders')

@admin_required
def view_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = order.order_items.all()  # NEW: get all books in this order
    return render(request, 'adminapp/view_order.html', {
        'order': order,
        'order_items': order_items
    })

@admin_required
def messages_page(request):
    messages_list = ContactMessage.objects.order_by('-created_at')
    return render(request, 'adminapp/messages.html', {
        'messages': messages_list
    })


@admin_required
def delete_message(request, message_id):
    msg = get_object_or_404(ContactMessage, id=message_id)
    msg.delete()
    return redirect('admin_messages')


from django.shortcuts import render, get_object_or_404, redirect
from main.models import Order, OrderItem

def admin_orders(request):
    orders = Order.objects.all().order_by("-id")
    return render(request, "adminapp/orders.html", {"orders": orders})

def admin_view_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "adminapp/view_order.html", {"order": order})

def admin_delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.delete()
    return redirect("admin_orders")


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from main.models import User, Book, Order, ContactMessage, OrderItem

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.session.get('user_role') == 'admin':
            return view_func(request, *args, **kwargs)
        messages.error(request, "Admin login required.")
        return redirect('admin_login')
    return wrapper

def admin_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            admin = User.objects.get(email=email, role='admin')
        except User.DoesNotExist:
            messages.error(request, "Invalid admin credentials.")
            return redirect("admin_login")

        if password == admin.password:
            request.session['user_id'] = admin.id
            request.session['user_name'] = admin.name
            request.session['user_role'] = "admin"
            return redirect("admin_dashboard")

        messages.error(request, "Incorrect password.")
        return redirect("admin_login")

    return render(request, "adminapp/admin_login.html")


@admin_required
def dashboard(request):
    return render(request, "adminapp/dashboard.html")


@admin_required
def books(request):
    return render(request, "adminapp/books.html", {"books": Book.objects.all()})


@admin_required
def customers(request):
    return render(request, "adminapp/customers.html", {
        "customers": User.objects.filter(role="user")
    })


@admin_required
def orders(request):
    orders = Order.objects.select_related("user").order_by("-id")
    return render(request, "adminapp/orders.html", {"orders": orders})


@admin_required
def view_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    items = order.order_items.all()
    return render(request, "adminapp/view_order.html", {
        "order": order,
        "order_items": items
    })


@admin_required
def delete_order(request, order_id):
    Order.objects.filter(id=order_id).delete()
    messages.success(request, "Order deleted.")
    return redirect("admin_orders")
