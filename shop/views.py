from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from django.views.generic import ListView, CreateView, UpdateView
from django.views import View
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Product, Purchase, Return
from .forms import CustomUserCreationForm, PurchaseForm
from .mixins import AdminRequiredMixin




class ProductListView(ListView):
    model = Product
    template_name = 'shop/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.all().order_by('name')



class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'shop/register.html'
    success_url = reverse_lazy('shop:product_list')

    def form_valid(self, form):
        response=super().form_valid(form)
        self.object.wallet=10000
        self.object.save()
        return response


class UserLoginView(LoginView):
    template_name = 'shop/login.html'


class PurchaseCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        form = PurchaseForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Некорректное количество!")
            return redirect('shop:product_list')

        quantity = form.cleaned_data['quantity']

        if quantity >product.stock:
            messages.error(request, "Недостаточно товара на складе!")
            return redirect('shop:product_list')

        total_price = quantity * product.price
        if request.user.wallet < total_price:
            messages.error(request, "Недостаточно денег в кошельке!")
            return redirect('shop:product_list')


        with transaction.atomic():
            Purchase.objects.create(
                user=request.user,
                product=product,
                quantity=quantity
            )

            product.stock -= quantity
            product.save()

            request.user.wallet -= total_price
            request.user.save()

        messages.success(request, "Покупка успешно оформлена!")
        return redirect('shop:product_list')


class MyPurchaseListView(ListView, LoginRequiredMixin):
    model = Purchase
    template_name = 'shop/purchase_list.html'
    context_object_name = 'purchases'

    def get_queryset(self):
        return(Purchase.objects
               .filter(user=self.request.user)
               .select_related('product')
               .order_by('-created_at'))


class ReturnRequestView(LoginRequiredMixin, View):
    def post(self, request, purchase_id):
        purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user)

        if hasattr(purchase, 'returns'):
            messages.error(request, "Вы уже отправили запрос на возврат по этой покупке.")
            return redirect('shop:my_purchases')

        now = timezone.now()
        diff_seconds = (now - purchase.created_at).total_seconds()
        if diff_seconds > 180:
            messages.error(request, "Возврат невозможен: прошло больше 3 минут после покупки.")
            return redirect('shop:my_purchases')

        Return.objects.create(purchase=purchase)
        messages.success(request, "Запрос на возврат отправлен. Ожидайте подтверждения админа.")
        return redirect('shop:my_purchases')


class AdminProductListView(AdminRequiredMixin, ListView):
    model = Product
    template_name= 'shop/admin/product_list.html'
    context_object_name = 'products'
    ordering = ['name']


class AdminReturnListView(AdminRequiredMixin, ListView):
    model = Return
    template_name = 'shop/admin/return_list.html'
    context_object_name = 'returns'
    ordering = ['-created_at']

    def get_queryset(self):
        return (Return.objects.select_related("purchase__user", "purchase__product").order_by('-created_at'))



class AdminReturnApproveView(AdminRequiredMixin, View):
    def post(self, request, pk):
        ret=get_object_or_404(Return, pk=pk)

        with transaction.atomic():
            purchase =ret.purchase
            product = purchase.product
            user = purchase.user

            total_price = purchase.quantity * product.price

            product.stock += purchase.quantity
            product.save()
            user.wallet += total_price
            user.save()
            purchase.delete()
            ret.delete()
            messages.success(request, "Возврат подтверджён!")
            return redirect('shop:admin_returns')


class AdminReturnDeclineView(AdminRequiredMixin, View):
    def post(self, request, pk):
        ret=get_object_or_404(Return, pk=pk)

        with transaction.atomic():
            ret.delete()

        messages.info(request,"Возврат отклонён")
        return redirect('shop:admin_returns')


class  AdminProductCreateView(AdminRequiredMixin, CreateView):
    model = Product
    fields = ['name', 'description', 'price','image', 'stock']
    template_name = 'shop/admin/product_form.html'
    success_url = reverse_lazy('shop:admin_products')



class AdminProductUpdateView(AdminRequiredMixin, UpdateView):
    model = Product
    fields = ['name', 'description', 'price', 'image', 'stock']
    template_name = 'shop/admin/product_form.html'
    success_url = reverse_lazy('shop:admin_products')
