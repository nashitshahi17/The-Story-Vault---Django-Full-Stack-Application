from django.shortcuts import *
from main.models import OrderItem, User, Book, Cart, CartItem, Order
from main.models import ContactMessage
from django.contrib import messages
from django.core.mail import send_mail
import razorpay
from django.conf import settings
# Create your views here.

def home(request):
    if request.session.get('user_role') == 'admin':
        return redirect('admin_dashboard')
    
    user_name = request.session.get('user_name')
    user_role = request.session.get('user_role')
    user_id = request.session.get('user_id')
    
    books = Book.objects.all()  # fetch all books
    cart = None
    
    if user_id:
        try:
            cart = Cart.objects.get(user_id=user_id)
        except Cart.DoesNotExist:
            cart = None

    return render(request, 'index.html', {
        'user_name': user_name,
        'user_role': user_role,
        'books': books,
        'cart': cart
    })


def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirmpassword = request.POST.get('confirmpassword')

        if password != confirmpassword:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        u = User(
            name = name,
            email = email,
            password = password,
            confirmpassword = confirmpassword
        )
        u.save()

        messages.success(request, "User registered successfully!")
        return redirect('home')
    return render(request,'reg.html')

def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            u = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request,'User not Found')
            return redirect('login')
        
        if u.password == password:
            # LOGIN SUCCESS
            request.session['user_id'] = u.id
            request.session['user_name'] = u.name
            request.session['user_role'] = u.role

            messages.success(request, "Login successful! Welcome back 📚", extra_tags="login")

            if u.role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, "Invalid password")
            return redirect('login')

    return render(request,'login.html')


def logout(request):
    request.session.flush()
    messages.success(request,'Logged Out Successfully',extra_tags="logout")
    return redirect('home')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        c = ContactMessage(
            name = name,
            email = email,
            subject = subject,
            message = message
        )
        c.save()

        send_mail(
            subject=f'New Contact:{subject}',
            message=f'Name: {name}\nEmail: {email}\n\nMessage:\n{message}',
            from_email=email,
            recipient_list=['admin@example.com'],  # change this
            fail_silently=True
        )
        messages.success(request, "Your message has been sent successfully!")
        return redirect('contact')
    return render(request,'contact.html',{'user_name': request.session.get('user_name'), 'user_role':request.session.get('user_role')})

def aboutus(request):
    return render(request,'aboutus.html',{'user_name': request.session.get('user_name'), 'user_role':request.session.get('user_role')})

def add_to_cart(request, book_id):
    if not request.session.get('user_id'):
        messages.error(request, "Please login to add items to your cart")
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    book = get_object_or_404(Book, id=book_id)

    cart, created = Cart.objects.get_or_create(user=user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, book=book)
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f"'{book.title}' added to cart!", extra_tags="added")
    return redirect('home')

def checkout(request):
    if not request.session.get('user_id'):
        messages.error(request, "Please login to checkout")
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    cart = get_object_or_404(Cart, user=user)

    if not cart.items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('home')

    # Razorpay client
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    amount = int(cart.total_price * 100)

    # Create Razorpay Order
    razorpay_order = client.order.create(dict(
        amount=amount,
        currency="INR",
        payment_capture=1
    ))

    context = {
        "order_id": razorpay_order["id"],
        "amount": amount,
        "cart": cart,
        "razorpay_key": settings.RAZORPAY_KEY_ID,
        "user_name": request.session.get('user_name')
    }

    return render(request, "payment.html", context)

def payment_success(request):
    user = get_object_or_404(User, id=request.session['user_id'])
    cart = get_object_or_404(Cart, user=user)

    order = Order.objects.create(
        user=user,
        total_amount=cart.total_price,
        status='completed'
    )

    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            book=item.book,
            quantity=item.quantity,
            price=item.book.price
        )

    cart.items.all().delete()

    messages.success(request, "Order placed successfully!")
    return redirect("home")

def view_cart(request):
    if not request.session.get('user_id'):
        messages.error(request, "Please login to view your cart")
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    cart, _ = Cart.objects.get_or_create(user=user)

    return render(request, 'cart.html', {
        'cart': cart,
        'user_name': request.session.get('user_name'),
        'user_role': request.session.get('user_role'),
    })

def remove_from_cart(request, item_id):
    if not request.session.get('user_id'):
        messages.error(request, "Please login to modify your cart")
        return redirect('login')

    item = get_object_or_404(CartItem, id=item_id)

    item.delete()
    messages.success(request, "Item removed from cart")
    return redirect('view_cart')

def buy_now(request, book_id):
    if not request.session.get('user_id'):
        messages.error(request, "Please login first")
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    book = get_object_or_404(Book, id=book_id)

    cart, _ = Cart.objects.get_or_create(user=user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, book=book)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('checkout')


def checkout_details(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    cart = get_object_or_404(Cart, user=user)

    if not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('home')

    return render(request, "checkout_details.html", {"cart": cart})


def process_checkout(request):
    if request.method == "POST":

        user_id = request.session.get("user_id")
        if not user_id:
            messages.error(request, "Please login first.")
            return redirect("login")

        user = User.objects.get(id=user_id)
        cart = Cart.objects.get(user=user)

        if not cart.items.exists():
            messages.error(request, "Your cart is empty.")
            return redirect("home")

        name = request.POST.get("name")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        payment_method = request.POST.get("payment_method")

        order = Order.objects.create(
            user=user,
            name=name,
            phone=phone,
            address=address,
            payment_method=payment_method,
            total_amount=cart.total_price,
            status="pending"
        )

        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                book=item.book,
                quantity=item.quantity,
                price=item.book.price
            )

        cart.items.all().delete()

        messages.success(request, "Order placed successfully!")
        return redirect("payment_success")

    return redirect("home")



    
def payment(request):
    user = get_object_or_404(User, id=request.session['user_id'])
    cart = get_object_or_404(Cart, user=user)

    amount = int(cart.total_price * 100)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })

    return render(request, "payment.html", {
        "order_id": order["id"],
        "amount": amount,
        "razorpay_key": settings.RAZORPAY_KEY_ID
    })


def payment_page(request):
    method = request.session.get('checkout_method')

    if method == "cod":
        return redirect("payment_success")

    elif method == "upi":
        return render(request, "upi_payment.html")

    elif method == "card":
        return render(request, "card_payment.html")

    else:
        messages.error(request, "Invalid payment method")
        return redirect("checkout_details")

def checkout_details(request):
    user_id = request.session.get("user_id")

    if not user_id:
        messages.error(request, "Please login first.")
        return redirect("login")

    user = User.objects.get(id=user_id)

    return render(request, "checkout_details.html", {
        "user_name": user.name,
        "user_role": user.role
    })
