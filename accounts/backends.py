from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

User = get_user_model()

class UsernameOrEmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        try:
            user = User.objects.get(
                Q(username__iexact=username) | Q(email__iexact=username)
            )
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            # Safety fallback if duplicates ever exist
            user = User.objects.filter(
                Q(username__iexact=username) | Q(email__iexact=username)
            ).order_by("user_id").first()

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None