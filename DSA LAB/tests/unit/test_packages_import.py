"""M0 smoke: empty packages must import without errors."""

from __future__ import annotations


def test_import_aiguard_domain() -> None:
    import aiguard_domain

    assert aiguard_domain.__version__ == "0.1.0"


def test_import_aiguard_application() -> None:
    import aiguard_application

    assert aiguard_application.__version__ == "0.1.0"


def test_import_aiguard_infrastructure() -> None:
    import aiguard_infrastructure

    assert aiguard_infrastructure.__version__ == "0.1.0"


def test_import_aiguard_shared() -> None:
    import aiguard_shared

    assert aiguard_shared.__version__ == "0.1.0"


def test_import_bharat_hub_kernel() -> None:
    import bharat_hub_kernel

    assert bharat_hub_kernel.__version__ == "0.0.0"


def test_import_package_submodules() -> None:
    import aiguard_application.alerts  # noqa: F401
    import aiguard_application.analytics  # noqa: F401
    import aiguard_application.auth  # noqa: F401
    import aiguard_application.cameras  # noqa: F401
    import aiguard_application.zones  # noqa: F401
    import aiguard_domain.entities  # noqa: F401
    import aiguard_domain.ports  # noqa: F401
    import aiguard_domain.rules  # noqa: F401
    import aiguard_domain.value_objects  # noqa: F401
    import bharat_hub_kernel.camera  # noqa: F401
    import bharat_hub_kernel.messaging  # noqa: F401
    import bharat_hub_kernel.tracking  # noqa: F401
    import bharat_hub_kernel.vision  # noqa: F401
