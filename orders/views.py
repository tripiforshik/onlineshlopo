import uuid
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView
from orders.models import Order
from accounts.models import Profile
from django.views.decorators.http import require_POST
from yookassa import Configuration, Payment
from django.conf import settings
from django.contrib.auth.decorators import login_required


class CartListView(ListView):
    model = Order
    template_name = 'orders/cart.html'
    context_object_name = 'order_list'

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = queryset.filter(user=self.request.user, status=Order.Status.CART)
        self.total = 0
        if queryset:
            for order in queryset:
                self.total += order.product.price
        return queryset

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total'] = self.total
        profile = Profile.objects.get(user=self.request.user)

        context["profile"] = profile
        return context



class DeliveryListView(ListView):
    model = Order
    template_name ="orders/delivery.html"
    context_object_name ="orders_list"
    def get_queryset(self):
        queryset=super().get_queryset()
        queryset=queryset.filter(user=self.request.user).exclude(status=Order.Status.CART).order_by("-datetime_updated")
        return queryset

def completed(request):
    return render(request, "orders/completed.html")


@login_required(login_url='login')
@require_POST
def pay_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    if order.is_paid:
        return redirect("payment_result", order_id=order.id)
    Configuration.account_id = settings.YOOKASSA_SHOP_ID
    Configuration.secret_key = settings.YOOKASSA_SECRET_KEY
    order.payment_amount = order.product.price
    result_path = reverse("payment_result", args=[order_id])
    scheme = "http" if settings.DEBUG else "https"
    return_url = f"{scheme}://{request.get_host()}{result_path}"
    try:
        payment = Payment.create({
            "amount": {"value": str(order.payment_amount), "currency": "RUB"},
            "capture": True,
            "confirmation": {"type": "redirect", "return_url": return_url},
            "description": f"Заказ№{order.id}",

        }, str(uuid.uuid4()))
    except Exception:
        return HttpResponse("Не удалось связаться с ЮKassa. Попробуйте позже.", status=502)
    order.payment_id=payment.id
    order.save()
    return redirect(payment.confirmation.confirmation_url)
def payment_result(request,order_id):
    order=get_object_or_404(Order,pk=order_id,user=request.user)
    state="not_started"
    if order.payment_id:
        Configuration.account_id = settings.YOOKASSA_SHOP_ID
        Configuration.secret_key = settings.YOOKASSA_SECRET_KEY
        try:
            payment=Payment.find_one(order.payment_id)
        except Exception:
            return HttpResponse("Не удалось связаться с ЮKassa. Попробуйте позже.", status=502)
        state=payment.status
        if state=="succeeded":
            order.is_paid=True
            order.status=Order.Status.CREATED
            order.save()

    return render(request,"orders/payment_result.html",context={"order":order,"payment_state":state})