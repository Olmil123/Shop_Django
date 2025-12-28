from django.urls import path
from .views import (
    ProductListView,
    RegisterView,
    UserLoginView,
    PurchaseCreateView,
    MyPurchaseListView,
    ReturnRequestView,
    AdminProductListView,
    AdminReturnListView,
    AdminReturnApproveView,
    AdminReturnDeclineView,
    AdminProductCreateView,
    AdminProductUpdateView

)
from django.contrib.auth.views import LogoutView

app_name='shop'

urlpatterns = [
    path('', ProductListView.as_view(), name='product_list'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='shop:product_list'), name='logout'),

    path('buy/<int:pk>/', PurchaseCreateView.as_view(), name='buy'),
    path('purchases/', MyPurchaseListView.as_view(), name='my_purchases'),
    path('return/<int:purchase_id>/', ReturnRequestView.as_view(), name='return_request'),
    path("dashboard/products/", AdminProductListView.as_view(), name="admin_products"),
    path("dashboard/returns/", AdminReturnListView.as_view(), name="admin_returns"),
    path("dashboard/returns/<int:pk>/approve/", AdminReturnApproveView.as_view(), name="admin_return_approve"),
    path("dashboard/returns/<int:pk>/decline/", AdminReturnDeclineView.as_view(), name="admin_return_decline"),
    path("dashboard/products/add/", AdminProductCreateView.as_view(), name="admin_product_add"),
    path("dashboard/products/<int:pk>/edit/", AdminProductUpdateView.as_view(), name="admin_product_edit"),
]