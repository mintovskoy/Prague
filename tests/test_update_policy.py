"""Offline regression tests for the preview configuration guard."""

import unittest

from tools.check_update_policy import check


PREVIEW = """\
# This comment does not enable anything: --enable-updater
mk_add_options MOZ_OBJDIR=@PRAGUE_ROOT@/obj
ac_add_options --enable-project=browser
ac_add_options --disable-updater
ac_add_options --disable-maintenance-service
"""


class PreviewUpdatePolicy(unittest.TestCase):
    def test_preview_and_component_settings(self):
        check(PREVIEW, {"policies": {"DisableTelemetry": True}})

    def test_commented_flags_do_not_count(self):
        for flag in ("--disable-updater", "--disable-maintenance-service"):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                check(PREVIEW.replace("ac_add_options " + flag, "# " + flag), {"policies": {}})

    def test_conflicts_and_signature_bypasses(self):
        for option in (
            "--enable-updater",
            "--enable-maintenance-service",
            "--enable-unverified-updates",
            "--enable-mac-elevated-updates-with-generic-certs",
            "--enable-update-channel=release",
        ):
            with self.subTest(option=option), self.assertRaises(ValueError):
                check(PREVIEW + "ac_add_options " + option, {"policies": {}})

    def test_directives_are_not_interpreted_as_code(self):
        for line in (
            ". extra.conf",
            'ac_add_options "$FLAGS"',
            "export MAR_CHANNEL_ID=other",
            "ac_add_options --enable-debug; ac_add_options --enable-updater",
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                check(PREVIEW + line, {"policies": {}})

    def test_no_update_server_or_background_job(self):
        for policy in (
            {"AppUpdateURL": "https://updates.invalid/"},
            {"AppAutoUpdate": True},
            {"BackgroundAppUpdate": True},
        ):
            with self.subTest(policy=policy), self.assertRaises(ValueError):
                check(PREVIEW, {"policies": policy})

    def test_missing_or_invalid_policy_object(self):
        for config in ({}, {"policies": None}, {"policies": []}):
            with self.subTest(config=config), self.assertRaises(ValueError):
                check(PREVIEW, config)


if __name__ == "__main__":
    unittest.main()
