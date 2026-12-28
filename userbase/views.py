from allauth.account.views import SignupView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views import generic

from shop.models import Checkout
from staff.mixins import StaffUserMixin

from .forms import CustomerUpdateForm, FormSignupCustomer, FormSignupStaff, ProfileUpdateForm
from .models import User


class StaffSignup(SignupView):
    template_name = "account/signup-staff.html"
    form_class = FormSignupStaff
    redirect_field_name = "next"
    view_name = "staff_sign_up"

    def get_context_data(self, **kwargs):
        ret = super().get_context_data(**kwargs)
        ret.update(self.kwargs)
        return ret


class CustomerSignup(SignupView):
    template_name = "account/signup-customer.html"
    form_class = FormSignupCustomer
    redirect_field_name = "next"
    view_name = "customer_sign_up"

    def get_context_data(self, **kwargs):
        ret = super().get_context_data(**kwargs)
        ret.update(self.kwargs)
        return ret


class ProfileDataView(LoginRequiredMixin, StaffUserMixin, generic.ListView):
    template_name = "dashboard/profile.html"
    queryset = User.objects.all()


class ProfileUpdateView(LoginRequiredMixin, StaffUserMixin, generic.UpdateView):
    template_name = "dashboard/profile-update.html"
    form_class = ProfileUpdateForm

    def get_queryset(self):
        return User.objects.filter(pk=self.request.user.pk)

    def get_success_url(self):
        return reverse("staff:profile")

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


class CustomerUpdateView(LoginRequiredMixin, generic.UpdateView):
    template_name = "profile-update.html"
    form_class = CustomerUpdateForm

    def get_queryset(self):
        return User.objects.filter(pk=self.request.user.pk)

    def get_success_url(self):
        return reverse("profile")

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


class OrderDetailView(LoginRequiredMixin, generic.DetailView):
    template_name = "order-detail.html"

    def get_queryset(self):
        return Checkout.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["order"] = Checkout.objects.filter(user=self.request.user.id, pk=self.kwargs["pk"])
        return context
