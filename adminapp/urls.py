from django.urls import path
from . import views

urlpatterns = [
    path('login/',views.admin_login,name='admin_login'),
    path('dashboard/',views.dashboard,name='admin_dashboard'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('books/',views.books,name='admin_books'),
    path('customers/',views.customers,name='admin_customers'),
    path('customers/edit/<int:user_id>/', views.edit_customer, name='admin_edit_customer'),
    path('customers/delete/<int:user_id>/', views.delete_customer, name='admin_delete_customer'),
    path('orders/', views.orders, name='admin_orders'),
    path('orders/delete/<int:order_id>/', views.delete_order, name='admin_delete_order'),   
    path('orders/view/<int:order_id>/', views.view_order, name='admin_view_order'),
    path('messages/', views.messages_page, name='admin_messages'),
    path('messages/delete/<int:message_id>/', views.delete_message, name='admin_delete_message'),
    path('orders/', views.admin_orders, name='admin_orders'),
    path('orders/view/<int:order_id>/', views.admin_view_order, name='admin_view_order'),
    path('orders/delete/<int:order_id>/', views.admin_delete_order, name='admin_delete_order'),

]