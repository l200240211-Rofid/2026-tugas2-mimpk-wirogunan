"""Read a snapshot of website content using the project's Django models."""

import hashlib
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import django
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection, models, transaction


def encode(value):
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).isoformat(timespec="microseconds")
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(type(value))


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=True, default=encode).encode("ascii")
    ).hexdigest()


def operational_admin():
    users = get_user_model().objects
    username = os.environ.get("MIMPK_ADMIN_USERNAME")
    if username:
        return users.filter(username=username).first()
    candidates = list(users.filter(is_active=True, is_staff=True, is_superuser=True).order_by("pk")[:2])
    return candidates[0] if len(candidates) == 1 else None


def snapshot(source=None, *, locked=False):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    if source:
        settings.DATABASES["default"] = {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": Path(source).resolve().as_uri() + "?mode=ro",
            "OPTIONS": {"uri": True},
        }
    django.setup()
    from django.apps import apps
    from django.core.exceptions import ValidationError
    from django.db.migrations.executor import MigrationExecutor

    vendor = "sqlite" if source else "postgresql"
    if connection.vendor != vendor:
        raise RuntimeError(f"Expected {vendor}, got {connection.vendor}")
    with transaction.atomic(), connection.cursor() as cursor:
        if not source and not locked:
            cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        migrations = MigrationExecutor(connection)
        result = {
            "vendor": vendor,
            "pending_migrations": [
                str(migration) for migration, _ in
                migrations.migration_plan(migrations.loader.graph.leaf_nodes())
            ],
            "models": {},
            "messages": [],
        }
        for model in apps.get_app_config("website").get_models():
            meta = model._meta
            fields = meta.concrete_fields
            rows = list(model._base_manager.order_by("pk").values())
            if meta.model_name == "pesan":
                if source:
                    for row in rows:
                        body = " ".join(str(row[key]) for key in ("nama", "email", "subjek", "pesan"))
                        result["messages"].append({
                            "id": row["id"],
                            "test_markers": bool(re.search(r"\b(?:tes|test|testing|uji\s*coba|dummy)\b", body, re.I)),
                            "example_email_domain": row["email"].lower().rsplit("@", 1)[-1]
                            in {"example.com", "example.org", "example.net"},
                            "same_body_count": sum(item["pesan"] == row["pesan"] for item in rows),
                            "name_present": bool(row["nama"]),
                            "email_present": bool(row["email"]),
                        })
                else:
                    result["messages_fingerprint"] = digest(rows)
            info = {
                "table": meta.db_table,
                "count": len(rows),
                "fields": [field.attname for field in fields],
                "file_fields": [field.attname for field in fields if isinstance(field, models.FileField)],
                "url_fields": [field.attname for field in fields if isinstance(field, models.URLField)],
                "foreign_keys": {
                    field.attname: field.related_model.__name__
                    for field in fields if isinstance(field, models.ForeignKey)
                },
                "constraints": connection.introspection.get_constraints(cursor, meta.db_table),
            }
            if meta.model_name != "pesan":
                info["rows"] = rows
                info["validation"] = {}
                for instance in model._base_manager.order_by("pk"):
                    try:
                        instance.full_clean(validate_unique=False, validate_constraints=False)
                    except ValidationError as error:
                        info["validation"][instance.pk] = sorted(error.message_dict)
            if not source and meta.pk.get_internal_type() in ("AutoField", "BigAutoField", "SmallAutoField"):
                cursor.execute(
                    """
                    SELECT schemaname, sequencename, last_value, increment_by, min_value, max_value
                    FROM pg_sequences
                    WHERE format('%I.%I', schemaname, sequencename)::regclass =
                          pg_get_serial_sequence(%s, %s)::regclass
                    """,
                    [meta.db_table, meta.pk.column],
                )
                sequence = cursor.fetchone()
                info["sequence"] = sequence
                if sequence:
                    name = ".".join(connection.ops.quote_name(part) for part in sequence[:2])
                    cursor.execute(f"SELECT last_value, is_called FROM {name}")
                    info["sequence_state"] = cursor.fetchone()
                info["max_pk"] = rows[-1]["id"] if rows else None
            result["models"][model.__name__] = info

        if not source:
            user = operational_admin()
            result["admin"] = {
                "present": user is not None,
                "is_superuser": bool(user and user.is_superuser),
                "is_active": bool(user and user.is_active),
                "is_staff": bool(user and user.is_staff),
            }
            result["auth_fingerprints"] = {}
            for app_label in ("auth", "contenttypes"):
                for model in apps.get_app_config(app_label).get_models(include_auto_created=True):
                    rows = model._base_manager.order_by("pk").values()
                    if model is get_user_model():
                        rows = rows.values(*[
                            field.attname for field in model._meta.concrete_fields
                            if field.attname != "last_login"
                        ])
                    result["auth_fingerprints"][model._meta.db_table] = digest(list(rows))
            root = Path(settings.MEDIA_ROOT)
            result["media"] = {
                "root": str(root),
                "uid": os.getuid(),
                "gid": os.getgid(),
                "root_writable": os.access(root, os.W_OK | os.X_OK),
                "directories": {
                    str(path.relative_to(root)): os.access(path, os.W_OK | os.X_OK)
                    for path in root.rglob("*") if path.is_dir() and not path.is_symlink()
                },
            }
    return result


if __name__ == "__main__":
    print(json.dumps(snapshot(sys.argv[1] if len(sys.argv) > 1 else None), default=encode))
