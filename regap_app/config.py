from pathlib import Path
from typing import Optional

from yaml_config_parser import YamlConfig

CONFIG_FILE = "./config/config.yaml"

# Global configuration object
_config = None


def get_config(section: Optional[str] = None) -> YamlConfig:
    if not _config:
        config = init_config()
    else:
        config = _config
    if section:
        try:
            return config.get_section(section)
        except KeyError:
            return config.add_section(section)
    return config


def init_config() -> YamlConfig:
    global _config
    _config = YamlConfig(Path(CONFIG_FILE))

    config_general = _config.add_section("general")
    config_general.ensure_entry("base_path", "")
    config_general.ensure_entry("serve_with_base_path", False)
    config_general.ensure_entry("expose_docs", False)
    config_general.ensure_entry("customer_apis", [])
    config_logging = _config.add_section("logging")
    config_logging.ensure_entry("log_level", "info")
    config_server = _config.add_section("server")
    config_server.ensure_entry("host", "0.0.0.0")
    config_server.ensure_entry("port", 8080)
    config_server.ensure_entry("workers", 1)
    config_datasources = _config.add_section("datasources")
    config_datasources.ensure_entry("influxdb2_url", "http://influxdb:8086")
    config_datasources.ensure_entry("influxdb2_organisation", "bitmoteco")
    config_datasources.ensure_entry("influxdb2_token", "******")
    config_db = _config.add_section("database")
    """
    DB_URL = "sqlite+aiosqlite:////tmp/storage.db"
    DB_URL = "postgresql+asyncpg://user:password@host:port/dbname"
    """
    config_db.ensure_entry("url", "sqlite+aiosqlite:///" + str(config_db.parent.config_file.parent / "database.sql"))
    config_db.ensure_entry("schema_support_enabled", False)
    config_db.ensure_entry("init_file", str(config_db.parent.config_file.parent / "init_db.sql"))

    _config.save_config()

    return _config


def is_schema_support_enabled() -> bool:
    config_db = get_config("database")
    try:
        return config_db["schema_support_enabled"]
    except KeyError:
        return False
