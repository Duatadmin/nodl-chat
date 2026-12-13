"""Exercise the web client's JSON presence request without contacting Redis."""

from unittest import TestCase
from unittest.mock import MagicMock, patch

from django.test import RequestFactory

from nodl.api.views.events import update_presence
from zerver.models import UserProfile


class PresenceTests(TestCase):
    @patch("nodl.api.views.events._setup_client")
    @patch("zerver.views.presence.update_active_status_backend")
    def test_presence_forwards_typed_flags(
        self, update: MagicMock, setup_client: MagicMock
    ) -> None:
        request = RequestFactory().post(
            "/api/v1/users/me/presence",
            data={"status": "active", "slim_presence": True, "new_user_input": False},
            content_type="application/json",
        )
        user = UserProfile(id=17)
        request.user_profile = user  # type: ignore[attr-defined]
        update_presence(request)
        update.assert_called_once_with(request, user)
        self.assertEqual(request.POST["status"], "active")
        self.assertEqual(request.POST["slim_presence"], "true")
        self.assertEqual(request.POST["new_user_input"], "false")
