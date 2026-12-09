

from django.urls import path
from .views import CartListView, DeliveryListView, completed, pay_order,payment_result

urlpatterns = [
    path('completed',completed,name='completed'),
    path('delivery', DeliveryListView.as_view(),name='delivery'),
    path('cart',CartListView.as_view(),name='cart'),
    path('pay/<int:order_id>/',pay_order,name="pay_order"),
    path('payment-result/<int:order_id>/',payment_result,name="payment_result"),

]