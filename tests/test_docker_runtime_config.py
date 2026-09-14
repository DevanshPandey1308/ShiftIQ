from pathlib import Path
import unittest


class DockerRuntimeConfigTests(unittest.TestCase):
    def test_application_services_share_one_build_image(self):
        """Prevent API and Celery from being built from different source snapshots."""
        compose = Path("docker-compose.yml").read_text(encoding="utf-8")

        self.assertIn("x-app-image: &app-image", compose)
        for service in ("migrate", "api", "celery-worker", "celery-beat"):
            self.assertIn(f"  {service}:\n    <<: *app-image", compose)


if __name__ == "__main__":
    unittest.main()
