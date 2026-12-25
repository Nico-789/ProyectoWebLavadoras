from datetime import datetime, timezone

import pytest

from presentation.api.main import app, obtener_reloj


@pytest.fixture(autouse=True)
def reloj_fijo():
    ahora = datetime(2026, 1, 5, 15, 0, tzinfo=timezone.utc)  
    app.dependency_overrides[obtener_reloj] = lambda: (lambda: ahora)
    yield
    app.dependency_overrides.pop(obtener_reloj, None)