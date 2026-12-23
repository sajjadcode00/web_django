import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.utils import timezone


logger = logging.getLogger("webdoctor.sessions")


class SessionActivityMiddleware:
    """Expire authenticated sessions after a period of inactivity."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.timeout = timedelta(seconds=1800)

    def __call__(self, request):
        user = getattr(request, "user", None)

        if user is not None and user.is_authenticated:
            now = timezone.now()
            last_activity = request.session.get("last_activity")

            if last_activity is not None:
                try:
                    inactive_for = now.timestamp() - float(last_activity)
                except (TypeError, ValueError):
                    inactive_for = self.timeout.total_seconds() + 1

                if inactive_for > self.timeout.total_seconds():
                    user_id = user.pk
                    logout(request)
                    messages.warning(
                        request,
                        "به دلیل ۳۰ دقیقه عدم فعالیت، نشست شما منقضی شد. دوباره وارد شوید.",
                    )
                    logger.info(
                        "Session expired after inactivity; user_id=%s",
                        user_id,
                    )
                    return redirect("accounts:login")

            request.session["last_activity"] = now.timestamp()

        return self.get_response(request)
