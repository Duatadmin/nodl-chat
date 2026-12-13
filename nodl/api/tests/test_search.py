"""Exercise the real typed search endpoint without a database or Redis."""

import json
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

from django.test import RequestFactory, override_settings

from nodl.api.views.messages import search_messages
from zerver.models import UserProfile


class SearchTests(TestCase):
    def test_anonymous(self) -> None:
        self.assertEqual(search_messages(RequestFactory().get("/")).status_code, 401)

    @override_settings(TEST_SUITE=True)
    @patch("nodl.api.views.messages.MessagesRateLimitedObject.rate_limit_request")
    @patch("zerver.views.message_fetch.transaction.atomic")
    @patch("zerver.views.message_fetch.fetch_messages")
    @patch("zerver.views.message_fetch.messages_for_ids", return_value=[])
    def test_search_uses_workspace_and_native_filters(
        self, render: MagicMock, fetch: MagicMock, atomic: MagicMock, rate_limit: MagicMock
    ) -> None:
        user = UserProfile(id=17)
        from zerver.models import Realm

        user.realm = Realm(id=6)
        request = RequestFactory().get(
            "/api/v1/messages/search",
            {
                "narrow": json.dumps(
                    [
                        {"operator": "search", "operand": "design"},
                        {"operator": "is", "operand": "dm", "negated": True},
                    ]
                ),
                "num_before": "20",
                "anchor": "45",
                "include_anchor": "false",
            },
        )
        request.user_profile = user  # type: ignore[attr-defined]
        fetch.return_value = SimpleNamespace(
            anchor=45,
            rows=[],
            include_history=False,
            is_search=True,
            history_limited=False,
            found_anchor=False,
            found_oldest=True,
            found_newest=False,
        )
        response = search_messages(request)
        self.assertEqual(response.status_code, 200, response.content)
        args = fetch.call_args.kwargs
        self.assertIs(args["user_profile"], user)
        self.assertIs(args["realm"], user.realm)
        self.assertFalse(args["is_web_public_query"])
        self.assertEqual(args["anchor"], 45)
        self.assertFalse(args["include_anchor"])
        self.assertEqual(args["narrow"][0].operand, "design")
        self.assertTrue(args["narrow"][1].negated)
        self.assertTrue(json.loads(response.content)["found_oldest"])
