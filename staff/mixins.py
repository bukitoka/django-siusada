from django.shortcuts import redirect
from django.views import View


class StaffUserMixin(View):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect("home")
        elif request.user.is_superuser:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)
