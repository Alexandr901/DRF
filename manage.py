#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""

    # Определяем настройки для тестирования
    if 'test' in sys.argv or 'test_coverage' in sys.argv:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'test_settings')
        print("✅ Using test settings for testing")
    else:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
