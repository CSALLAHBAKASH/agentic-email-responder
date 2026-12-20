import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import backend.agent.gmail_client as gmail_client


class OAuthClientConfigTests(unittest.TestCase):
    def test_web_client_is_rejected_with_desktop_setup_instructions(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials_path = Path(directory) / "credentials.json"
            credentials_path.write_text(
                json.dumps({"web": {"redirect_uris": []}}), encoding="utf-8"
            )
            with patch.object(gmail_client, "CREDENTIALS_PATH", str(credentials_path)):
                with self.assertRaisesRegex(
                    gmail_client.OAuthConfigurationError, "Desktop app"
                ):
                    gmail_client._create_local_oauth_flow()

    def test_desktop_client_is_passed_to_installed_app_flow(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials_path = Path(directory) / "credentials.json"
            credentials_path.write_text(json.dumps({"installed": {}}), encoding="utf-8")
            with (
                patch.object(gmail_client, "CREDENTIALS_PATH", str(credentials_path)),
                patch.object(
                    gmail_client.InstalledAppFlow,
                    "from_client_secrets_file",
                    return_value="flow",
                ) as create_flow,
            ):
                self.assertEqual(gmail_client._create_local_oauth_flow(), "flow")
            create_flow.assert_called_once_with(str(credentials_path), gmail_client.SCOPES)


if __name__ == "__main__":
    unittest.main()
