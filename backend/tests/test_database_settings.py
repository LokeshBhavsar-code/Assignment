import pytest
from django.core.exceptions import ImproperlyConfigured

from config.settings import database_config_from_url


def test_database_config_from_url_parses_postgresql_connection_details():
    database = database_config_from_url(
        'postgresql://dbuser:p%40ss@db.example.com:5433/vehicle_db'
        '?sslmode=require'
    )

    assert database == {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'vehicle_db',
        'USER': 'dbuser',
        'PASSWORD': 'p@ss',
        'HOST': 'db.example.com',
        'PORT': '5433',
        'OPTIONS': {'sslmode': 'require'},
    }


@pytest.mark.parametrize(
    'database_url',
    (
        'sqlite:///vehicle_db',
        'postgresql://dbuser:secret@db.example.com',
        'postgresql://dbuser:secret@db.example.com:invalid/vehicle_db',
    ),
)
def test_database_config_from_url_rejects_invalid_urls(database_url):
    with pytest.raises(ImproperlyConfigured):
        database_config_from_url(database_url)
