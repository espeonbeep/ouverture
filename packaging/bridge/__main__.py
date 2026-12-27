"""Installations before the new name start an update by the old name of the module. This passes them on."""
import os

if 'TABIYA_VERSION' in os.environ:
    os.environ['OUVERTURE_VERSION'] = os.environ.pop('TABIYA_VERSION')

from ouverture.launch import main  # noqa: E402

main()
