from unittest.mock import patch

from django.contrib.messages import get_messages
from django.test import Client, TestCase
from django.urls import reverse

from .feedback import DispatchStatus, SMSDispatchResult
from .forms import SMSForm


class SMSFormValidationTests(TestCase):
    """Server-side validation tests for SMSForm."""

    def test_valid_e164_phone_and_message(self):
        form = SMSForm(
            data={
                "recipient": "+639171234567",
                "body": "Hello from IT 120 Django SMS app!",
            }
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["recipient"], "+639171234567")

    def test_valid_phone_with_formatting_spaces_is_normalized(self):
        form = SMSForm(
            data={
                "recipient": "+63 917 123 4567",
                "body": "Testing separator normalization.",
            }
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["recipient"], "+639171234567")

    def test_empty_phone_number_fails_validation(self):
        form = SMSForm(data={"recipient": "", "body": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)

    def test_empty_message_fails_validation(self):
        form = SMSForm(data={"recipient": "+639171234567", "body": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("body", form.errors)

    def test_whitespace_only_message_fails_validation(self):
        form = SMSForm(data={"recipient": "+639171234567", "body": "    \n\t  "})
        self.assertFalse(form.is_valid())
        self.assertIn("body", form.errors)

    def test_phone_missing_plus_prefix_fails_validation(self):
        form = SMSForm(data={"recipient": "09171234567", "body": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)
        self.assertIn("+", form.errors["recipient"][0])

    def test_phone_with_letters_fails_validation(self):
        form = SMSForm(data={"recipient": "+63abc12345", "body": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)

    def test_phone_too_short_fails_validation(self):
        form = SMSForm(data={"recipient": "+63123", "body": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)


class SMSViewAndFeedbackTests(TestCase):
    """Integration tests for UI rendering, CSRF, input preservation, and feedback."""

    def setUp(self):
        self.url = reverse("home")

    def test_home_page_renders_compose_form_and_csrf_token(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Compose SMS")
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "Send SMS")

    def test_csrf_protection_rejects_post_without_token(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Test"},
        )
        self.assertEqual(response.status_code, 403)

    def test_invalid_submission_preserves_entered_values(self):
        response = self.client.post(
            self.url,
            data={"recipient": "invalid-phone", "body": "Keep this message text"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "invalid-phone")
        self.assertContains(response, "Keep this message text")
        self.assertContains(response, "alert-warning")

    @patch("sms.views._dispatch_sms")
    def test_successful_provider_response_shows_submitted_not_delivered(self, mock_dispatch):
        mock_dispatch.return_value = SMSDispatchResult(
            status=DispatchStatus.SUBMITTED,
            recipient="+639171234567",
            provider_sid="SM123456",
            delivery_verified=False,
        )
        response = self.client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Hello!"},
            follow=True,
        )
        msgs = [str(m) for m in get_messages(response.wsgi_request)]
        self.assertTrue(any("successfully submitted" in m.lower() for m in msgs))
        self.assertFalse(any("confirmed as delivered" in m.lower() for m in msgs))
        self.assertContains(response, "alert-success")

    @patch("sms.views._dispatch_sms")
    def test_missing_credentials_shows_safe_error_notification(self, mock_dispatch):
        mock_dispatch.return_value = SMSDispatchResult(
            status=DispatchStatus.INVALID_CREDENTIALS,
            recipient="+639171234567",
        )
        response = self.client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Hello!"},
            follow=True,
        )
        self.assertContains(response, "alert-error")
        self.assertContains(response, "credentials are missing or invalid")

    @patch("sms.views._dispatch_sms")
    def test_provider_connection_error_shows_error_notification(self, mock_dispatch):
        mock_dispatch.return_value = SMSDispatchResult(
            status=DispatchStatus.CONNECTION_ERROR,
            recipient="+639171234567",
        )
        response = self.client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Hello!"},
            follow=True,
        )
        self.assertContains(response, "alert-error")
        self.assertContains(response, "Could not connect to the SMS provider")

    @patch("sms.views._dispatch_sms")
    def test_rejected_sms_request_shows_error_notification(self, mock_dispatch):
        mock_dispatch.return_value = SMSDispatchResult(
            status=DispatchStatus.REJECTED,
            recipient="+639171234567",
        )
        response = self.client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Hello!"},
            follow=True,
        )
        self.assertContains(response, "alert-error")
        self.assertContains(response, "rejected by the provider")

    @patch("sms.views._dispatch_sms")
    def test_unconfigured_provider_shows_honest_warning(self, mock_dispatch):
        mock_dispatch.return_value = SMSDispatchResult(
            status=DispatchStatus.UNCONFIGURED,
            recipient="+639171234567",
        )
        response = self.client.post(
            self.url,
            data={"recipient": "+639171234567", "body": "Hello!"},
            follow=True,
        )
        self.assertContains(response, "alert-warning")
        self.assertContains(response, "not configured yet")
