

from django.urls import path
from .views import CartListView, delivery, completed, pay_order,payment_result

urlpatterns = [
    path('completed',completed,name='completed'),
    path('delivery',delivery,name='delivery'),
    path('cart',CartListView.as_view(),name='cart'),
    path('pay/<int:order_id>/',pay_order,name="pay_order"),
    path('payment-result/<int:order_id>/',payment_result,name="payment_result"),

]